#
# ~/.bash_profile
#

# Source bashrc if it exists
[[ -f ~/.bashrc ]] && . ~/.bashrc

# Live session on tty1: keep the screen black (no text, no cursor) until Plasma shows
if [[ "$(tty)" == "/dev/tty1" ]]; then
    setterm --cursor off --clear all > /dev/tty1 2>/dev/null
fi

# Redirect all output and errors to log
exec >> /tmp/live-session.log 2>&1

echo "==== Starting Plasma Live Session on LineOS $(date) ===="

# Automatically start Plasma Wayland only on TTY1
if [[ -z "$WAYLAND_DISPLAY" ]] && [[ "$(tty)" == "/dev/tty1" ]]; then
    # Define session types and desktop environment targets
    export XDG_SESSION_TYPE=wayland
    export XDG_SESSION_DESKTOP=KDE
    export DESKTOP_SESSION=plasma
    export XDG_CURRENT_DESKTOP=KDE

    # Ensure XWayland compatibility flags are set
    export GDK_BACKEND="wayland,x11"

    # Boot menu entry "Install LineOS" (lineos_setup=1): first the full-screen
    # LineOS Setup screen; "Try LineOS" there continues to the desktop below
    if grep -qw "lineos_setup=1" /proc/cmdline && [[ -x /usr/lib/lineos-setup/session-wayland ]] \
        && [[ ! -e "$XDG_RUNTIME_DIR/lineos-setup.done" ]]; then
        touch "$XDG_RUNTIME_DIR/lineos-setup.done"
        echo "==== LineOS Setup screen $(date) ===="
        /usr/lib/lineos-setup/session-wayland
    fi

  # Execute the Plasma session manager directly within the PAM/systemd session context
    exec startplasma-wayland > /dev/null 2>&1
fi
