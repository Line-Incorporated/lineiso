#!/usr/bin/env bash

# add date to wallpaper
cp airootfs/root/livewall.png airootfs/root/livewall-original.png

magick airootfs/root/livewall-original.png \
  -density 72 \
  -font "DejaVu-Sans" \
  -pointsize 12 \
  -fill white \
  -gravity NorthEast \
  -annotate +10+10 "$(date '+%Y-%m-%d')" \
  airootfs/root/livewall.png

# Wallpaper for the installed system ships in the repo:
# airootfs/root/lineos-wallpaper.png (all 12 official wallpapers live in
# airootfs/usr/share/lineos/backgrounds/)

# Make sure build scripts are executable
chmod +x "./"{"mkarchiso","run_before_squashfs.sh"}

# Calamares (EndeavourOS fork) is no longer in the EndeavourOS repo: build it
# from pkgbuilds/calamares unless a prebuilt package is already in
# airootfs/root/packages/. run_before_squashfs.sh installs it into the ISO.
# Needs sudo for makepkg -s (installs the build dependencies).
mkdir -p airootfs/root/packages
if [ -z "$(ls airootfs/root/packages/calamares-*.pkg.tar.zst 2>/dev/null)" ]; then
    ( cd pkgbuilds/calamares && makepkg -s -f --noconfirm --needed ) \
        && cp pkgbuilds/calamares/calamares-*.pkg.tar.zst airootfs/root/packages/ \
        || { echo "ERROR: building calamares failed" >&2; exit 1; }
fi

# LineOS packages (same as the [lineos] repository publishes): installed into
# the ISO so that installed systems own these files and get them updated.
LINEOS_PKGVER="$(pkgbuilds/lineos-version)"
export LINEOS_PKGVER
rm -f airootfs/root/packages/lineos-*.pkg.tar.zst
for p in lineos-keyring lineos-branding lineos-crash lineos-account lineos-settings lineos-welcome lineos-setup lineos-edu; do
    ( cd "pkgbuilds/$p" && makepkg -d -f --noconfirm ) \
        && cp "pkgbuilds/$p/$p-$LINEOS_PKGVER-"*.pkg.tar.zst airootfs/root/packages/ \
        || { echo "ERROR: building $p failed" >&2; exit 1; }
done

# Line Browser, the web browser of LineOS (official release from GitHub)
if [ -z "$(ls airootfs/root/packages/linebrowser-*.pkg.tar.zst 2>/dev/null)" ]; then
    ( cd pkgbuilds/linebrowser && makepkg -d -f --noconfirm ) \
        && cp pkgbuilds/linebrowser/linebrowser-*.pkg.tar.zst airootfs/root/packages/ \
        || { echo "ERROR: building linebrowser failed" >&2; exit 1; }
fi

# Veyon (classroom, LineOS Education Edition): not in Arch; built from
# pkgbuilds/veyon unless a prebuilt package is in airootfs/root/packages/.
# On the ISO so that offline installs of the Education Edition have it; the
# installer removes it again for the normal edition.
if [ -z "$(ls airootfs/root/packages/veyon-*.pkg.tar.zst 2>/dev/null)" ]; then
    ( cd pkgbuilds/veyon && makepkg -s -f --noconfirm --needed ) \
        && cp pkgbuilds/veyon/veyon-*.pkg.tar.zst airootfs/root/packages/ \
        || { echo "ERROR: building veyon failed" >&2; exit 1; }
fi

get_pkg() {
    sudo mkdir -p /tmp/pkg-cache \
    && sudo pacman -Syw "$1" --cachedir /tmp/pkg-cache --noconfirm \
    && sudo cp /tmp/pkg-cache/*.pkg.tar.zst airootfs/root/packages/ \
    && sudo chown $USER:$USER "airootfs/root/packages/"*".pkg.tar"*
}

# LineOS ships its own Plasma defaults in airootfs (eos-settings-plasma is no longer used).
# Example: get_pkg "<package>" to preinstall a repo package into the ISO.
# get_pkg "<package>"

# Build liveuser skel
cd "airootfs/root/lineos-skel-liveuser"
makepkg -f
