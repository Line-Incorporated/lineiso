#!/usr/bin/env bash

# Made by Fernando "maroto"
# Run anything in the filesystem right before being "mksquashed"
# ISO-NEXT specific cleanup removals and additions (08-2021 + 10-2021) @killajoe and @manuel
# refining and changes november 2021 @killajoe and @manuel
# adding echo for the logs @killajoe 2026

script_path=$(readlink -f "${0%/*}")
work_dir="work"

# needed for ranking mirrors inside the chroot start
get_country() {
  for url in \
    "https://ipapi.co/country_code" \
    "https://ifconfig.co/country-iso" \
    "https://ipinfo.io/country"; do

    code="$(curl -fs "$url" 2>/dev/null | grep -oE '^[A-Z]{2}$')"
    [[ -n "$code" ]] && echo "$code" && return
  done
}

COUNTRY="$(get_country)"
# needed for ranking mirrors inside the chroot end

# Adapted from AIS. An excellent bit of code!
# all path must be in quotation marks "path/to/file/or/folder" for now.

arch_chroot() {
    arch-chroot "${script_path}/${work_dir}/x86_64/airootfs" /bin/bash -c "${1}"
}

do_merge() {

arch_chroot "$(cat << EOF

echo "##############################"
echo "# start chrooted commandlist #"
echo "##############################"

cd "/root"

echo "---> Init & Populate keys --->"
pacman-key --init
pacman-key --populate archlinux endeavouros
echo "---> LineOS package signing key (lineos-keyring) --->"
pacman -U --noconfirm --needed -- /root/packages/lineos-keyring-*.pkg.tar.zst
pacman-key --populate lineos
pacman-key --list-keys 6512D4EDF4720AE7D26B0BD8F4E7BD868B40FF28
echo "---> generating actual ranked mirrorlist to fetch packages for offline install---> "
cp -a "/etc/pacman.d/mirrorlist" "/etc/pacman.d/mirrorlist-from-package"
mkdir -p "/etc/pacman.d/"

echo "---> generate mirrorlist safely ---> "

if [[ -n "$COUNTRY" ]]; then
  reflector \
    --country "$COUNTRY" \
    --protocol "https" \
    --sort "rate" \
    --latest "10" \
    --save "/etc/pacman.d/mirrorlist"
else
  reflector \
    --protocol "https" \
    --sort "rate" \
    --latest "20" \
    --save "/etc/pacman.d/mirrorlist"
fi

echo "---> generate mirrorlist done ---> "

echo "---> LineOS [lineos] repository reachable? --->"
if curl -fsS --max-time 30 -o /dev/null "https://line-incorporated.github.io/lineiso/x86_64/lineos.db" \
   && curl -fsS --max-time 30 -o /dev/null "https://line-incorporated.github.io/lineiso/x86_64/lineos.db.sig"; then
    echo "[lineos] repository is online and signed"
else
    echo "WARNING: [lineos] repository not reachable or not signed yet, disabled for the rest of the build (kept in the ISO)"
    sed -i '/^\[lineos\]\$/,/^Server = /s/^/#LINEOS-BUILD-OFF /' "/etc/pacman.conf"
fi
pacman -Syy
echo "---> updating package db done ---> "

echo "---> backup bash configs from skel to replace after liveuser creation --->"
mkdir -p "/root/filebackups/"
cp -af "/etc/skel/"{".bashrc",".bash_profile"} "/root/filebackups/"

echo "---> Install liveuser skel (in case of conflicts use overwrite) --->"
pacman -U --noconfirm --overwrite "/etc/skel/.bash_profile","/etc/skel/.bashrc" -- "/root/lineos-skel-liveuser/"*".pkg.tar.zst"
echo "---> start validate skel files --->"
ls /etc/skel/.*
ls /etc/skel/
echo "---> end validate skel files --->"

echo "---> Prepare livesession settings and user --->"
sed -i 's/#\(en_US\.UTF-8\)/\1/' "/etc/locale.gen"
locale-gen
ln -sf "/usr/share/zoneinfo/UTC" "/etc/localtime"

echo "---> Set root permission and shell --->"
usermod -s /usr/bin/bash root

echo "---> Create liveuser --->"
# only use groups that exist (a missing group would make useradd fail completely)
live_groups=""
for grp in sys rfkill wheel uucp nopasswdlogin adm tty video audio storage; do
    getent group "\$grp" >/dev/null && live_groups="\${live_groups:+\$live_groups,}\$grp"
done
echo "liveuser groups: \$live_groups"
useradd -m -p "" -g 'liveuser' -G "\$live_groups" -s /bin/bash liveuser
cp "/root/liveuser.png" "/var/lib/AccountsService/icons/liveuser"
rm "/root/liveuser.png"

echo "---> Remove liveuser skel to clean for target skel --"
pacman -Sy
pacman -Rns --noconfirm -- "lineos-skel-liveuser"
rm -rf "/root/lineos-skel-liveuser"

echo "---> setup theming for root user --->"
cp -a "/root/root-theme" "/root/.config"
rm -R "/root/root-theme"

echo "---> ensure LineOS release info exists --->"
mkdir -p "/usr/lib"
cat > "/usr/lib/lineos-release" << RELEASE
NAME="LineOS"
PRETTY_NAME="LineOS 1.0 Full Release (Cookie)"
VERSION=1.0
VERSION_CODENAME=cookie
BUILD_ID=1.0-Cookie
BUILD_DATE=$(date +%Y.%m.%d)
PUBLISHER="Line Inc."
HOME_URL="https://lineinc.ro"
SUPPORT_URL="https://lineinc.ro"
COPYRIGHT="Copyright (c) Line Inc. All rights reserved."
RELEASE
chmod 644 "/usr/lib/lineos-release"

echo "---> Add builddate to motd --->"
cat "/usr/lib/lineos-release" >> "/etc/motd"
echo "------------------" >> "/etc/motd"

echo "---> Install locally built packages on ISO (place packages under airootfs/root/packages) --->"
echo "--> content of /root/packages:"
ls "/root/packages/"
echo "end of content of /root/packages. <---"

if compgen -G "/root/packages/*.pkg.tar.zst" >/dev/null; then
    pacman -Sy
    # --overwrite: the lineos-* packages take ownership of their files, which
    # mkarchiso already copied from airootfs/ (identical content)
    pacman -U --noconfirm --needed --overwrite '*' -- "/root/packages/"*".pkg.tar.zst"
    pacman -Q linebrowser lineos-branding lineos-crash lineos-account lineos-settings lineos-welcome lineos-setup lineos-edu veyon
else
    echo "--> no local packages to install"
fi
rm -rf "/root/packages/"

echo "---> apply LineOS os-release / lsb-release / issue (after all package installs) --->"
/usr/bin/lineos-branding
echo "---> Line names and icons of the LineOS apps --->"
/usr/bin/lineos-app-names
cat "/etc/os-release"

echo "---> Enable systemd services in case needed --->"
echo " --> per default now in airootfs/etc/systemd/system/multi-user.target.wants"
#systemctl enable NetworkManager.service systemd-timesyncd.service bluetooth.service firewalld.service
#systemctl enable vboxservice.service vmtoolsd.service vmware-vmblock-fuse.service
#systemctl enable intel.service
systemctl set-default multi-user.target

echo "---> Set wallpaper for live-session and original for installed system --->"
mkdir -p "/usr/share/lineos/backgrounds" "/etc/calamares/files"
mv "/root/lineos-wallpaper.png" "/etc/calamares/files/lineos-wallpaper.png"
# compatibility: the upstream Calamares scripts still look for this name
cp -a "/etc/calamares/files/lineos-wallpaper.png" "/etc/calamares/files/endeavouros-wallpaper.png"
mv "/root/livewall.png" "/usr/share/lineos/backgrounds/lineos-wallpaper.png"
chmod 644 "/usr/share/lineos/backgrounds/"*.{png,jpg} "/usr/share/lineos/lineos-icon.png" "/etc/calamares/files/"*"-wallpaper.png"

echo "---> KDE wallpaper packages LineOS-01..12 (airootfs/usr/share/wallpapers) --->"
ls -l "/usr/share/wallpapers/"LineOS-*/contents/images/

echo "---> icon cache for the LineOS logo icons (Start button, distributor-logo) --->"
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q -t -f "/usr/share/icons/hicolor"

echo "---> fastfetch: LineOS config for new users of the installed system --->"
install -Dm644 "/etc/xdg/fastfetch/config.jsonc" "/etc/skel/.config/fastfetch/config.jsonc"

echo "---> Calamares: LineOS installer branding --->"
/usr/share/lineos/scripts/lineos-calamares-branding
rm -rf "/usr/share/lineos/calamares-branding" "/usr/share/lineos/calamares-modules" "/usr/share/lineos/calamares-de-images" "/usr/share/lineos/scripts/lineos-calamares-branding"

echo "---> Plymouth: verify LineOS boot animation is the default theme --->"
plymouth-set-default-theme || true
# the package's install script wrote the build machine's graphics drivers here;
# the installer writes the real computer's drivers (shellprocess@lineos_bootanim)
rm -f "/etc/dracut.conf.d/lineos-boot-animation.conf"

echo "---> install bash configs back into /etc/skel for offline install target --->"
cp -af "/root/filebackups/"{".bashrc",".bash_profile"} "/etc/skel/"

#echo "---> remove blacklisting nouveau out of ISO (nvidia-utils blacklist configs) --->"
#rm "/usr/lib/modprobe.d/nvidia-utils.conf"
#rm "/usr/lib/modules-load.d/nvidia-utils.conf"

echo "---> get needed packages for offline installs --->"
mkdir -p "/usr/share/packages"
pacman -Syy
pacman -Sw --noconfirm --cachedir "/usr/share/packages" grub eos-dracut kernel-install-for-dracut os-prober nvidia-open nvidia-hook nvidia-utils nvidia-inst broadcom-wl-dkms

echo "---> create package versions file --->"
pacman -Qs | grep "/calamares " | cut -c7- > iso_package_versions
pacman -Qs | grep "/linebrowser " | cut -c7- >> iso_package_versions
pacman -Qs | grep "/linux " | cut -c7- >> iso_package_versions
pacman -Qs | grep "/mesa " | cut -c7- >> iso_package_versions
pacman -Qs | grep "/xorg-server " | cut -c7- >> iso_package_versions
pacman -Qs | grep "/nvidia-utils " | cut -c7- >> iso_package_versions
mv "iso_package_versions" "/home/liveuser/"

echo "---> Clean pacman log and package cache --->"
rm "/var/log/pacman.log"
# pacman -Scc seem to fail so:
rm -rf "/var/cache/pacman/pkg/"
echo "---> re-enable [lineos] in pacman.conf if it was disabled for the build --->"
sed -i 's/^#LINEOS-BUILD-OFF //' "/etc/pacman.conf"
echo "---> remove ranked mirrorlist, used for fetching offline packages replacing it with original from package --->"
mv "/etc/pacman.d/mirrorlist-from-package" "/etc/pacman.d/mirrorlist"

echo "---> caches are fresh: no ldconfig (30 s from a slow USB stick) at every live start --->"
ldconfig
touch "/etc/.updated" "/var/.updated"

echo "############################"
echo "# end chrooted commandlist #"
echo "############################"

EOF
)"
}

#################################
########## STARTS HERE ##########
#################################

do_merge
