<p align="center">
  <img src="airootfs/usr/share/icons/hicolor/256x256/apps/lineos.png" width="128" height="128" alt="LineOS Logo" />
</p>

<h1 align="center">LineOS</h1>

<p align="center">
  <b>A fast, beautiful, rolling-release Linux desktop built on Arch Linux and KDE Plasma.</b><br/>
  <sub>Version 1.0 Full Release · codename <b>Cookie</b></sub>
</p>

<p align="center">
  <a href="https://lineinc.ro"><img src="https://img.shields.io/badge/Website-lineinc.ro-00E676?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Website" /></a>
  <a href="https://discord.gg/w4F7QAuHBf"><img src="https://img.shields.io/badge/Discord-Join%20Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord" /></a>
  <a href="https://github.com/Line-Incorporated/lineiso"><img src="https://img.shields.io/badge/GitHub-Line%20Inc.-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Based%20on-Arch%20Linux-1793D1?style=flat-square&logo=archlinux&logoColor=white" alt="Arch Linux" />
  <img src="https://img.shields.io/badge/Desktop-KDE%20Plasma-1D99F3?style=flat-square&logo=kde&logoColor=white" alt="KDE Plasma" />
  <img src="https://img.shields.io/badge/Session-Wayland-FFBC00?style=flat-square&logo=wayland&logoColor=black" alt="Wayland" />
  <img src="https://img.shields.io/badge/Arch-x86__64-34C759?style=flat-square" alt="x86_64" />
  <img src="https://img.shields.io/badge/Packages-Signed-34C759?style=flat-square&logo=gnuprivacyguard&logoColor=white" alt="Signed packages" />
  <a href="https://github.com/Line-Incorporated/lineiso/actions/workflows/lineos-repo.yml"><img src="https://img.shields.io/github/actions/workflow/status/Line-Incorporated/lineiso/lineos-repo.yml?branch=main&style=flat-square&label=LineOS%20repo" alt="LineOS repository build" /></a>
</p>

---

**LineOS** is a desktop operating system officially developed by **Line Inc.** It is
built on Arch Linux and the EndeavourOS tooling and ships a polished KDE Plasma desktop.
You get the newest software from a rolling release, a simple graphical installer and
LineOS updates delivered straight through `pacman`.

This repository builds the LineOS installer ISO and the LineOS packages.

<p align="center">
  <img src="docs/screenshots/desktop-welcome.png" width="90%" alt="LineOS live desktop with LineOS Welcome" />
</p>

<p align="center">
  <a href="#-screenshots">Screenshots</a> ·
  <a href="#%EF%B8%8F-under-the-hood">Under the Hood</a> ·
  <a href="#-system-requirements">System Requirements</a> ·
  <a href="#%EF%B8%8F-features">Features</a> ·
  <a href="#-getting-lineos">Getting LineOS</a> ·
  <a href="#%EF%B8%8F-building-the-iso">Building</a> ·
  <a href="#-official-links--community">Community</a>
</p>

---

## 🆕 New editions and tools

Part of LineOS 1.0, now in testing before the release. Some pictures show the Romanian interface; English is included too.

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-senior.png" alt="Senior: six big buttons" /><br/><sub><b>Senior: six big buttons</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/senior-family.png" alt="Senior: set up by the family" /><br/><sub><b>Senior: set up by the family</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/senior-reminder.png" alt="Senior: reminders" /><br/><sub><b>Senior: reminders</b></sub></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-family.png" alt="Family: time limits and web filter" /><br/><sub><b>Family: time limits and web filter</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-kiosk.png" alt="Kiosk: a public computer" /><br/><sub><b>Kiosk: a public computer</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-studio.png" alt="Studio: for creators" /><br/><sub><b>Studio: for creators</b></sub></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-gaming.png" alt="Gaming: starts in Steam" /><br/><sub><b>Gaming: starts in Steam</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/edition-server.png" alt="Server: the family server page" /><br/><sub><b>Server: the family server page</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/homework-teacher.png" alt="Education: collecting homework" /><br/><sub><b>Education: collecting homework</b></sub></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/line-apps-linux.png" alt="Line Apps: Linux apps" /><br/><sub><b>Line Apps: Linux apps</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/line-apps-windows.png" alt="Line Apps: Windows apps (Wine)" /><br/><sub><b>Line Apps: Windows apps (Wine)</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/line-doctor.png" alt="Line Doctor" /><br/><sub><b>Line Doctor</b></sub></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/move-from-windows.png" alt="Move from Windows" /><br/><sub><b>Move from Windows</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/save-my-photos.png" alt="Save my photos" /><br/><sub><b>Save my photos</b></sub></td>
    <td align="center" width="33%"><img src="docs/screenshots/new/new-owner.png" alt="A donated computer greets its new owner" /><br/><sub><b>A donated computer greets its new owner</b></sub></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/new/crash-screen.png" alt="Crash screen with a LINE code" /><br/><sub><b>Crash screen with a LINE code</b></sub></td>
  </tr>
</table>

## 📸 Screenshots

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/boot-menu-uefi.png" alt="UEFI boot menu" /><br/><sub><b>UEFI boot menu</b></sub></td>
    <td align="center"><img src="docs/screenshots/boot-menu-bios.png" alt="BIOS boot menu" /><br/><sub><b>BIOS (legacy) boot menu</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/boot-animation.png" alt="LineOS boot animation" /><br/><sub><b>LineOS boot animation</b></sub></td>
    <td align="center"><img src="docs/screenshots/boot-spinner.png" alt="LineOS loading screen" /><br/><sub><b>Loading screen</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/installer.png" alt="LineOS installer, full screen" /><br/><sub><b>"Install LineOS" in the boot menu: the installer, full screen</b></sub></td>
    <td align="center"><img src="docs/screenshots/installing.png" alt="Installing LineOS" /><br/><sub><b>Installing</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/edition-lineos.png" alt="Edition page: LineOS" /><br/><sub><b>Edition page: LineOS (home and work)</b></sub></td>
    <td align="center"><img src="docs/screenshots/edu/edition-edu.png" alt="Edition page: LineOS Education Edition" /><br/><sub><b>Edition page: LineOS Education Edition</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/install-summary.png" alt="Installer summary" /><br/><sub><b>Summary before installing</b></sub></td>
    <td align="center"><img src="docs/screenshots/install-done.png" alt="Installation finished" /><br/><sub><b>Installation finished</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/first-start.png" alt="First start: the assistant says hello" /><br/><sub><b>First start: the assistant (opens once)</b></sub></td>
    <td align="center"><img src="docs/screenshots/first-start-account.png" alt="First start: Line account" /><br/><sub><b>First start: Line account (optional)</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/desktop-installed.png" alt="Installed LineOS desktop" /><br/><sub><b>Installed LineOS</b></sub></td>
    <td align="center"><img src="docs/screenshots/fastfetch-installed.png" alt="System information on an installed LineOS" /><br/><sub><b>System information (fastfetch) on an installed LineOS</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/fastfetch.png" alt="fastfetch on LineOS" /><br/><sub><b>fastfetch with the Line Inc. logo</b></sub></td>
    <td align="center">
      <img src="airootfs/usr/share/lineos/backgrounds/lineos-wallpaper-01.jpg" width="48%" alt="LineOS wallpaper 1" />
      <img src="airootfs/usr/share/lineos/backgrounds/lineos-wallpaper-02.jpg" width="48%" alt="LineOS wallpaper 2" /><br/>
      <img src="airootfs/usr/share/lineos/backgrounds/lineos-wallpaper-03.jpg" width="48%" alt="LineOS wallpaper 3" />
      <img src="airootfs/usr/share/lineos/backgrounds/lineos-wallpaper-04.jpg" width="48%" alt="LineOS wallpaper 4" /><br/>
      <sub><b>Official LineOS wallpapers</b></sub>
    </td>
  </tr>
</table>

---

## ⚙️ Under the Hood

- **Base**: **Arch Linux**, a rolling release, so you always get the newest kernel, drivers and apps. The **EndeavourOS** repository is also enabled.
- **Kernel**: the latest stable **Linux** kernel, with AMD and Intel microcode loaded early.
- **Desktop**: **KDE Plasma** on **Wayland**, with the LineOS look and feel and the Plasma Login Manager.
- **Audio**: **PipeWire** with WirePlumber, including PulseAudio and JACK compatibility.
- **Package Management**: `pacman`, plus the `yay` AUR helper, preinstalled.
- **LineOS Repository**: `[lineos]` is a signed pacman repository that delivers LineOS branding, features and fixes.

---

## 💻 System Requirements

| | Minimum | Recommended |
| --- | --- | --- |
| **Processor** | 64-bit x86_64 CPU (Intel or AMD) | Quad-core CPU or better |
| **Memory (RAM)** | 4 GB | 8 GB or more |
| **Storage** | 20 GB | 50 GB SSD or more |
| **Graphics** | Any Intel, AMD or NVIDIA GPU | GPU with Vulkan support |
| **Firmware** | UEFI or legacy BIOS | UEFI, with Secure Boot **disabled** |
| **Install media** | 8 GB USB drive (the ISO is about 4 GB) | USB 3.0 drive |
| **Internet** | Not required (offline install) | Required for the online install and updates |

**Graphics drivers**:
- **Intel and AMD**: Mesa with Vulkan, plus Intel media drivers for hardware video decoding.
- **NVIDIA**: the open kernel driver `nvidia-open` for GTX 16 / RTX 20 series and newer. Older cards use Nouveau.
- **Virtual machines**: works in VirtualBox, VMware and QEMU/KVM (SPICE), with guest tools included. In VirtualBox choose *Arch Linux (64-bit)*, 4 GB of memory, VMSVGA graphics with 128 MB, and EFI without Secure Boot or BIOS.

---

## 🛡️ Features

### 🚀 Easy Installation
- **LineOS Setup**: choose *Install LineOS* in the boot menu and the installer opens full screen.
- **First start**: a short assistant helps with Wi-Fi and the Line account. It opens once and never again.
- **LineOS Welcome**: starts with the live session and installs LineOS in one click.
- **Calamares Installer**, rebranded for LineOS, with two modes:
  - **Offline**: installs the KDE Plasma desktop exactly as on the ISO. No internet needed.
  - **Online**: downloads the latest packages and lets you choose more software during setup,
    including another desktop: **KDE Plasma** (the LineOS default, with the full LineOS look), **GNOME**, **Xfce**,
    **Cinnamon**, **MATE**, **Budgie**, **LXQt**, **LXDE** or the **i3** tiling window manager.
- **Multilingual Installer**: starts in English and keeps whichever language you pick.
- **Filesystems**: Btrfs, ext4, XFS, F2FS and more, with optional disk encryption (LUKS).

### 🔄 Updates Built In
- **One Command**: `lineos-update`, or the **Update LineOS** button in LineOS Welcome, updates LineOS, Arch and all your apps together.
- **Signed Packages**: every LineOS package and the repository database are signed with the LineOS key, and pacman requires those signatures.
- **Fast Mirrors**: tools to rank mirrors and refresh keyrings are one click away in LineOS Welcome.

### 🎨 LineOS Design
- **Boot Animation**: a custom LineOS Plymouth intro from power-on to the desktop.
- **18 Official Wallpapers**: 12 LineOS photos plus 6 branded designs (Dark, Lines, Waves, Grid, Rings, Aurora), built into Plasma.
- **LineOS Look and Feel**: a dark Breeze theme, LineOS Start button, branded login screen and boot menus.
- **fastfetch**: shows system info with the Line Inc. logo in the terminal.
- **LineOS on Every Desktop**: GNOME, Xfce, Cinnamon, MATE, Budgie, LXQt, LXDE and i3 start with the LineOS wallpaper,
  the **LineOS Dark** theme in LineOS green, the LineOS logo on the start button and the LineOS login screen
  (screenshots below). Desktop updates cannot bring the stock look back.

| Xfce | Cinnamon | MATE |
| --- | --- | --- |
| <img src="docs/screenshots/desktops/xfce.jpg" alt="LineOS with Xfce" /> | <img src="docs/screenshots/desktops/cinnamon.jpg" alt="LineOS with Cinnamon" /> | <img src="docs/screenshots/desktops/mate.jpg" alt="LineOS with MATE" /> |
| **LXQt** | **LXDE** | **i3** |
| <img src="docs/screenshots/desktops/lxqt.jpg" alt="LineOS with LXQt" /> | <img src="docs/screenshots/desktops/lxde.jpg" alt="LineOS with LXDE" /> | <img src="docs/screenshots/desktops/i3.jpg" alt="LineOS with i3" /> |


### 📦 Apps Out of the Box
The apps that come with LineOS have Line names and icons. They are the unchanged apps of KDE
and other projects (the original name is in brackets) and the menu search finds both names.
`sudo lineos-app-names --remove` gives the original names back until the next update.

- **Web**: Line Browser
- **Files & Archives**: Line Files (Dolphin), Line Archive (Ark)
- **Media**: Line Player (Haruna), Line Photos (Gwenview), Line Screenshot (Spectacle)
- **Documents**: Line Reader (Okular), Line Editor (Kate), Line Notepad (KWrite), Line Calculator (KCalc)
- **System**: Settings, Line Terminal (Konsole), Line Monitor (Plasma System Monitor), Line Disks (KDE Partition Manager), Line System Info (Info Center), Plasma Disks
- **Connectivity**: KDE Connect, Bluetooth, printing, NetworkManager with OpenVPN and OpenConnect VPNs
- **Security**: firewalld with a tray applet

### 🏫 Education Edition
For schools: a teacher (administrator) and a student account, the LineOS Education Panel, terminal control and classroom monitoring with Veyon. See [LineOS Education Edition](#-lineos-education-edition).

### 🧰 Live USB Rescue Toolkit
The live ISO also works as a rescue disk. It includes **GParted**, **Clonezilla**, **fsarchiver**,
**grsync**, **smartmontools**, **inxi**, **memtest86+** (BIOS and UEFI) and the Arch install
scripts (`arch-chroot`) for repairing an installed system.

---

## 🏫 LineOS Education Edition

LineOS for schools. There are two kinds of accounts on every computer: the **administrator** (the teacher or the IT person) and the **student**. The administrator decides in one window, the **LineOS Education Panel**, what students can do: whether they can use a terminal and which commands, which apps, which settings, USB sticks, websites. A teacher's computer can watch and control the whole classroom with **Veyon**.

| Student | Terminal | Restrictions | Classroom |
|:---:|:---:|:---:|:---:|
| ![Student](docs/screenshots/edu/panel-student.png) | ![Terminal](docs/screenshots/edu/panel-terminal.png) | ![Restrictions](docs/screenshots/edu/panel-restrictions.png) | ![Classroom](docs/screenshots/edu/panel-classroom.png) |

**In use** (tested on an installed Education Edition):

| First login of the administrator | Login screen: teacher and student | Student desktop |
|:---:|:---:|:---:|
| ![First login](docs/screenshots/edu/first-login.png) | ![Login screen](docs/screenshots/edu/login-screen.png) | ![Student desktop](docs/screenshots/edu/student-desktop.png) |
| **Terminal: ask** (an administrator opens it with their password) | **Terminal: off** | **Admin commands**: `sudo` only for the commands the administrator allowed |
| ![Terminal ask](docs/screenshots/edu/terminal-ask.png) | ![Terminal off](docs/screenshots/edu/terminal-off.png) | ![Admin commands](docs/screenshots/edu/terminal-admin-command.png) |
| **Veyon Master**: the teacher sees the student's screen live | **Student computer**: KDE asks once to allow Veyon | **System information** on the teacher's computer |
| ![Veyon Master](docs/screenshots/edu/veyon-master.png) | ![Veyon permission](docs/screenshots/edu/veyon-student-prompt.png) | ![fastfetch](docs/screenshots/edu/fastfetch-teacher.png) |
| **Lock**: the teacher locks the student computers | **What the student sees** when locked | **Remote control**: the teacher opens a folder on the student's computer |
| ![Lock](docs/screenshots/edu/veyon-lock-teacher.png) | ![Locked](docs/screenshots/edu/veyon-locked-student.png) | ![Remote control](docs/screenshots/edu/veyon-remote-control.png) |
| **Text message** from the teacher | **What the student sees** | |
| ![Text message](docs/screenshots/edu/veyon-text-message.png) | ![Message on the student computer](docs/screenshots/edu/veyon-message-student.png) | |

### Installing

1. Boot the LineOS ISO and start the installer.
2. On the **Edition** page (right after the welcome page) choose **LineOS Education Edition**.
3. The account you create in the installer is the **administrator**. Use the teacher's or the IT person's name, not the students'.
4. At the administrator's first login the **Education Panel** opens for the setup:
   - pick a template
   - create the **student** account
   - choose whether this is a **teacher** or a **student** computer
   - press **Save and apply**

An installed LineOS can become an Education Edition computer too:
Add the repository to `/etc/pacman.conf`:
```ini
[lineos-edu]
SigLevel = Required
Server = https://line-incorporated.github.io/lineiso/edu/$arch
```
then:
```sh
sudo pacman -Sy lineos-edu veyon
sudo lineos-edu-enable
```

### How it works

| | Administrator | Student |
|---|---|---|
| Account | made in the installer, member of `wheel` | made in the Education Panel, member of `lineos-student`, never in `wheel` |
| Administrator rights (`sudo`) | yes | no; only the administrator commands you allow |
| Education Panel | opens with the administrator password | cannot open it |
| Terminal | normal | as chosen in the panel |
| Rules | none | everything set in the panel |

- The rules are applied by `lineos-edu-apply` (root). It runs when you press **Save and apply**, at every start, and after every update, so an update can never undo a rule.
- Students get new rules at their next login.
- Everything set in the panel is stored in `/etc/lineos-edu/policy.json`.

### The Education Panel

Open **LineOS Education Panel** from the app menu (it asks for the administrator password).

| Tab | What you set |
|---|---|
| **Student** | template, student login name and password, reset the student account at every start (a clean desktop for each class, optionally keeping the Documents folder), "use the student's current desktop as the clean state" |
| **Terminal** | terminal mode, allowed commands, administrator commands without a password, banned programs |
| **Apps** | tick the apps students may not use: they disappear from the student's menu and cannot be started |
| **Restrictions** | settings, wallpaper, USB, software, network, web filter, browser, consoles, boot menu |
| **Classroom** | teacher or student computer, classroom key, list of student computers, Veyon Master |

### Terminal control

When a student opens a terminal, what happens depends on the mode:

| Mode | What the student gets |
|---|---|
| **Off** | "The terminal is turned off on this computer by your administrator." |
| **Administrator password** | The terminal is locked. An administrator types their password at the student's computer and the terminal opens. |
| **Allowed commands only** | A terminal where only the commands on the **Allowed commands** list run. Pipes, redirections and variables are not allowed. `commands` shows the list. |
| **Open** | A normal terminal. |

The three lists on the Terminal tab:
- **Allowed commands**: one word (e.g. `ls`, `python3`) allows that command with any arguments.
- **Run as administrator, no password**: exact commands students may run with `sudo`, e.g. `sudo pacman -Sy`. Nothing else runs as administrator.
- **Banned for students**: programs students cannot start at all, from the terminal, the menu or any app (e.g. `ssh`, `nmap`). The administrator can still use them.

The desktop login and apps always work normally: the rules only change what a student can do in a terminal window and which programs they may start.

### Templates

| Template | For | In short |
|---|---|---|
| **Primary school (strict)** | young pupils | terminal off, everything locked, student account reset at every start (Documents kept) |
| **Secondary school** | most classes | terminal with administrator password, settings and software locked, family web filter |
| **IT class (programming)** | programming lessons | terminal open, network attack tools banned |
| **Terminal lessons** | learning the command line | only the allowed commands run |
| **Exam mode** | tests | everything locked, nothing kept between starts |

A template only fills in the panel: change anything you want, then press **Save and apply**.

### Restrictions

| Restriction | What it does |
|---|---|
| Lock the desktop settings | students cannot change the panel, system settings, users or network setup (Plasma kiosk, Xfce kiosk and dconf locks) |
| Lock the wallpaper | the school wallpaper stays |
| Block USB sticks and other drives | students cannot open USB sticks, memory cards or external disks |
| Block installing software and add-ons | no app installs, no Flatpaks, no browser add-ons, no administrator tools |
| Lock the network settings | Wi-Fi and network setup stay as the administrator set them |
| Family web filter | adult websites blocked and SafeSearch forced (CleanBrowsing Family DNS); private browsing off, so the filter cannot be bypassed with DNS over HTTPS |
| Turn off the browser developer tools | also blocks `about:config` in Line Browser |
| Turn off the text consoles | Ctrl+Alt+F2...F6 no longer open a text login |
| Protect the boot menu with a password | LineOS starts normally; changing boot options needs the boot password (user `lineosadmin`) |

### Classroom with Veyon

[Veyon](https://veyon.io) 4.11 is included. The teacher's computer runs **Veyon Master** and can, for every student computer:
- see the screens live
- take over a computer
- lock the screens
- show the teacher's screen to everyone
- send messages
- open websites or programs
- log students off
- restart or turn the computers off

Setting up a classroom (once):
1. **Teacher computer**: Education Panel > **Classroom**. Choose **Teacher computer**, press **Create the classroom key and save it**, and save the key file on a USB stick.
2. **Every student computer**: Education Panel > **Classroom**. Choose **Student computer**, press **Import the teacher's classroom key**, then **Save and apply**.
3. **Teacher computer**: press **Find student computers on this network**, or type their names or IP addresses. Press **Save and apply**, then **Open the classroom (Veyon Master)**.

Only a computer that has the classroom key can connect to the student computers. The firewall is opened automatically: port 11100 on student computers, and 11400 on the teacher computer for showing the teacher's screen. A teacher using Windows can install Veyon for Windows and import the same key.

> **Note:** LineOS uses Plasma on Wayland. Veyon 4.11 supports Wayland, but that support is still marked experimental: on some computers Plasma asks the student once to allow screen sharing. LineOS Lite (Xfce, X11) is fully supported.

### Updates

The Education Edition updates together with the rest of LineOS (`lineos-update` or the update notification). Its packages come from their own repository, with their own page listing the latest Education updates (for example a new Veyon version): **[LineOS Education Edition updates](https://line-incorporated.github.io/lineiso/edu/)**.

### For administrators

| Command | What |
|---|---|
| `sudo lineos-edu-panel` | the Education Panel |
| `sudo lineos-edu-apply` | apply `/etc/lineos-edu/policy.json` again |
| `sudo lineos-edu-enable` | turn the Education Edition on |
| `sudo lineos-edu-enable --disable` | turn it off again: every rule is removed |

- The templates are in `/usr/share/lineos-edu/templates/`; you can add your own `.json` there.
- Tip: also set a BIOS/UEFI password and turn off booting from USB, so students cannot start another system.

---

## 📥 Getting LineOS

1. Download the latest ISO from **[lineinc.ro](https://lineinc.ro)**.
2. Write it to a USB drive with [Ventoy](https://www.ventoy.net), [balenaEtcher](https://etcher.balena.io) or [Rufus](https://rufus.ie) (use **DD mode**).
3. Boot from the USB drive, try LineOS in the live session, then click **Install LineOS**.

Already running LineOS? Stay up to date with:

```bash
lineos-update
```

---

## 🛠️ Building the ISO

Build on an Arch Linux system (or in an `archlinux` Docker container) as root. The build
needs `archiso`, `arch-install-scripts`, `base-devel` and the EndeavourOS repository
enabled on the build host.

```bash
git clone https://github.com/Line-Incorporated/lineiso.git
cd lineiso
./prepare.sh            # as a normal user: live wallpaper date, Calamares package
sudo ./mkarchiso -v .   # produces out/LineOS-1.0-Cookie.iso
```

<details>
<summary><b>Where the LineOS branding lives</b></summary>

| What | Where |
| --- | --- |
| 18 official wallpapers | `airootfs/usr/share/lineos/backgrounds/`, as KDE wallpaper packages *LineOS 01..12* and *LineOS Dark, Lines, Waves, Grid, Rings, Aurora* (LineOS-13..18) in `airootfs/usr/share/wallpapers/` |
| Live session wallpaper | `airootfs/root/livewall.png` (build date is added by `prepare.sh`) |
| Installed system wallpaper | `airootfs/root/lineos-wallpaper.png`, `lineos-wallpaper-01.jpg` |
| Logo / Start button icon | `airootfs/usr/share/icons/hicolor/*/apps/lineos.png` (+ `start-here-kde`, `distributor-logo`), `airootfs/usr/share/pixmaps/` |
| Plasma look and feel | `airootfs/usr/share/plasma/look-and-feel/com.lineos.breezedark.desktop` |
| Login screen | `airootfs/etc/plasmalogin.conf.d/10-lineos.conf` |
| Boot splash (BIOS) | `syslinux/splash.png` |
| Boot animation | `airootfs/usr/share/plymouth/themes/lineos/` |
| os-release, lsb-release, issue | `airootfs/usr/bin/lineos-branding` + pacman hook `zz-lineos-branding.hook` |
| fastfetch | `airootfs/etc/xdg/fastfetch/config.jsonc` |
| Other desktops: theme, icons, wallpaper lists | `airootfs/usr/share/themes/LineOS-Dark/`, `airootfs/usr/share/icons/LineOS/`, `airootfs/usr/share/*-background-properties/lineos.xml` |
| Other desktops: default settings | `airootfs/usr/share/glib-2.0/schemas/99_lineos.gschema.override` (GNOME, Cinnamon, MATE, Budgie), `lineos-branding` (Xfce, LXQt, LXDE, login screen), `airootfs/etc/xdg/i3/` (i3) |
| Welcome / installer launcher | `airootfs/usr/bin/lineos-welcome` |
| Calamares installer | `airootfs/usr/share/lineos/calamares-branding/`, `airootfs/usr/share/lineos/scripts/` |

</details>

<details>
<summary><b>How LineOS updates reach installed systems</b></summary>

LineOS has its own pacman repository, `[lineos]`, published on GitHub Pages:
`https://line-incorporated.github.io/lineiso/x86_64`. It holds three packages built from
`airootfs/` and `pkgbuilds/`:

* `lineos-branding` - os-release, wallpapers, icons, Plasma look and feel, login screen, boot animation
* `lineos-welcome` - LineOS Welcome and the `lineos-update` command
* `lineos-keyring` - the public key that signs the LineOS packages

How an update reaches users:

1. Change files under `airootfs/` (or `pkgbuilds/lineos-*`), commit and push to `main`.
2. GitHub Actions (`.github/workflows/lineos-repo.yml`) builds the packages with a
   higher version (`pkgbuilds/lineos-version`) and publishes the repository.
3. Users run `lineos-update` (or `sudo pacman -Syu`, or the "Update LineOS" button in
   LineOS Welcome) and get the LineOS update together with Arch and EndeavourOS updates.

New files that installed systems should receive must also be listed in the
PKGBUILD's `_files` (lineos-branding) or `package()` (lineos-welcome).

One-time setup: GitHub, `Line-Incorporated/lineiso`, Settings, Pages, Source: "GitHub Actions".

</details>

<details>
<summary><b>Package signing</b></summary>

Every package and the repository database are signed with the LineOS key
`6512 D4ED F472 0AE7 D26B  0BD8 F4E7 BD86 8B40 FF28`
(LineOS Package Signing, packages@lineinc.ro); pacman requires the signatures
(`SigLevel = Required`). The public key ships in `lineos-keyring`
(`pkgbuilds/lineos-keyring/`) and on the repository website (`lineos.asc`).

The private key is a GitHub Actions secret (`LINEOS_SIGNING_KEY`) and must
never be committed. Keep the offline backup (private key + revocation
certificate) somewhere safe; if the key is ever leaked, publish the revocation
certificate and ship a new key in `lineos-keyring`.

</details>

---

## 🌐 Official Links & Community

- 🌐 **Official Website**: [lineinc.ro](https://lineinc.ro)
- 🏦 **PayPal**: [Support us!](https://www.paypal.me/lineincofficial)
- ✉️ **Support & Contact**: [lineinc.ro/contact/](https://lineinc.ro/contact/)
- 💬 **Discord Community**: [discord.gg/w4F7QAuHBf](https://discord.gg/w4F7QAuHBf)
- 🐙 **GitHub Repository**: [github.com/Line-Incorporated/lineiso](https://github.com/Line-Incorporated/lineiso)

---

## 📄 License

LineOS branding, artwork and the Line Inc. logo are Copyright © 2026 Line Inc. All rights reserved.

The ISO build scripts are based on archiso and the EndeavourOS ISO tooling and remain
licensed under the **GNU General Public License v3** (see [`LICENSE`](LICENSE)).
Third-party packages included in the ISO keep their own licenses.

<p align="center">
  <b>Copyright © 2026 Line Inc. All rights reserved.</b>
</p>
