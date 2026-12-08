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
    <td align="center"><img src="docs/screenshots/install-mode.png" alt="Choosing online or offline install" /><br/><sub><b>Online or offline install</b></sub></td>
    <td align="center"><img src="docs/screenshots/installer.png" alt="LineOS installer" /><br/><sub><b>LineOS installer (Calamares)</b></sub></td>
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
- **Virtual machines**: works in VirtualBox, VMware and QEMU/KVM (SPICE), with guest tools included.

---

## 🛡️ Features

### 🚀 Easy Installation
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
- **Web**: Firefox
- **Files & Archives**: Dolphin, Ark
- **Media**: Haruna video player, Gwenview image viewer, Spectacle screenshots
- **Documents**: Okular, Kate, KCalc
- **System**: Konsole, System Monitor, Partition Manager, Plasma Disks, Info Center
- **Connectivity**: KDE Connect, Bluetooth, printing, NetworkManager with OpenVPN and OpenConnect VPNs
- **Security**: firewalld with a tray applet

### 🏫 LineOS Education Edition
Pick **LineOS Education Edition** on the installer's new **Edition** page (after the welcome page):
- **Two accounts**: the account made in the installer is the administrator (teacher); the **student** account is made at the first login. Students are never administrators.
- **LineOS Education Panel** (menu, administrator password): one window for every rule. Its tabs are **Student**, **Terminal**, **Apps**, **Restrictions** and **Classroom**.
- **Terminal control**: four modes.
  - **Off**.
  - **Administrator password**: the administrator's password opens the terminal.
  - **Allowed commands only**: no pipes or redirections.
  - **Open**.

  The administrator can also ban programs everywhere, not only in the terminal, and let students run chosen administrator commands (e.g. `sudo pacman -Sy`) without a password.
- **Templates**: Primary school, Secondary school, IT class, Terminal lessons and Exam mode.
- **Restrictions**:
  - lock the settings and the wallpaper (Plasma kiosk, Xfce kiosk, dconf locks)
  - block USB sticks, software installs and add-ons
  - lock the network settings
  - family web filter (CleanBrowsing Family DNS, SafeSearch)
  - turn off the browser developer tools and the text consoles
  - boot menu password
- **Clean desktop**: the student account can be reset at every start, keeping Documents if you want.
- **Classroom (Veyon 4.11)**: the teacher's computer watches and controls the student computers. It can lock their screens, show the teacher's screen, send messages and turn computers off. It finds the student computers on the network, and works with Veyon Master on Windows too.
- **Its own updates**: the `[lineos-edu]` repository has its own [update page](https://line-incorporated.github.io/lineiso/edu/). Updates re-apply the rules automatically.

| Student | Terminal | Restrictions | Classroom |
|:---:|:---:|:---:|:---:|
| ![Student](docs/screenshots/edu/panel-student.png) | ![Terminal](docs/screenshots/edu/panel-terminal.png) | ![Restrictions](docs/screenshots/edu/panel-restrictions.png) | ![Classroom](docs/screenshots/edu/panel-classroom.png) |

### 🧰 Live USB Rescue Toolkit
The live ISO also works as a rescue disk. It includes **GParted**, **Clonezilla**, **fsarchiver**,
**grsync**, **smartmontools**, **inxi**, **memtest86+** (BIOS and UEFI) and the Arch install
scripts (`arch-chroot`) for repairing an installed system.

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
