# LineOS Education Edition - shared code
# Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro
#
# One code base for LineOS (Arch Linux, systemd, sudo, pacman) and
# LineOS Lite (Alpine Linux, OpenRC, doas, apk).

import json
import os
import pwd
import grp
import shutil
import subprocess

ETC = "/etc/lineos-edu"
POLICY = ETC + "/policy.json"
ENABLED = ETC + "/enabled"
SHARE = "/usr/share/lineos-edu"
TEMPLATES = SHARE + "/templates"
STATE = "/var/lib/lineos-edu"
STUDENT_GROUP = "lineos-student"
SHELL = "/usr/bin/lineos-edu-shell"

# commands a student can never be banned from (the system needs them)
PROTECTED = {"sh", "bash", "ash", "dash", "busybox", "python3", "python", "env", "su",
             "login", "dbus-daemon", "dbus-launch", "dbus-run-session", "startplasma-wayland",
             "startplasma-x11", "startxfce4", "xfce4-session", "lineos-edu-shell", "true", "false"}


def is_lite():
    return os.path.exists("/etc/alpine-release")


def product():
    return "LineOS Lite Education Edition" if is_lite() else "LineOS Education Edition"


def has_systemd():
    return os.path.isdir("/run/systemd/system") or (os.path.exists("/usr/lib/systemd/systemd") and not is_lite())


def elevate_tool():
    """'doas' on LineOS Lite, 'sudo' on LineOS."""
    return "doas" if is_lite() else "sudo"


def update_command():
    return ["apk", "update"] if is_lite() else ["pacman", "-Sy"]


DEFAULT_POLICY = {
    "version": 1,
    "template": "20-secondary",
    "student": {"user": "student", "full_name": "Student",
                "reset_at_start": False, "keep_documents": True},
    "terminal": {
        # off: no terminal; ask: the administrator's password opens it;
        # allowlist: only the allowed commands; open: normal terminal
        "mode": "ask",
        "allowed": ["ls", "cd", "pwd", "cat", "less", "echo", "clear", "date", "cal",
                    "mkdir", "cp", "mv", "nano", "python3", "fastfetch"],
        # run as administrator without a password (exact command lines)
        "admin_commands": [],
        "banned": ["su", "pkexec", "ssh", "nc", "nmap"],
    },
    "apps": {"blocked": []},
    "restrict": {
        "lock_settings": True,
        "lock_wallpaper": False,
        "block_usb_storage": False,
        "block_software": True,
        "block_network_settings": True,
        "disable_consoles": False,
        "web_filter": False,
        "browser_devtools_off": False,
        "boot_password": False,
    },
    "classroom": {"role": "student", "teacher_key_imported": False, "computers": []},
}


def merge(base, extra):
    out = dict(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out


def load_policy():
    try:
        with open(POLICY) as f:
            return merge(DEFAULT_POLICY, json.load(f))
    except (OSError, ValueError):
        return json.loads(json.dumps(DEFAULT_POLICY))


def save_policy(policy):
    os.makedirs(ETC, exist_ok=True)
    tmp = POLICY + ".new"
    with open(tmp, "w") as f:
        json.dump(policy, f, indent=2, sort_keys=True)
        f.write("\n")
    os.chmod(tmp, 0o644)        # the student's terminal reads it: no secrets in here
    os.replace(tmp, POLICY)


def templates():
    """[(id, name, description, policy fragment)] from /usr/share/lineos-edu/templates."""
    out = []
    try:
        names = sorted(os.listdir(TEMPLATES))
    except OSError:
        names = []
    for n in names:
        if not n.endswith(".json"):
            continue
        try:
            with open(os.path.join(TEMPLATES, n)) as f:
                t = json.load(f)
        except (OSError, ValueError):
            continue
        out.append((n[:-5], t.get("name", n[:-5]), t.get("description", ""), t.get("policy", {})))
    return out


def apply_template(policy, template_id):
    for tid, _name, _desc, frag in templates():
        if tid == template_id:
            new = merge(policy, frag)
            new["template"] = tid
            return new
    return policy


def students():
    try:
        return list(grp.getgrnam(STUDENT_GROUP).gr_mem)
    except KeyError:
        return []


ADMIN_GROUP = "wheel"   # the administrators, on LineOS and LineOS Lite


def admins():
    """Users that may administer this computer (wheel group)."""
    try:
        members = [u for u in grp.getgrnam(ADMIN_GROUP).gr_mem if u not in students()]
    except KeyError:
        return []
    # real administrator accounts first (Alpine also lists root in wheel)
    return [u for u in members if u != "root"] + [u for u in members if u == "root"]


def user_exists(name):
    try:
        pwd.getpwnam(name)
        return True
    except KeyError:
        return False


def run(cmd, **kw):
    kw.setdefault("stdout", subprocess.DEVNULL)
    kw.setdefault("stderr", subprocess.DEVNULL)
    kw.setdefault("timeout", 120)
    try:
        return subprocess.run(cmd, **kw).returncode
    except subprocess.TimeoutExpired:
        return 124
    except OSError:
        return 127


def which(cmd):
    return shutil.which(cmd, path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin")


def desktop_apps():
    """{desktop id: (name, exec binary)} of the installed apps."""
    apps = {}
    for d in ("/usr/share/applications", "/usr/local/share/applications"):
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.endswith(".desktop"):
                continue
            name = exe = None
            nodisplay = False
            try:
                with open(os.path.join(d, n), errors="replace") as f:
                    section = None
                    for line in f:
                        line = line.strip()
                        if line.startswith("["):
                            section = line
                            continue
                        if section != "[Desktop Entry]":
                            continue
                        if line.startswith("Name=") and name is None:
                            name = line[5:]
                        elif line.startswith("Exec=") and exe is None:
                            parts = line[5:].split()
                            while parts and (parts[0] == "env" or "=" in parts[0]):
                                parts.pop(0)
                            exe = parts[0] if parts else None
                        elif line == "NoDisplay=true":
                            nodisplay = True
            except OSError:
                continue
            if name and exe and not nodisplay:
                apps[n] = (name, exe)
    return apps
