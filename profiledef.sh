#!/usr/bin/env bash
# shellcheck disable=SC2034

iso_name="LineOS"
iso_label="LOS_$(date +%Y%m)"
iso_publisher="Line Inc. <https://lineinc.ro>"
iso_application="LineOS Live/Rescue CD"
iso_version="1.0-Cookie"
install_dir="arch"
buildmodes=('iso')
quiet="n"
work_dir="work"
out_dir="out"
bootmodes=('bios.syslinux' 'uefi.systemd-boot')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/gshadow"]="0:0:400"
  ["/root"]="0:0:750"
  ["/root/.automated_script.sh"]="0:0:755"
  ["/etc/sudoers.d"]="0:0:750"
  ["/etc/sudoers.d/g_wheel"]="0:0:440"
  ["/usr/bin/broadcom-wl_detect.sh"]="0:0:755"
  ["/usr/bin/broadcom-wl_enable.sh"]="0:0:755"
  ["/usr/bin/lineos-branding"]="0:0:755"
  ["/usr/bin/lineos-welcome"]="0:0:755"
  ["/usr/bin/lineos-update"]="0:0:755"
  ["/usr/bin/lineos-update-notifier"]="0:0:755"
  ["/usr/bin/lineos-boot-animation"]="0:0:755"
  ["/usr/bin/lineos-terminal"]="0:0:755"
  ["/usr/bin/lineos-desktop-defaults"]="0:0:755"
  ["/usr/lib/lineos/boot-animation-wait"]="0:0:755"
  ["/usr/bin/hide-nvidia"]="0:0:755"
  ["/usr/share/lineos/scripts/"]="0:0:755"

)
