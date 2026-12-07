# LineISO

Repository for the LineOS installer ISO, and also naturally, LineOS itself.

LineOS is developed by **Line Inc.**

- Website, support and documentation: https://lineinc.ro
- Source: https://github.com/line-inc/lineiso

## LineOS 1.0 Full Release (Cookie)

The build produces `out/LineOS-1.0-Cookie.iso`.

## Branding

| What | Where |
| --- | --- |
| 12 official wallpapers | `airootfs/usr/share/lineos/backgrounds/`, as KDE wallpaper packages *LineOS 01..12* in `airootfs/usr/share/wallpapers/` |
| Live session wallpaper | `airootfs/root/livewall.png` (build date is added by `prepare.sh`) |
| Installed system wallpaper | `airootfs/root/lineos-wallpaper.png`, `lineos-wallpaper-01.jpg` |
| Logo / Start button icon | `airootfs/usr/share/icons/hicolor/*/apps/lineos.png` (+ `start-here-kde`, `distributor-logo`), `airootfs/usr/share/pixmaps/` |
| Plasma look and feel | `airootfs/usr/share/plasma/look-and-feel/com.lineos.breezedark.desktop` |
| Login screen | `airootfs/etc/plasmalogin.conf.d/10-lineos.conf` |
| Boot splash (BIOS) | `syslinux/splash.png` |
| Boot animation | `airootfs/usr/share/plymouth/themes/lineos/` |
| os-release, lsb-release, issue | `airootfs/usr/bin/lineos-branding` + pacman hook `zz-lineos-branding.hook` |
| fastfetch | `airootfs/etc/xdg/fastfetch/config.jsonc` |
| Welcome / installer launcher | `airootfs/usr/local/bin/lineos-welcome` |
| Calamares installer | `airootfs/usr/share/lineos/calamares-branding/`, `airootfs/usr/share/lineos/scripts/` |

## License

Copyright (c) Line Inc. All rights reserved.

LineISO is based on archiso and the EndeavourOS ISO tooling; the build scripts
remain licensed under the GNU General Public License v3 (see `LICENSE`).
Third-party packages included in the ISO keep their own licenses.
