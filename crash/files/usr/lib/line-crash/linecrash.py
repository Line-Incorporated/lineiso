# LineOS crash reports - Copyright (c) Line Inc. All rights reserved.
# https://lineinc.ro
#
# Shared by LineOS and LineOS Lite (crash/files of the lineiso repository).
#
# How a crash becomes a LINE-XXXX code:
#  1. line-crash-watch (root, from boot) keeps the kernel's warnings and
#     errors from /dev/kmsg in /var/lib/line-crash/kmsg.log, and a marker
#     file that only a clean shutdown removes.
#  2. At the next boot line-crash-collect finds the marker (the system did
#     not shut down cleanly), reads kmsg.log and pstore (the kernel's crash
#     log, when the firmware keeps it), and matches the text against CODES.
#  3. line-crash-screen shows the full-screen crash report at login.
# Nothing is sent anywhere: reports stay in /var/lib/line-crash/reports.

import json
import os
import re
import time

STATE = "/var/lib/line-crash"
REPORTS = os.path.join(STATE, "reports")
KMSG_LOG = os.path.join(STATE, "kmsg.log")
KMSG_PREV = os.path.join(STATE, "kmsg.previous.log")
RUNNING = os.path.join(STATE, "running")
PSTORE_DIRS = ["/sys/fs/pstore", "/var/lib/systemd/pstore"]
CONTACT_URL = "https://lineinc.ro"
CONTACT_EMAIL = "contact@lineinc.ro"

# Messages the watcher keeps even below warning level: they tell what the
# computer was doing (sleep, a program crash) when nothing worse was logged.
KEEP_INFO = re.compile(r"PM: (suspend|hibernation)|: segfault at|^traps: |watchdog")

# severity: "crash" = full-screen report; "warning" = notification only.
# Order matters: the first code whose pattern matches wins, so the most
# specific causes come first.
CODES = [
    # ---- 0xxx: tests and unknown restarts
    dict(code="LINE-0001", severity="crash", title="Test crash",
         patterns=[r"LINE-CRASH-TEST"],
         explain="A test report made with 'line-crash test'. Nothing is wrong.",
         fix="Nothing to do."),
    dict(code="LINE-0100", severity="warning", title="Unexpected restart",
         patterns=[],
         explain="The computer did not shut down normally, but no crash message was saved. "
                 "Usually the power was cut, the power button was held, or the system froze so hard "
                 "that nothing could be written.",
         fix="If it happens often: check the power cable and battery, update LineOS (lineos-update), "
             "and watch the temperature. Report it with the time it happened."),
    # ---- 3xxx: hardware (checked before generic panics: they cause them)
    dict(code="LINE-3001", severity="crash", title="Processor or memory hardware error (Machine Check)",
         patterns=[r"Machine [Cc]heck", r"\bmce: \[Hardware Error\]", r"Hardware Error",
                   r"Timeout: Not all CPUs entered broadcast exception handler"],
         explain="The processor reported a hardware fault (Machine Check Exception). It comes from "
                 "the CPU, the memory or the motherboard, not from LineOS.",
         fix="Run a memory test (MemTest86+ from the boot menu), remove any overclock, check cooling. "
             "If it repeats, the RAM or the CPU may be failing."),
    dict(code="LINE-3002", severity="crash", title="Hardware NMI (non-maskable interrupt)",
         patterns=[r"NMI: (PCI system error|IOCK error)", r"Uhhuh\. NMI received"],
         explain="The motherboard signalled a serious error that cannot be ignored (NMI).",
         fix="Update the BIOS/UEFI, reseat cards and memory, check the power supply."),
    dict(code="LINE-3003", severity="crash", title="Memory errors (EDAC)",
         patterns=[r"EDAC .*(UE|CE) ", r"EDAC MC\d+: .*error"],
         explain="The memory controller found errors in the RAM.",
         fix="Run MemTest86+. Replace the memory module that fails."),
    dict(code="LINE-3004", severity="crash", title="Critical temperature",
         patterns=[r"critical temperature reached", r"CPU\d+: (Core|Package) temperature above threshold",
                   r"thermal thermal_zone\d+: critical", r"ACPI: .*[Cc]ritical (temperature|trip point)"],
         explain="A part of the computer got too hot and the system stopped to protect it.",
         fix="Clean the fans and air vents, do not block them, check the thermal paste."),
    dict(code="LINE-3007", severity="crash", title="NVMe disk stopped",
         patterns=[r"nvme nvme\d+: (controller is down|Device not ready|Removing after probe failure|Disabling device after reset failure)",
                   r"nvme nvme\d+: I/O \d+ .*timeout, (reset|disable) controller"],
         explain="The NVMe disk stopped answering, so the system could not read or save files.",
         fix="Back up your files now. Update the BIOS/UEFI and the disk firmware. As a workaround, "
             "the boot option nvme_core.default_ps_max_latency_us=0 turns off the disk's deep power saving."),
    dict(code="LINE-3008", severity="crash", title="Disk has damaged sectors",
         patterns=[r"Unrecovered read error", r"Sense Key : Medium Error", r"(UNC|uncorrectable error)\b.*ata\d+|ata\d+.*\bUNC\b"],
         explain="Parts of the disk can no longer be read. The disk is wearing out or damaged.",
         fix="Back up your files now and replace the disk soon. 'smartctl -a' shows the number of bad sectors."),
    dict(code="LINE-3009", severity="crash", title="SD card or eMMC error",
         patterns=[r"mmc\d+: (Timeout waiting for hardware|error -110|Card stuck)", r"mmcblk\d+: (error|recovery failed)",
                   r"I/O error, dev mmcblk"],
         explain="The SD card or the built-in eMMC storage stopped answering or returned errors.",
         fix="Back up your files. For an SD card: try another card. Built-in eMMC that keeps failing has to be replaced."),
    dict(code="LINE-3011", severity="crash", title="USB controller stopped",
         patterns=[r"xhci_hcd .*: (HC died|xHCI host controller not responding, assume dead|Host halt failed)",
                   r"ehci_hcd .*: (fatal error|HC died)", r"usb usb\d+: .*controller (died|not responding)"],
         explain="The USB controller stopped, so the keyboard, mouse and USB disks connected to it stopped too.",
         fix="Update the BIOS/UEFI and LineOS. Try other USB ports and unplug hubs or devices that draw a lot of power."),
    dict(code="LINE-3005", severity="crash", title="Disk not responding",
         patterns=[r"ata\d+(\.\d+)?: (failed command|exception Emask)", r"nvme nvme\d+: (I/O \d+ .*timeout|controller is down|Device not ready)",
                   r"blk_update_request: I/O error", r"I/O error, dev (sd|nvme|mmcblk|hd)"],
         explain="The disk stopped answering or returned read/write errors.",
         fix="Back up your files now. Check the disk health (smartctl -a), the SATA cable or the NVMe slot."),
    dict(code="LINE-3006", severity="crash", title="PCI Express hardware error",
         patterns=[r"AER: (Uncorrected|Multiple Uncorrected) \(Fatal\)", r"PCIe Bus Error: severity=Uncorrected \(Fatal\)"],
         explain="A device on the PCI Express bus (graphics card, NVMe disk, network card) reported a fatal error.",
         fix="Reseat the card, update the BIOS/UEFI. As a workaround, the boot option pcie_aspm=off can help."),
    # ---- 4xxx: graphics
    dict(code="LINE-4001", severity="crash", title="AMD graphics driver crash",
         patterns=[r"amdgpu.*(GPU reset|ring .* timeout|GPU fault|page fault)", r"\[drm:amdgpu"],
         explain="The AMD graphics driver (amdgpu) stopped working.",
         fix="Update LineOS (new kernel and Mesa). If it repeats, report the code with your graphics card model."),
    dict(code="LINE-4002", severity="crash", title="Intel graphics driver crash",
         patterns=[r"i915 .*(GPU HANG|Resetting|GPU reset)", r"\[drm:i915", r"xe .*(GT\d+: reset|GPU hang)"],
         explain="The Intel graphics driver (i915 or xe) stopped working.",
         fix="Update LineOS. Report the code with your processor model."),
    dict(code="LINE-4003", severity="crash", title="NVIDIA (nouveau) driver crash",
         patterns=[r"nouveau .*(fifo|gr): .*(error|fault)", r"nouveau .*(timeout|hang)"],
         explain="The open-source NVIDIA driver (nouveau) stopped working.",
         fix="Install the NVIDIA driver for your card (LineOS Welcome → Drivers), or update LineOS."),
    dict(code="LINE-4004", severity="crash", title="NVIDIA driver crash",
         patterns=[r"NVRM: Xid", r"NVRM: GPU at .* has fallen off the bus", r"nvidia-modeset: ERROR"],
         explain="The NVIDIA proprietary driver reported a GPU error (Xid) or lost the card.",
         fix="Update LineOS and the NVIDIA driver. 'Fallen off the bus' usually means power or overheating of the card."),
    dict(code="LINE-4006", severity="crash", title="Older AMD/ATI graphics driver crash",
         patterns=[r"radeon .*(GPU lockup|ring \d+ (stalled|test failed)|GPU softreset|failed to reset)", r"\[drm:radeon"],
         explain="The driver for older AMD/ATI graphics cards (radeon) stopped working.",
         fix="Update LineOS. On very old cards, the boot option radeon.dpm=0 can help. Report the code with the card model."),
    dict(code="LINE-4007", severity="crash", title="Intel GMA graphics driver crash",
         patterns=[r"gma500 .*(error|timeout|failed)", r"\[drm:psb_", r"\[drm:gma_"],
         explain="The driver for Intel GMA graphics (netbooks such as the Eee PC) stopped working.",
         fix="Update LineOS. If it repeats, start LineOS Lite with the boot option nomodeset and report the code."),
    dict(code="LINE-4008", severity="crash", title="Virtual machine graphics crash",
         patterns=[r"vmwgfx .*(error|timeout|Failed)", r"\[drm:vmw_", r"virtio_gpu .*(error|timeout)",
                   r"qxl .*(error|timeout)", r"vboxvideo .*(error|failed)"],
         explain="The graphics driver of the virtual machine (VirtualBox, VMware, QEMU) stopped working.",
         fix="Update the virtual machine program and LineOS. Give the machine more video memory, or switch its graphics controller (VMSVGA in VirtualBox)."),
    dict(code="LINE-4005", severity="crash", title="Screen stopped updating",
         patterns=[r"\[drm\].*(flip_done timed out|commit wait timed out|hw_done timed out)",
                   r"\[drm\] \*ERROR\* .*(timed out|GPU hang)"],
         explain="The graphics driver stopped sending new pictures to the screen, so the picture froze.",
         fix="Update LineOS. Check the monitor cable and try another port. Report the code with your graphics card model."),
    # ---- 5xxx: file systems
    dict(code="LINE-5001", severity="crash", title="ext4 file system error",
         patterns=[r"EXT4-fs error", r"EXT4-fs \(.*\): Remounting filesystem read-only"],
         explain="The ext4 file system found damaged data.",
         fix="Boot the LineOS USB, run 'fsck -f' on the partition. Back up your files."),
    dict(code="LINE-5002", severity="crash", title="Btrfs file system error",
         patterns=[r"BTRFS (critical|error)", r"BTRFS: error .* in .*", r"BTRFS .*forced readonly"],
         explain="The Btrfs file system found damaged data or ran out of space for its metadata.",
         fix="Check free space (btrfs filesystem usage /), run 'btrfs scrub start /'. Back up your files."),
    dict(code="LINE-5003", severity="crash", title="XFS file system error",
         patterns=[r"XFS \(.*\): (Corruption|Metadata corruption|log I/O error|Filesystem has been shut down)"],
         explain="The XFS file system shut down after finding damaged data.",
         fix="Boot the LineOS USB and run 'xfs_repair' on the partition."),
    dict(code="LINE-5009", severity="crash", title="LineOS USB removed or damaged",
         patterns=[r"SQUASHFS error", r"isofs_fill_super: .*unable", r"ISOFS: unable to read"],
         explain="The live session could not read the LineOS USB stick or DVD any more. "
                 "It was unplugged, or the stick is damaged.",
         fix="Do not unplug the stick while the live session runs. Make the stick again (check the download with its checksum) or use another stick."),
    dict(code="LINE-5005", severity="crash", title="F2FS file system error",
         patterns=[r"F2FS-fs \(.*\): .*(inconsistent|corrupt|run fsck|error)"],
         explain="The F2FS file system found damaged data.",
         fix="Boot the LineOS USB and run 'fsck.f2fs -f' on the partition. Back up your files."),
    dict(code="LINE-5008", severity="crash", title="Swap read or write error",
         patterns=[r"(Read|Write)-error on swap-device"],
         explain="The system could not read or write the swap space, so programs lost the memory kept there.",
         fix="Check the disk (LINE-3005). Turn the swap off and on again, or use zram instead of a swap partition."),
    dict(code="LINE-5011", severity="crash", title="Encrypted or LVM disk error",
         patterns=[r"Buffer I/O error on dev dm-\d+", r"device-mapper: (crypt|thin|raid|multipath): .*(error|failed)"],
         explain="The encrypted (LUKS) or LVM layer of the disk returned errors.",
         fix="Back up your files. Check the disk under it (LINE-3005). Boot the LineOS USB and check the volume with 'cryptsetup status' or 'lvs'."),
    dict(code="LINE-5004", severity="crash", title="Disk switched to read-only",
         patterns=[r"Remounting filesystem read-only", r"remounted read-only"],
         explain="The system disk was switched to read-only after an error, so programs could not save.",
         fix="Restart. If it repeats, check the disk (LINE-3005) and the file system."),
    # ---- 1xxx: kernel panics
    dict(code="LINE-8002", severity="crash", title="Boot files damaged (initramfs)",
         patterns=[r"Initramfs unpacking failed", r"junk in compressed archive", r"Kernel panic - not syncing: .*initrd"],
         explain="The start-up files that load the disk drivers (initramfs) are damaged or missing, often after an interrupted update.",
         fix="Boot the LineOS USB, open the installed system and run 'mkinitcpio -P' (LineOS) or 'mkinitfs' (LineOS Lite)."),
    dict(code="LINE-5010", severity="crash", title="Network folder not responding",
         patterns=[r"nfs: server .* not responding", r"CIFS: VFS: .* has not responded", r"CIFS: VFS: cifs_mount failed"],
         explain="A network folder (NFS or Windows/Samba share) stopped answering, and the programs using it froze.",
         fix="Check the network and the server. Mount network folders with the 'soft' or 'nofail' option so they cannot freeze the computer."),
    dict(code="LINE-1001", severity="crash", title="System disk not found at boot",
         patterns=[r"VFS: Unable to mount root fs", r"No working init found", r"Kernel panic - not syncing: VFS"],
         explain="LineOS could not find or open the partition it starts from.",
         fix="Check that the disk is connected and that the boot entry is right. Boot the LineOS USB and reinstall the boot loader if needed."),
    dict(code="LINE-1002", severity="crash", title="System manager stopped (init)",
         patterns=[r"Attempted to kill init", r"Attempted to kill the idle task"],
         explain="The first program of the system (systemd on LineOS, OpenRC init on LineOS Lite) stopped, so the system cannot keep running.",
         fix="Update LineOS. If it happens at every start, boot the LineOS USB and repair the installation."),
    dict(code="LINE-1003", severity="crash", title="Out of memory",
         patterns=[r"Out of memory and no killable processes", r"System is deadlocked on memory", r"Kernel panic - not syncing: Out of memory"],
         explain="All memory and swap were used up and nothing could be closed to free it.",
         fix="Close heavy programs, add swap (or zram), add RAM."),
    dict(code="LINE-1007", severity="crash", title="Processor stuck (soft lockup)",
         patterns=[r"watchdog: BUG: soft lockup", r"soft lockup - CPU#\d+ stuck"],
         explain="A processor core was busy inside the kernel for too long without stopping.",
         fix="Update LineOS. Report the code: the full report shows which driver was running."),
    dict(code="LINE-1008", severity="crash", title="Processor stuck (hard lockup)",
         patterns=[r"[Hh]ard LOCKUP"],
         explain="A processor core stopped answering interrupts.",
         fix="Update the BIOS/UEFI and LineOS. Often caused by drivers or hardware."),
    dict(code="LINE-1006", severity="crash", title="Tasks blocked (hung tasks)",
         patterns=[r"blocked for more than \d+ seconds", r"hung_task: blocked tasks"],
         explain="Programs waited too long for the disk or a driver and the system stopped responding.",
         fix="Check the disk (LINE-3005). Network shares that disappear can also cause it."),
    dict(code="LINE-1009", severity="crash", title="RCU stall",
         patterns=[r"rcu: INFO: rcu_(sched|preempt) (self-)?detected stall", r"rcu_.* detected stalls"],
         explain="A part of the kernel stopped making progress (RCU stall).",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-1011", severity="crash", title="Crash started by hand (SysRq)",
         patterns=[r"sysrq: Trigger a crash", r"sysrq triggered crash"],
         explain="Someone started a crash on purpose (SysRq-C or 'line-crash panic-test').",
         fix="Nothing to do if it was you."),
    dict(code="LINE-1010", severity="crash", title="Kernel stack damaged",
         patterns=[r"stack-protector: Kernel stack is corrupted", r"Kernel stack is corrupted"],
         explain="The kernel found its own memory damaged. Usually a driver bug or bad RAM.",
         fix="Run MemTest86+, update LineOS."),
    dict(code="LINE-1015", severity="crash", title="Kernel stack overflow",
         patterns=[r"kernel stack overflow", r"Thread overran stack, or stack corrupted", r"corrupted stack end detected"],
         explain="A part of the kernel used more stack memory than it has. Usually a driver bug.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-1012", severity="crash", title="Kernel memory damaged (bad page)",
         patterns=[r"BUG: Bad page (state|map)", r"BUG: Bad rss-counter state"],
         explain="The kernel found a memory page in a state it should never be in. Usually bad RAM or a driver bug.",
         fix="Run MemTest86+. Update LineOS."),
    dict(code="LINE-1016", severity="crash", title="Kernel list damaged",
         patterns=[r"list_(add|del) corruption"],
         explain="One of the kernel's internal lists was overwritten. Usually a driver bug or bad RAM.",
         fix="Run MemTest86+. Update LineOS and report the code."),
    dict(code="LINE-1017", severity="crash", title="Kernel memory allocator damaged",
         patterns=[r"BUG (kmalloc|kmem_cache|\S+) .*(Poison overwritten|Redzone overwritten|Object already free|Freepointer corrupt)",
                   r"SLUB: .* corrupt", r"Freepointer corrupt", r"double free"],
         explain="Memory given out by the kernel was used after it was freed or written past its end.",
         fix="Update LineOS. Report the code with the full report: it names the part of the kernel."),
    dict(code="LINE-1014", severity="crash", title="Kernel lock stuck",
         patterns=[r"BUG: spinlock (lockup|recursion|wrong owner|already unlocked|bad magic)",
                   r"possible (circular|recursive) locking dependency detected", r"BUG: (rwlock|mutex) "],
         explain="Two parts of the kernel waited for each other forever (deadlock).",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-1013", severity="crash", title="Kernel bug: sleeping at the wrong time",
         patterns=[r"BUG: scheduling while atomic", r"BUG: sleeping function called from invalid context"],
         explain="A driver paused in a place where the kernel cannot pause.",
         fix="Update LineOS. The full report names the driver; report the code."),
    dict(code="LINE-1004", severity="crash", title="Fatal error in an interrupt",
         patterns=[r"Fatal exception in interrupt"],
         explain="A driver crashed while handling a hardware interrupt.",
         fix="Update LineOS. The full report shows the driver; report the code."),
    # ---- 2xxx: kernel bugs (oops)
    dict(code="LINE-2001", severity="crash", title="Kernel bug: NULL pointer",
         patterns=[r"kernel NULL pointer dereference", r"Unable to handle kernel NULL pointer"],
         explain="A part of the kernel or a driver used an empty memory address.",
         fix="Update LineOS. Report the code and the full report: it names the driver."),
    dict(code="LINE-2002", severity="crash", title="Kernel bug: bad memory access",
         patterns=[r"BUG: unable to handle page fault", r"BUG: unable to handle kernel paging request",
                   r"Unable to handle kernel paging request"],
         explain="A part of the kernel or a driver read memory it was not allowed to.",
         fix="Update LineOS. If it repeats, run MemTest86+."),
    dict(code="LINE-2003", severity="crash", title="Kernel bug: general protection fault",
         patterns=[r"general protection fault"],
         explain="The processor stopped an illegal operation inside the kernel.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-2008", severity="crash", title="Kernel bug: double fault",
         patterns=[r"double fault:", r"Kernel panic - not syncing: Machine halted"],
         explain="The processor hit an error while handling another error.",
         fix="Update LineOS. If it repeats, run MemTest86+ and report the code."),
    dict(code="LINE-2009", severity="crash", title="Kernel ran protected memory",
         patterns=[r"kernel tried to execute NX-protected page", r"Unable to handle kernel execute from non-executable memory"],
         explain="The kernel tried to run code from memory marked as data. The processor's protection stopped it.",
         fix="Update LineOS. Report the code: it can be a driver bug or damaged memory."),
    dict(code="LINE-2010", severity="crash", title="Kernel control-flow check failed",
         patterns=[r"CFI failure at", r"Missing ENDBR", r"control protection fault"],
         explain="A kernel protection found a jump to the wrong place in the code (Control-Flow Integrity).",
         fix="Update LineOS. Drivers built outside LineOS (DKMS) are the most common cause."),
    dict(code="LINE-2011", severity="crash", title="Kernel bug: stack segment fault",
         patterns=[r"stack segment:"],
         explain="The processor stopped a bad use of the kernel stack.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-2005", severity="crash", title="Kernel bug: invalid instruction",
         patterns=[r"invalid opcode:"],
         explain="The kernel hit a check that failed (BUG()) or an invalid instruction.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-2006", severity="crash", title="Kernel bug: divide error",
         patterns=[r"divide error:"],
         explain="A driver divided by zero.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-2004", severity="crash", title="Kernel bug (BUG)",
         patterns=[r"kernel BUG at", r"^BUG: ", r"\bOops: "],
         explain="The kernel found an internal error (oops).",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-1005", severity="crash", title="Fatal kernel error",
         patterns=[r"Fatal exception"],
         explain="The kernel crashed after an error it could not recover from.",
         fix="Update LineOS. Report the code with the full report."),
    dict(code="LINE-1000", severity="crash", title="Kernel panic",
         patterns=[r"Kernel panic - not syncing"],
         explain="The kernel stopped the system after a serious error.",
         fix="Update LineOS. Report the code with the full report."),
    # ---- causes found only when nothing above matched: the restart came while...
    dict(code="LINE-0101", severity="crash", title="Froze during sleep or wake-up",
         patterns=[r"PM: suspend entry[^\n]*$(?![\s\S]*PM: suspend exit)",
                   r"PM: hibernation: hibernation entry[^\n]*$(?![\s\S]*hibernation exit)"],
         explain="The computer went to sleep and did not wake up properly, so it had to be restarted.",
         fix="Update LineOS and the BIOS/UEFI. If it keeps happening, set the lid and the power button to 'Lock screen' "
             "instead of 'Sleep', and report the code with your computer model."),
    dict(code="LINE-0102", severity="warning", title="Restarted by the hardware watchdog",
         patterns=[r"watchdog: watchdog\d+: watchdog did not stop", r"watchdog: .*: (initiating system reboot|Watchdog timeout)"],
         explain="The computer's hardware watchdog restarted it because the system stopped answering.",
         fix="Look at the other reports from the same day. If it repeats, update LineOS and report the code."),
    dict(code="LINE-7001", severity="warning", title="Wi-Fi card firmware crashed",
         patterns=[r"iwlwifi .*: Microcode SW error detected", r"ath1[01]k\S* .*firmware crashed",
                   r"ath9k.*: (Failed to stop TX DMA|Chip reset failed)", r"mt7\d+\S* .*(Message \d+ .*timeout|firmware .*(crash|fail))",
                   r"rtw8\d\S* .*(firmware failed|failed to send h2c)", r"brcmfmac: .*(firmware has halted|bus is down)",
                   r"rtl8\d+\S*: .*(firmware|fw) .*(fail|error)"],
         explain="The Wi-Fi card's own software (firmware) stopped working before the restart.",
         fix="Update LineOS (new firmware). Turn off Wi-Fi power saving in the network settings. Report the code with the Wi-Fi card model."),
    dict(code="LINE-7002", severity="warning", title="Network card stopped sending",
         patterns=[r"NETDEV WATCHDOG: .* transmit queue \d+ timed out", r"r8169 .*: (rtl_\w+ cond == 1 \(loop: \d+, delay: \d+\)|link down.*error)",
                   r"e1000e .*: Detected Hardware Unit Hang"],
         explain="The wired network card stopped sending data before the restart.",
         fix="Update LineOS. Try another cable or port. For Realtek cards, the boot option pcie_aspm=off often helps."),
    dict(code="LINE-7003", severity="warning", title="Sound card stopped",
         patterns=[r"sof-audio-pci\S* .*(DSP panic|firmware crash|ipc timed out)", r"snd_hda_intel .*(azx_get_response timeout|No response from codec)",
                   r"snd_hda_codec\S* .*(failed|error)"],
         explain="The sound card or its processor (DSP) stopped answering before the restart.",
         fix="Update LineOS (new sound firmware). If there is no sound after a restart, report the code with your computer model."),
    dict(code="LINE-7004", severity="warning", title="Bluetooth adapter error",
         patterns=[r"Bluetooth: hci\d+: (Hardware error|command 0x\w+ tx timeout|Failed to .*firmware|Reading .* failed)"],
         explain="The Bluetooth adapter stopped answering before the restart.",
         fix="Turn Bluetooth off and on. Update LineOS. Report the code with your computer model."),
    dict(code="LINE-8001", severity="warning", title="Drivers do not match the kernel",
         patterns=[r"disagrees about version of symbol", r"Unknown symbol \w+ \(err -?\d+\)", r"version magic .* should be"],
         explain="Some drivers were built for a different kernel version, usually after an update that was interrupted.",
         fix="Run the update again (lineos-update), then restart. Drivers built outside LineOS (DKMS, NVIDIA) are rebuilt by the update."),
    dict(code="LINE-8003", severity="warning", title="Driver blocked by Secure Boot",
         patterns=[r"Lockdown: .*unsigned module loading is restricted", r"Loading of unsigned module is rejected",
                   r"module verification failed: signature and/or required key missing"],
         explain="Secure Boot stopped a driver that is not signed with a known key, so that device may not work.",
         fix="Use drivers from the LineOS repositories, or enroll the driver's key (mokutil), or turn Secure Boot off in the firmware settings."),
    dict(code="LINE-3010", severity="warning", title="Damaged memory taken out of use",
         patterns=[r"Memory failure: 0x\w+: ", r"soft_offline: "],
         explain="The kernel found a broken spot in the RAM and stopped using it, so the system kept running.",
         fix="Run MemTest86+ soon. Memory that keeps reporting this has to be replaced."),
    dict(code="LINE-5006", severity="warning", title="USB stick or memory card file system error",
         patterns=[r"FAT-fs \(.*\): (error|Filesystem has been set read-only|Directory bread)", r"exFAT-fs \(.*\): error"],
         explain="The file system of a USB stick or memory card (FAT or exFAT) has damaged data.",
         fix="Copy your files off the stick, then check it: 'fsck.vfat' or 'fsck.exfat', or format it again. Always use 'Eject' before unplugging."),
    dict(code="LINE-5007", severity="warning", title="Windows partition error (NTFS)",
         patterns=[r"ntfs3\(?\S*\)?: .*(corrupt|error|dirty|Fast startup|hibernat)", r"ntfs: \(device .*\): .*(error|corrupt)"],
         explain="A Windows (NTFS) partition has errors or was left half-closed by Windows Fast Startup.",
         fix="Start Windows, turn off Fast Startup, and run 'chkdsk /f' on that drive."),
    # ---- 6xxx: memory pressure (not a crash: warning)
    dict(code="LINE-6003", severity="warning", title="A program reached its memory limit",
         patterns=[r"Memory cgroup out of memory"],
         explain="A program or service used all the memory it was allowed and the system closed it. The rest kept running.",
         fix="Close the program's extra windows or tabs. If it is a service you set up, raise its MemoryMax limit."),
    dict(code="LINE-6001", severity="warning", title="Programs closed for lack of memory",
         patterns=[r"Out of memory: Killed process", r"oom-kill:"],
         explain="Memory ran out and the system closed a program to keep running.",
         fix="Close heavy programs or browser tabs, add swap (or zram), add RAM."),
    dict(code="LINE-6002", severity="warning", title="Not enough free memory for a driver",
         patterns=[r"page allocation failure: order:\d+"],
         explain="A driver asked for a block of memory and none was free, so that action failed.",
         fix="Close heavy programs, add swap (or zram), add RAM. Report the code if it comes with other errors."),
    dict(code="LINE-6004", severity="warning", title="Swap could not be used",
         patterns=[r"Unable to find swap-space signature", r"swapon: .*(failed|Invalid argument)"],
         explain="The swap partition or file is missing or damaged, so the computer ran with RAM only.",
         fix="Run 'sudo mkswap' on the swap partition or file again, or turn on zram."),
    # ---- 9xxx: programs that crashed before the restart (from the kernel's segfault lines)
    dict(code="LINE-9001", severity="warning", title="The desktop crashed",
         patterns=[r"(plasmashell|kwin_wayland|kwin_x11|Xorg|Xwayland|xfwm4|xfce4-panel|xfdesktop|labwc|sddm|lightdm|lineos-\S+)\[\d+\]: (segfault|general protection|trap)",
                   r"traps: (plasmashell|kwin_wayland|kwin_x11|Xorg|Xwayland|xfwm4|xfce4-panel)\[\d+\]"],
         explain="The desktop (window manager, panel or display server) crashed before the restart, so the screen may have frozen.",
         fix="Update LineOS. If the screen freezes again, press Ctrl+Alt+F3 to reach a text console before restarting, and report the code."),
    dict(code="LINE-9002", severity="warning", title="LineBrowser crashed",
         patterns=[r"(linebrowser|Isolated Web Co|Web Content|GeckoMain|Socket Process|RDD Process)\[\d+\]: (segfault|general protection|trap)"],
         explain="LineBrowser or one of its tabs crashed before the restart.",
         fix="Update LineBrowser. Open about:crashes in LineBrowser and send the crash to Line Inc. with this code."),
    dict(code="LINE-9003", severity="warning", title="A program crashed",
         patterns=[r"\S+\[\d+\]: segfault at", r"traps: \S+\[\d+\] (general protection|trap|invalid opcode)"],
         explain="A program crashed before the restart. The full report names it.",
         fix="Update LineOS. If the same program keeps crashing, report the code with the program's name."),
    # ---- 2xxx, last of all: a kernel warning is the only clue
    dict(code="LINE-2007", severity="warning", title="Kernel warning before the restart",
         patterns=[r"WARNING: CPU: \d+ PID: \d+ at "],
         explain="The kernel printed a warning shortly before the restart. It may or may not be the cause; the full report names the driver.",
         fix="Update LineOS. If restarts repeat, report the code with the full report."),
]
_COMPILED = [(c, [re.compile(p, re.M) for p in c["patterns"]]) for c in CODES]
BY_CODE = {c["code"]: c for c in CODES}


def classify(text, unclean=True):
    """Return (code dict, matching line) for a crash log, or None."""
    for code, patterns in _COMPILED:
        for p in patterns:
            m = p.search(text)
            if m:
                start = text.rfind("\n", 0, m.start()) + 1
                end = text.find("\n", m.end())
                return code, text[start:end if end >= 0 else None].strip()
    if unclean:
        return BY_CODE["LINE-0100"], ""
    return None


def read_pstore():
    """Text of the kernel crash logs kept by pstore (EFI variables / ramoops)."""
    parts, files = [], []
    for d in PSTORE_DIRS:
        for root, _, names in os.walk(d):
            for n in sorted(names):
                if n.startswith(("dmesg-", "console-")):
                    path = os.path.join(root, n)
                    try:
                        with open(path, errors="replace") as f:
                            parts.append(f.read())
                        files.append(path)
                    except OSError:
                        pass
    return "\n".join(parts), files


def system_info():
    info = {"kernel": os.uname().release, "machine": os.uname().machine}
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    info["system"] = line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    for key, path in (("model", "/sys/class/dmi/id/product_name"),
                      ("vendor", "/sys/class/dmi/id/sys_vendor"),
                      ("bios", "/sys/class/dmi/id/bios_version")):
        try:
            with open(path) as f:
                info[key] = f.read().strip()
        except OSError:
            pass
    return info


def write_report(code, line, log, when=None):
    when = when or time.time()
    os.makedirs(REPORTS, mode=0o755, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(when))
    name = f"{stamp}-{code['code']}"
    report = {
        "code": code["code"], "severity": code["severity"], "title": code["title"],
        "explain": code["explain"], "fix": code["fix"], "line": line,
        "time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(when)),
        "info": system_info(),
    }
    with open(os.path.join(REPORTS, name + ".json"), "w") as f:
        json.dump(report, f, indent=1)
    with open(os.path.join(REPORTS, name + ".txt"), "w") as f:
        f.write(report_text(report) + "\n\n---- kernel messages before the crash ----\n" + log[-60000:])
    for ext in (".json", ".txt"):
        os.chmod(os.path.join(REPORTS, name + ext), 0o644)
    return os.path.join(REPORTS, name)


def report_text(r):
    info = "\n".join(f"  {k}: {v}" for k, v in r.get("info", {}).items())
    return (f"LineOS crash report\n"
            f"Error code: {r['code']} - {r['title']}\n"
            f"Time: {r['time']}\n\n"
            f"What happened: {r['explain']}\n"
            f"What you can do: {r['fix']}\n\n"
            f"Report it at {CONTACT_URL} -> Contact, or email {CONTACT_EMAIL} with this code.\n"
            + (f"\nKernel message: {r['line']}\n" if r.get("line") else "")
            + f"\nSystem:\n{info}")


def reports():
    """All reports, newest first: [(path without extension, dict)]."""
    out = []
    if os.path.isdir(REPORTS):
        for n in sorted(os.listdir(REPORTS), reverse=True):
            if n.endswith(".json"):
                try:
                    with open(os.path.join(REPORTS, n)) as f:
                        out.append((os.path.join(REPORTS, n[:-5]), json.load(f)))
                except (OSError, ValueError):
                    pass
    return out


def codes_txt():
    """The LINEOS-ERROR-CODES.txt document."""
    groups = [("0", "Tests and unexpected restarts"), ("1", "Kernel panics"),
              ("2", "Kernel bugs (oops)"), ("3", "Hardware"), ("4", "Graphics drivers"),
              ("5", "File systems and disks"), ("6", "Memory"), ("7", "Network, sound and Bluetooth"),
              ("8", "Boot, updates and drivers"), ("9", "Programs")]
    out = ["LineOS and LineOS Lite - error codes",
           "====================================",
           "",
           "When LineOS crashes, the computer restarts and, after you log in, a",
           "full-screen report shows an error code like LINE-2001. This file",
           "explains every code.",
           "",
           f"Report a crash: {CONTACT_URL} -> Contact, or email {CONTACT_EMAIL}.",
           "Send the code and the report file (it is in /var/lib/line-crash/reports;",
           "'line-crash list' shows them). Reports never leave your",
           "computer unless you send them.",
           "",
           "Commands:",
           "  line-crash list           all crash reports on this computer",
           "  line-crash show [FILE]    show the newest (or a given) report",
           "  line-crash screen         open the crash screen for the newest report",
           "  line-crash test           make a test report (LINE-0001), no real crash",
           "  line-crash codes          print this list",
           "",
           "Severity: CRASH = the system stopped and restarted (full-screen report);",
           "WARNING = the system kept running or the cause is unknown (notification).",
           ""]
    for digit, title in groups:
        out += ["", f"{digit}xxx  {title}", "-" * (6 + len(title))]
        for c in sorted((c for c in CODES if c["code"][5] == digit), key=lambda c: c["code"]):
            out += ["", f"{c['code']}  {c['title']}  [{c['severity'].upper()}]",
                    f"  What happened:   {c['explain']}",
                    f"  What you can do: {c['fix']}"]
    return "\n".join(out) + "\n"
