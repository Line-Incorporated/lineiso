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
| Welcome / installer launcher | `airootfs/usr/bin/lineos-welcome` |
| Calamares installer | `airootfs/usr/share/lineos/calamares-branding/`, `airootfs/usr/share/lineos/scripts/` |

## Updates for installed LineOS systems

LineOS has its own pacman repository, `[lineos]`, published on GitHub Pages:
`https://line-incorporated.github.io/lineiso/x86_64`. It holds two packages built from
`airootfs/`:

* `lineos-branding` - os-release, wallpapers, icons, Plasma look and feel, login screen, boot animation
* `lineos-welcome` - LineOS Welcome and the `lineos-update` command
* `lineos-keyring` - the public key that signs the LineOS packages

How an update reaches users:

1. Change files under `airootfs/` (or `pkgbuilds/lineos-*`), commit and push to `main`.
2. GitHub Actions (`.github/workflows/lineos-repo.yml`) builds the packages with a
   higher version (`pkgbuilds/lineos-version`) and publishes the repository.
3. Users run `lineos-update` (or `sudo pacman -Syu`, or the "Update LineOS" button in
   LineOS Welcome) and get the LineOS update together with Arch and EndeavourOS updates.

### Package signing

Every package and the repository database are signed with the LineOS key
`6512 D4ED F472 0AE7 D26B  0BD8 F4E7 BD86 8B40 FF28`
(LineOS Package Signing, packages@lineinc.ro); pacman requires the signatures
(`SigLevel = Required`). The public key ships in `lineos-keyring`
(`pkgbuilds/lineos-keyring/`) and on the repository website (`lineos.asc`).

The private key is a GitHub Actions secret (`LINEOS_SIGNING_KEY`) and must
never be committed. Keep the offline backup (private key + revocation
certificate) somewhere safe; if the key is ever leaked, publish the revocation
certificate and ship a new key in `lineos-keyring`.

New files that installed systems should receive must also be listed in the
PKGBUILD's `_files` (lineos-branding) or `package()` (lineos-welcome).

One-time setup: GitHub, `Line-Incorporated/lineiso`, Settings, Pages, Source: "GitHub Actions".

## License

Copyright (c) Line Inc. All rights reserved.

LineISO is based on archiso and the EndeavourOS ISO tooling; the build scripts
remain licensed under the GNU General Public License v3 (see `LICENSE`).
Third-party packages included in the ISO keep their own licenses.
