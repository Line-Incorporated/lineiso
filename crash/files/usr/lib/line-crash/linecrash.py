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
         patterns=[r"Machine [Cc]heck", r"\bmce: \[Hardware Error\]", r"Hardware Error"],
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
                   r"thermal thermal_zone\d+: critical"],
         explain="A part of the computer got too hot and the system stopped to protect it.",
         fix="Clean the fans and air vents, do not block them, check the thermal paste."),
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
    dict(code="LINE-5004", severity="crash", title="Disk switched to read-only",
         patterns=[r"Remounting filesystem read-only", r"remounted read-only"],
         explain="The system disk was switched to read-only after an error, so programs could not save.",
         fix="Restart. If it repeats, check the disk (LINE-3005) and the file system."),
    # ---- 1xxx: kernel panics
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
    dict(code="LINE-1004", severity="crash", title="Fatal error in an interrupt",
         patterns=[r"Fatal exception in interrupt"],
         explain="A driver crashed while handling a hardware interrupt.",
         fix="Update LineOS. The full report shows the driver; report the code."),
    # ---- 2xxx: kernel bugs (oops)
    dict(code="LINE-2001", severity="crash", title="Kernel bug: NULL pointer",
         patterns=[r"kernel NULL pointer dereference"],
         explain="A part of the kernel or a driver used an empty memory address.",
         fix="Update LineOS. Report the code and the full report: it names the driver."),
    dict(code="LINE-2002", severity="crash", title="Kernel bug: bad memory access",
         patterns=[r"BUG: unable to handle page fault", r"BUG: unable to handle kernel paging request"],
         explain="A part of the kernel or a driver read memory it was not allowed to.",
         fix="Update LineOS. If it repeats, run MemTest86+."),
    dict(code="LINE-2003", severity="crash", title="Kernel bug: general protection fault",
         patterns=[r"general protection fault"],
         explain="The processor stopped an illegal operation inside the kernel.",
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
    # ---- 6xxx: memory pressure (not a crash: warning)
    dict(code="LINE-6001", severity="warning", title="Programs closed for lack of memory",
         patterns=[r"Out of memory: Killed process", r"oom-kill:"],
         explain="Memory ran out and the system closed a program to keep running.",
         fix="Close heavy programs or browser tabs, add swap (or zram), add RAM."),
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
              ("5", "File systems and disks"), ("6", "Memory")]
    out = ["LineOS and LineOS Lite - error codes",
           "====================================",
           "",
           "When LineOS crashes, the computer restarts and, after you log in, a",
           "full-screen report shows an error code like LINE-2001. This file",
           "explains every code.",
           "",
           f"Report a crash: {CONTACT_URL} -> Contact, or email {CONTACT_EMAIL}.",
           "Send the code and the report file (it is in /var/lib/line-crash/reports;",
           "the crash screen has a 'Save report' button). Reports never leave your",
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
