# LineOS - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro
#
# Line account on LineOS and LineOS Lite: talks to https://lineinc.ro/api and keeps
# this user's device token in ~/.config/line-account/account.json (only the user
# can read it). The password is sent once, over HTTPS, when signing in; it is
# never stored. Used by the "Line Account" window and the crash screen.

import json
import os
import platform
import socket
import urllib.error
import urllib.request

DEFAULT_SERVER = "https://lineinc.ro"
CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "line-account")
ACCOUNT_FILE = os.path.join(CONFIG_DIR, "account.json")
TIMEOUT = 15


class ApiError(Exception):
    """code: the server's error code ('wrong_login', ...) or 'offline'."""

    def __init__(self, code, status=0):
        super().__init__(code)
        self.code = code
        self.status = status


def server():
    url = os.environ.get("LINE_ACCOUNT_SERVER")
    if not url:
        try:
            with open("/etc/line-account.conf") as f:
                for line in f:
                    if line.startswith("server="):
                        url = line.split("=", 1)[1].strip()
        except OSError:
            pass
    return (url or DEFAULT_SERVER).rstrip("/")


def os_release():
    info = {}
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if "=" in line:
                    k, v = line.rstrip("\n").split("=", 1)
                    info[k] = v.strip('"')
    except OSError:
        pass
    return info


def device_kind():
    r = os_release()
    return "lineos-lite" if "lite" in (r.get("ID", "") + r.get("NAME", "")).lower() else "lineos"


def device_label():
    r = os_release()
    name = r.get("NAME") or "LineOS"
    host = socket.gethostname() or platform.node()
    return f"{name} · {host}"[:80]


def request(method, path, data=None, token=None, raw=None, ctype=None):
    headers = {"Accept": "application/json", "User-Agent": "LineOS-LineAccount/1.1"}
    body = None
    if raw is not None:
        body = raw
        headers["Content-Type"] = ctype or "application/octet-stream"
    elif data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(server() + "/api/" + path, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            text = res.read().decode() or "{}"
            return json.loads(text)
    except urllib.error.HTTPError as e:
        try:
            code = json.loads(e.read().decode()).get("error") or "server_error"
        except Exception:
            code = "server_error"
        raise ApiError(code, e.code) from None
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError):
        raise ApiError("offline") from None


# ------------------------------------------------------------------ saved account

def load():
    try:
        with open(ACCOUNT_FILE) as f:
            a = json.load(f)
        return a if a.get("token") else None
    except (OSError, ValueError):
        return None


def save(account):
    os.makedirs(CONFIG_DIR, mode=0o700, exist_ok=True)
    tmp = ACCOUNT_FILE + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(account, f)
    os.replace(tmp, ACCOUNT_FILE)


def forget():
    try:
        os.remove(ACCOUNT_FILE)
    except FileNotFoundError:
        pass


# ------------------------------------------------------------------ actions

def _signed_in(result):
    account = {"token": result["token"], "server": server(), "label": device_label(), **result["user"]}
    save(account)
    return account


def sign_in(email, password):
    """Signed in, or {"twofa": True, "ticket": ...} when the account has
    2-step verification: then sign_in_code() with the 6-digit code."""
    result = request("POST", "device/login", {
        "email": email, "password": password, "label": device_label(), "kind": device_kind(),
    })
    if result.get("twofa"):
        return {"twofa": True, "ticket": result.get("ticket", "")}
    return _signed_in(result)


def sign_in_code(ticket, code):
    """Second step: the code from the authenticator app, or a backup code."""
    return _signed_in(request("POST", "device/login/2fa", {
        "ticket": ticket, "code": code.strip(), "label": device_label(), "kind": device_kind(),
    }))


def create_account(name, email, password, lang="en"):
    """Signed in at once, or (when lineinc.ro sends emails) {"verify": True,
    "email": ...}: the account works after the link in the email is opened."""
    result = request("POST", "device/register", {
        "name": name, "email": email, "password": password, "lang": lang,
        "label": device_label(), "kind": device_kind(),
    })
    if result.get("verify") or not result.get("token"):
        return {"verify": True, "email": result.get("user", {}).get("email", email)}
    return _signed_in(result)


def sign_out():
    account = load()
    forget()
    if account:
        try:
            request("POST", "logout", {}, account["token"])
        except ApiError:
            pass  # offline: the device stays listed on lineinc.ro until it is signed out there


def call(method, path, data=None, raw=None, ctype=None):
    """An API call as the signed-in user. A 401 means this computer was signed
    out on lineinc.ro (or the password changed): the saved account is removed."""
    account = load()
    if not account:
        raise ApiError("signed_out", 401)
    try:
        return request(method, path, data, account["token"], raw, ctype)
    except ApiError as e:
        if e.status == 401:
            forget()
        raise


def refresh():
    """Fresh name/email from the server, saved for offline use."""
    me = call("GET", "me")["user"]
    account = load() or {}
    account.update(me)
    save(account)
    fix_label()
    return load() or account


def fix_label():
    """Signed in during LineOS Setup, the token carries the name of the live
    system ("LineOS · lineos"): once installed, show this computer's own name
    in the devices list. Quietly does nothing when offline."""
    account = load()
    label = device_label()
    if not account or account.get("label") == label:
        return False
    try:
        call("PATCH", "sessions/current", {"label": label})
    except ApiError:
        return False
    account["label"] = label
    save(account)
    return True


def recent_crash_reports(limit=10):
    """LINE-XXXX reports from the crash screen (lineos-crash), newest first."""
    folder = "/var/lib/line-crash/reports"
    out = []
    try:
        names = sorted((n for n in os.listdir(folder) if n.endswith(".json")), reverse=True)
    except OSError:
        return out
    for n in names[:limit]:
        try:
            with open(os.path.join(folder, n)) as f:
                r = json.load(f)
            out.append({"code": r.get("code", ""), "title": r.get("title", ""), "time": r.get("time", ""),
                        "txt": os.path.join(folder, n[:-5] + ".txt")})
        except (OSError, ValueError):
            continue
    return out


# ------------------------------------------------------------------ profile picture
# The same picture shows on lineinc.ro, Line Community, the staff portal,
# LineBrowser and here. The LineOS pictures are on this computer already.

PRESETS = ["green", "dark", "light", "fog", "clouds", "hills", "field", "maria", "mihai", "ionel", "cristi"]
AVATAR_DIRS = ["/usr/share/plasma/avatars", "/usr/share/lineos-lite/avatars"]
CACHE_DIR = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "line-account")


def preset_file(name):
    """The local file of a LineOS picture ("fog" -> .../LineOS Fog.png)."""
    for d in AVATAR_DIRS:
        f = os.path.join(d, "LineOS " + name.capitalize() + ".png")
        if os.path.isfile(f):
            return f
    return None


def set_avatar_preset(name):
    r = call("PUT", "me/avatar", {"preset": name})
    _remember_avatar(r.get("avatar", ""))
    return r


def set_avatar_file(path):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) > 8 * 1024 * 1024:
        raise ApiError("too_large", 413)
    ext = os.path.splitext(path)[1].lower()
    ctype = {".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".avif": "image/avif"}.get(ext, "image/jpeg")
    r = call("PUT", "me/avatar", raw=data, ctype=ctype)
    _remember_avatar(r.get("avatar", ""))
    return r


def remove_avatar():
    r = call("PUT", "me/avatar", {"remove": True})
    _remember_avatar("")
    return r


def _remember_avatar(url):
    account = load()
    if account is not None:
        account["avatar"] = url
        save(account)


def avatar_file(account=None):
    """A local file with the account picture (LineOS picture or a cached
    download), or None. Downloads at most once per picture."""
    account = account or load() or {}
    url = account.get("avatar") or ""
    if not url:
        return None
    base = url.rsplit("/", 1)[-1]
    if "/avatars/presets/" in url:
        f = preset_file(base.rsplit(".", 1)[0])
        if f:
            return f
    os.makedirs(CACHE_DIR, mode=0o700, exist_ok=True)
    local = os.path.join(CACHE_DIR, "avatar-" + "".join(c for c in base if c.isalnum() or c in "-_."))
    if not os.path.isfile(local):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LineOS-LineAccount/1.1"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
                data = res.read(8 * 1024 * 1024)
            with open(local + ".tmp", "wb") as f:
                f.write(data)
            os.replace(local + ".tmp", local)
        except (urllib.error.URLError, socket.timeout, OSError):
            return None
    return local
