## Changelog holding milestones and major changes to the code


---
# LineOS 1.0 Full Release "Cookie" (2026) - Line Inc.
* LineOS branding everywhere: os-release (kept by a pacman hook), boot menus, MOTD, issue, lsb-release
* LineOS Plymouth boot animation, fastfetch with the Line Inc. logo
* LineOS Welcome replaces the EndeavourOS welcome app; Calamares rebranded for LineOS
* 12 official LineOS wallpapers, LineOS Plasma look and feel, Start button and login screen branding
* Online installs receive the LineOS branding through Calamares shellprocess steps
* Calamares fix: offline installs no longer abort at "Apply minor fixes" (wallpaper was copied to a missing EndeavourOS folder)
* Calamares fix: the installer starts in English and keeps the language the user picks (no more GeoIP switch to the local language)

## LineOS Setup and the first start (December 2026)
* Boot menu "Install LineOS": the installer opens at once, full screen, with a step timeline
* First start after installing: a full-screen assistant (Wi-Fi, Line account). It opens once and never again; LineOS Welcome stays in the app menu
* Fixed: on fast computers the installed system stayed on the boot logo. The boot animation could wait longer than systemd allows (20 s), so the splash was never closed and the login screen had no graphics card
* "Safe graphics" shows the desktop on BIOS computers too (it stayed on a black screen)
* The live system starts up to 30 seconds faster: library caches are made when the ISO is built
* Installer: every page is light now, the boot loader and user pages too
* Line Account app: sign in, see your devices, ask for support
* Crash screen with LINE-XXXX codes, explained in LINEOS-ERROR-CODES.txt

## Smaller ISO (December 2026)
* Calamares is built as a release build and stripped (the debug build was 144 MiB); its build tools (qt6-tools with clang/llvm, doxygen, pybind11) and qt6-webengine are no longer installed on the ISO and every offline install (~400 MiB)
* Live initramfs without nouveau and its NVIDIA firmware: 106 MiB smaller; NVIDIA PCs load the driver from the live system right after
* Removed from the ISO: linux-headers, noto-fonts-extra, hardinfo2 (with Qt 5 and MariaDB libraries), kwayland-integration, paru (yay stays); CJK text uses WenQuanYi Micro Hei instead of the 190 MiB noto-fonts-cjk. All of them can still be installed with pacman

## LineOS Education Edition (December 2026)
* New installer page "Edition": LineOS or LineOS Education Edition
* Education Edition:
  * an administrator and a student account
  * the LineOS Education Panel
  * terminal control: off, administrator password, allowed commands only, or open
  * banned programs, and administrator commands without a password
  * five templates
  * settings, USB, software and network locks, a family web filter and browser policies
  * text consoles off, a boot menu password, and a student account reset at start
* Veyon 4.11.6 packaged for the classroom (teacher computer watches and controls the student computers); the firewall opens the Veyon ports automatically
* Separate [lineos-edu] repository with its own update page (edu/); updates re-apply the rules

## Update (December 2026)
* Boot animation now plays on installed systems too (graphics driver in the initramfs, quiet boot options); the login screen waits for the LineOS 1.0 intro to finish
* New "Boot Animation" setting (app menu and LineOS Welcome): LineOS 1.0 animation (default) or a simple logo with spinner
* EndeavourOS icons, logos and splash replaced by LineOS artwork (eos-update, Reflector Simple, other eos tools)
* Hanabi wallpaper removed; Global Theme preview shows the LineOS desktop
* 11 LineOS profile pictures in System Settings > Users
* LineOS Welcome opens only at the first login after installing, then no longer autostarts
* Installer: LineOS desktop pictures in the desktop chooser, "default option for LineOS" on the bootloader page, quiet boot options
* 6 new LineOS wallpapers: Dark, Lines, Waves, Grid, Rings and Aurora (green LineOS mark on dark designs, 1920x1080), in System Settings > Wallpaper
* Update notifier: a notification when updates are available (Arch, EndeavourOS, LineOS and AUR), "Update now" runs lineos-update
* Backup signing key in lineos-keyring (kept offline by Line Inc., see KEYS.md): if the main key is ever lost or leaked, updates keep working
* The LineOS packages are rebuilt and test-installed on the current Arch Linux every week, so a change in Arch is caught before it reaches users
* LineOS look on every desktop the installer offers: GNOME, Xfce, Cinnamon, MATE, Budgie, LXQt, LXDE and i3 now start with the LineOS wallpaper, the new LineOS Dark theme (dark, LineOS green), the LineOS icons with the LineOS logo on the start button, and the LineOS login screen; wallpaper pickers list all 18 LineOS wallpapers. Plasma stays the LineOS default with the full LineOS look
* i3: a complete LineOS configuration (LineOS colours, top bar, app launcher, notifications, lock screen)
* LineOS Welcome and the update notifier open the terminal of the desktop in use (lineos-terminal), not only Konsole
* Installer: the EndeavourOS themes are no longer installed with the desktops; LXQt and LXDE get the LineOS login screen

Older entries below are upstream history from EndeavourOS.

# Triton changes - wayland transition (2026)
* exchanging start x (.xinitrc) with .bash_profile to start plasma-wayland session now
* Cleanup and change packages.x86_64
* Cleanup intel legacy support (removal)
* adding keyboardlaout widget using LabelOverFlag to panel on the LiveSession
* adding airootfs/etc/conf.d/spice-vdagentd to enable spice-vdagentd to run using -X options
* fixing theme settings for gtk and iconset
* adding systemd Dynamic Nouveau/Nvidia load resolver used with `nouveau-boot` boot-option to get triggerd

# Titan Nova changes (2026)
* fixing keymapissue in SYSTEMD-LOCALED xkeyboard-config localecfg module (needs to get resolved on calamares properly with Triton release)
* added Nouveau/Nvidia load resolver to fix issues booting on default option with nvidia GPUs

# Titan Neo changes (2026)
* Resolved a problem where eos-settings packages utilising skel were being installed post user creation
* Refining Nvidia ISO boot implementation
* xfce4-datetime-plugin splix packages removed (not in repos anymore)

# Titan changes (2026)
* moving mirrorlist generation from prepare.sh to run_before_squashfs.sh, to not interfere with new mirrolist handling
* removing ucode lines from bootloader, and including with mkinitcpio.
* Rephrasing info and entry names for Boot menu.

# Ganymede Neo Release Fixes (2026)
* changing nvidia.service to reflect upstream changes
* change boot menu entry names to be easier to understand

# Ganymede Release Changes (2025)
* adding nvidia.service and script to install Nvidia Modules packages open or closed source related to Model ranges.
* Broadcom-WL handling is now using a service too, and it will popup request to change driver on the livesession asking user to proceed.
* updating mkarchiso to latest and merging changes to bootloader entry format from upstream.
* changing boot entries to as of no need to blacklist Nvidia (not installed on boot)
* updating preview pictures in liveuser skel settings to show properly on live session.
* changed comments in run_before_squashfs to echo lines to show in logs

# Mercury Release + Neo (2025)
* removing xwaylandvideobridge (package)
* fix to rank Arch mirrors
* adding Memtest for EFI (systemd-boot)
* kpmcore not downgraded anymore
* Move fstab after lukskeyfile job so crypttab is correct
* remove xsane (package)
* fixing non working copy paste for vmware installs
* exchange mlocate with plocate (change on repo)
* adding changes to pacman.conf for pacman 7 update
* adding changes to makepkg.conf and makepkg.conf.d/
* reiserfsprogs removed (package)

# Endeavour Release + Neo (2024)
* Basically a rebuild
* kpmcore is downgraded on neo release as of latest causes issues with automatic partition options.

# Gemini initial Release (2024)
* removal of ARM install traces from the ISO
* switching livesession to fit for plasma 6 update

# Galileo Neo (2024)
* fixing issue with changed license package (path changes) in mkarchiso
* adding legacy intel fix to disable compositor on LiveSession if legacy intel with xf86-video-intel ist in use to reduce graphical issues.

# Development start for Galileo Release (2023)
* replacing xfce4 Live Session with KDE

# Development starts for Cassini Release (September 2022)
* changing format in modules to work with calamares 3.3 changes.
* main branch is now the development branch it will include latest test and changes and is not for production. Use branch for the last release instead to reproduce current stable ISO.
* adding systemd service to detect intel legacy GPUs and install xf86-video-intel in case for them.

# For Artemis NOVA (September 2022)
* using latest stabel 3.2 calamares version again 3.2.61 (locales are fixed)
* implementing pacman.conf with endeavouros-repo on top
* setting grub almoszt vanilla
* changing Community Editions package to fit name change (ttf-nerd-fonts-symbols-2048-em)

# for Artemis neo (August 2022) 
* we use calamares 3.2.59 version because of: https://github.com/calamares/calamares/issues/2008
* packages injection install needs downgraded xkeyboard-config (to show letters on example keyboards inside calamares) 
 and the eos-theming-package (10.0-1) to hold theming for neo.
* https://archive.archlinux.org/packages/x/xkeyboard-config/xkeyboard-config-2.35.1-1-any.pkg.tar.zst
* https://github.com/endeavouros-team/endeavouros-theming/tree/artemis_neo


# April, May 2022 // @keybreak and @killajoe ISO process cleanup for package handling and LiveSession creation:

* [packages.x86_64](https://github.com/endeavouros-team/EndeavourOS-ISO/blob/main/packages.x86_64)
and:
* [chrooted_cleaner_script.sh#L181](https://github.com/endeavouros-team/EndeavourOS-calamares/blob/13511822baa4cb9414d837b9b2ccb258335010aa/calamares/scripts/chrooted_cleaner_script.sh#L181)

are in sync now :clap: :partying_face:

And will be easy to maintain in the future also if we go to split `chrooted_cleaner_script.sh` in to more logical pices, where the `clean_offline_packages` could be one module. 

[run_before_squashfs.sh](https://github.com/endeavouros-team/EndeavourOS-ISO/blob/main/run_before_squashfs.sh)

look at it its clean and really slick now! The way it creates and handles liveuser session clean and easy to handle now without the hustle to fight with permissions and copy single config by config all over the place. 

instead it creates a package with all the settings you can find in one folder using skel method and cleanly removes that after user creation. 

All over file permissions are now handled centralized in the way archiso gives:
[profiledef.sh](https://github.com/endeavouros-team/EndeavourOS-ISO/blob/main/profiledef.sh)
`fixpermissions.sh` is gone and no need to fix permissions in a third place on livesession setup anymore.

[prepare.sh](https://github.com/endeavouros-team/EndeavourOS-ISO/blob/main/prepare.sh)
handles file downloads and liveuser-skel-package needed for the buildprocess in one place outside `run_before_squashfs.sh` easy to use for future changes and needs.

Remove legacy code from `run_before_squashfs.sh`
- https://github.com/endeavouros-team/EndeavourOS-ISO/commit/c8603d5cb5805da0e68c52fbea054f4ccab0064a
- https://github.com/endeavouros-team/EndeavourOS-ISO/commit/c484f3895770870013d33ac5483e15abb13f6b37


# October 2021

New merged repository structure (october 2021) by joekamprad. 
Now live-user-desktop-settings are included under /airootfs/root/liveuser-desktop-settings
First step on clean up the naturally grown ISO structure..

Adding [mkarchiso-changes.md](https://github.com/endeavouros-team/EndeavourOS-ISO/blob/main/mkarchiso-changes.md) to keep track of changes on the mkarchiso script for updating it to the latest version from time to time.
