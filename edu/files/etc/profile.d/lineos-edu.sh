# LineOS Education Edition: students get the locked desktop settings
# (KDE kiosk files and dconf locks made by the Education Panel).
if [ -e /etc/lineos-edu/lock-settings ] && id -Gn 2>/dev/null | tr ' ' '\n' | grep -qx lineos-student; then
    export XDG_CONFIG_DIRS="/etc/lineos-edu/xdg:${XDG_CONFIG_DIRS:-/etc/xdg}"
    export DCONF_PROFILE=lineos-student
fi
