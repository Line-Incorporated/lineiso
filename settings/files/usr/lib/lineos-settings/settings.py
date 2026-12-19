# LineOS - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro
#
# Settings: one window for everything, like on a Mac. The Line account is the
# first thing in the sidebar; under it Wi-Fi, Bluetooth, appearance, sound and
# the rest. The common settings are right here; "More Settings…" opens the full
# page of the desktop (Plasma on LineOS, XFCE on LineOS Lite).
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import webbrowser

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

sys.path.insert(0, "/usr/lib/line-account")
try:
    import accountui  # noqa: E402
    import lineaccount as la  # noqa: E402
except ImportError:  # Line Account not installed: the rest still works
    accountui = la = None

RO = (os.environ.get("LANGUAGE") or os.environ.get("LANG") or "").startswith("ro")
PLASMA = "KDE" in (os.environ.get("XDG_CURRENT_DESKTOP") or "").upper() or bool(shutil.which("plasmashell"))
LITE = os.path.isfile("/etc/lineos-lite-release") or os.path.isdir("/usr/share/lineos-lite")

T = {
    "title": ("Settings", "Setări"),
    "eyebrow": ("LineOS Settings", "Setări LineOS"),
    "about.v": ("Version {v}", "Versiunea {v}"),
    "about.base": ("Made by Line Inc. on {b}", "Făcut de Line Inc. pe {b}"),
    "search": ("Search", "Caută"),
    "acct.in": ("Line Account", "Cont Line"),
    "acct.out": ("Sign in with your Line account", "Conectează-te cu contul Line"),
    "acct.out2": ("Devices, picture, support", "Dispozitive, poză, suport"),
    "g.net": ("Network", "Rețea"), "g.look": ("Look", "Aspect"), "g.devices": ("Devices", "Dispozitive"),
    "g.system": ("System", "Sistem"),
    "wifi": ("Wi-Fi", "Wi-Fi"), "bt": ("Bluetooth", "Bluetooth"), "net": ("Network", "Rețea"),
    "appearance": ("Appearance", "Aspect"), "wallpaper": ("Wallpaper", "Fundal"), "displays": ("Displays", "Ecrane"),
    "sound": ("Sound", "Sunet"), "notif": ("Notifications", "Notificări"), "keyboard": ("Keyboard", "Tastatură"),
    "mouse": ("Mouse & Touchpad", "Mouse și touchpad"), "printers": ("Printers", "Imprimante"),
    "power": ("Battery & Power", "Baterie și energie"), "datetime": ("Date & Time", "Dată și oră"),
    "users": ("Users", "Utilizatori"), "lock": ("Lock Screen", "Ecran de blocare"), "update": ("Software Update", "Actualizări"),
    "help": ("Help", "Ajutor"), "about": ("About", "Despre"),
    "more": ("More Settings…", "Mai multe setări…"),
    "on": ("On", "Pornit"),
    "open": ("Open {n} Settings", "Deschide setările: {n}"),
    "net.p": ("Cable, VPN and proxy connections.", "Conexiuni prin cablu, VPN și proxy."),
    "displays.p": ("Resolution, size of text and windows, night light and more screens.", "Rezoluția, mărimea textului și a ferestrelor, lumina de noapte și mai multe ecrane."),
    "notif.p": ("Which apps can show notifications, and Do Not Disturb.", "Ce aplicații pot afișa notificări și modul Nu deranja."),
    "keyboard.p": ("Keyboard layouts, languages and shortcuts.", "Aranjamentul tastaturii, limbile și scurtăturile."),
    "mouse.p": ("Pointer speed, scrolling and the touchpad.", "Viteza cursorului, derularea și touchpad-ul."),
    "printers.p": ("Add a printer or a scanner.", "Adaugă o imprimantă sau un scanner."),
    "power.p": ("Battery, sleep and the power button.", "Bateria, starea de repaus și butonul de pornire."),
    "lock.p": ("When the screen locks and the password to unlock it.", "Când se blochează ecranul și parola pentru deblocare."),
    "wifi.p": ("Networks near you. Pick one to connect.", "Rețele din apropiere. Alege una ca să te conectezi."),
    "wifi.none": ("No Wi-Fi networks found.", "Nu am găsit rețele Wi-Fi."),
    "wifi.scan": ("Search Again", "Caută din nou"),
    "wifi.connected": ("Connected", "Conectat"),
    "wifi.pw": ("Password for {n}", "Parola pentru {n}"),
    "wifi.join": ("Connect", "Conectează"),
    "wifi.fail": ("Could not connect to {n}.", "Nu m-am putut conecta la {n}."),
    "cancel": ("Cancel", "Anulează"),
    "bt.p": ("Headphones, speakers, mice and phones.", "Căști, boxe, mouse-uri și telefoane."),
    "bt.none": ("This computer has no Bluetooth.", "Acest calculator nu are Bluetooth."),
    "mode": ("Mode", "Mod"), "light": ("Light", "Luminos"), "dark": ("Dark", "Întunecat"),
    "look.p": ("Light or dark windows, menus and panels.", "Ferestre, meniuri și panouri luminoase sau întunecate."),
    "wp.p": ("Pick a LineOS picture, or one of your own.", "Alege o poză LineOS sau una de-a ta."),
    "wp.own": ("Choose a Picture…", "Alege o poză…"),
    "vol": ("Output volume", "Volumul"), "mute": ("Mute", "Fără sunet"), "out": ("Output", "Ieșire"),
    "snd.none": ("No sound device found.", "Nu am găsit niciun dispozitiv de sunet."),
    "tz": ("Time zone", "Fus orar"), "ntp": ("Set the time automatically", "Setează ora automat"),
    "now": ("Now", "Acum"),
    "upd.p": ("LineOS, the apps and the system get updates in one go.", "LineOS, aplicațiile și sistemul se actualizează dintr-o dată."),
    "upd.go": ("Update Now", "Actualizează acum"),
    "user.p": ("Your picture is the same as your Line account picture when you change it in Line Account.",
               "Poza ta e aceeași cu poza contului Line când o schimbi din Cont Line."),
    "user.pic": ("Change Picture…", "Schimbă poza…"),
    "help.support": ("Line Support", "Line Support"), "help.support.p": ("Guides for LineOS, LineBrowser and your account", "Ghiduri pentru LineOS, LineBrowser și contul tău"),
    "help.codes": ("LINE error codes", "Coduri de eroare LINE"), "help.codes.p": ("What a LINE-XXXX code means and what to do", "Ce înseamnă un cod LINE-XXXX și ce faci"),
    "help.community": ("Line Community", "Line Community"), "help.community.p": ("Ask other people and the Line Inc. team", "Întreabă alți utilizatori și echipa Line Inc."),
    "help.report": ("Report a Problem", "Raportează o problemă"), "help.report.p": ("A private ticket to Line Inc., with the crash code", "Un tichet privat către Line Inc., cu codul erorii"),
    "about.name": ("Computer name", "Numele calculatorului"), "about.rename": ("Rename", "Redenumește"),
    "about.version": ("Version", "Versiune"), "about.cpu": ("Processor", "Procesor"), "about.mem": ("Memory", "Memorie"),
    "about.gpu": ("Graphics", "Grafică"), "about.disk": ("Storage", "Stocare"), "about.kernel": ("Kernel", "Kernel"),
    "about.desktop": ("Desktop", "Desktop"), "about.free": ("{f} free of {t}", "{f} liber din {t}"),
    "about.legal": ("Legal", "Legal"),
    "nothing": ("Nothing found.", "Nu am găsit nimic."),
}


def t(key, **kw):
    v = T.get(key, (key, key))[1 if RO else 0]
    return v.format(**kw) if kw else v


def run(cmd, timeout=8):
    """Output of a command, or "" when it is missing or fails."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def spawn(cmd):
    try:
        subprocess.Popen(cmd, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def background(work, done):
    def go():
        try:
            r, e = work(), None
        except Exception as ex:  # noqa: BLE001 - shown in the window
            r, e = None, ex
        GLib.idle_add(lambda: done(r, e) and False)
    threading.Thread(target=go, daemon=True).start()


def label(text, cls=None, xalign=0, wrap=True):
    lb = Gtk.Label(label=text, xalign=xalign)
    lb.set_line_wrap(wrap)
    lb.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    if wrap:
        lb.set_max_width_chars(60)
    for c in (cls or "").split():
        lb.get_style_context().add_class(c)
    return lb


# ------------------------------------------------------------------ the full desktop pages
# Plasma (LineOS) and XFCE (LineOS Lite) each have their own; the first one that exists opens.

MORE = {
    "wifi": (["kcmshell6", "kcm_networkmanagement"], ["nm-connection-editor"]),
    "net": (["kcmshell6", "kcm_networkmanagement"], ["nm-connection-editor"]),
    "bt": (["kcmshell6", "kcm_bluetooth"], ["blueman-manager"]),
    "appearance": (["kcmshell6", "kcm_lookandfeel"], ["xfce4-appearance-settings"]),
    "wallpaper": (["kcmshell6", "kcm_wallpaper"], ["xfdesktop-settings"]),
    "displays": (["kcmshell6", "kcm_kscreen"], ["xfce4-display-settings"]),
    "sound": (["kcmshell6", "kcm_pulseaudio"], ["pavucontrol"]),
    "notif": (["kcmshell6", "kcm_notifications"], ["xfce4-notifyd-config"]),
    "keyboard": (["kcmshell6", "kcm_keyboard"], ["xfce4-keyboard-settings"]),
    "mouse": (["kcmshell6", "kcm_mouse"], ["xfce4-mouse-settings"]),
    "printers": (["kcmshell6", "kcm_printer_manager"], ["system-config-printer"]),
    "power": (["kcmshell6", "kcm_powerdevilprofilesconfig"], ["xfce4-power-manager-settings"]),
    "datetime": (["kcmshell6", "kcm_clock"], ["time-admin"]),
    "users": (["kcmshell6", "kcm_users"], ["users-admin", "mugshot"]),
    "lock": (["kcmshell6", "kcm_screenlocker"], ["xfce4-screensaver-preferences", "light-locker-settings"]),
    "update": (["kcmshell6", "kcm_updates"], []),
    "about": (["kcmshell6", "kcm_about-distro"], ["xfce4-about"]),
}


def has_more(key):
    plasma, xfce = MORE.get(key, ([], []))
    cmds = [plasma] if PLASMA else []
    cmds += [[c] for c in xfce] if xfce and isinstance(xfce[0], str) and not PLASMA else []
    return [c for c in cmds if c and shutil.which(c[0])]


def open_more(key):
    for c in has_more(key):
        if spawn(c):
            return


def terminal(title, command):
    """A terminal window running command (lineos-update, ...)."""
    for c in (["lineos-terminal", "-e", command], ["konsole", "--hold", "-e", command],
              ["xfce4-terminal", "--title", title, "--hold", "-x", command], ["xterm", "-hold", "-e", command]):
        if shutil.which(c[0]) and spawn(c):
            return


# ------------------------------------------------------------------ pages

class Page(Gtk.Box):
    key = ""
    more_button = True
    icon = "preferences-system"
    color = "#5b6b60"

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.set_margin_top(24)
        self.set_margin_bottom(24)
        self.set_margin_start(32)
        self.set_margin_end(32)
        self.loaded = False

    def title(self):
        return t(self.key)

    def words(self):
        """Extra words the sidebar search looks for."""
        return ""

    def build(self):
        pass

    def shown(self):
        if not self.loaded:
            self.loaded = True
            self.pack_start(label((t("eyebrow").replace("LineOS", "LineOS Lite") if LITE else t("eyebrow")).upper(), "st-eyebrow"), False, False, 0)
            self.pack_start(label(self.title(), "st-h1"), False, False, 0)
            self.build()
            if self.more_button and has_more(self.key):
                b = Gtk.Button(label=t("more"), halign=Gtk.Align.START)
                b.connect("clicked", lambda *_: open_more(self.key))
                self.pack_end(b, False, False, 0)
            self.show_all()

    # helpers for the rows of a page, in bordered groups
    def group(self):
        lb = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        lb.get_style_context().add_class("st-group")
        self.pack_start(lb, False, False, 0)
        return lb

    @staticmethod
    def row(group, title, widget=None, sub=None):
        box = Gtk.Box(spacing=12)
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        text.pack_start(label(title), False, False, 0)
        if sub:
            text.pack_start(label(sub, "st-small"), False, False, 0)
        box.pack_start(text, True, True, 0)
        if widget is not None:
            widget.set_valign(Gtk.Align.CENTER)
            box.pack_end(widget, False, False, 0)
        group.add(box)
        return box


class AccountPage(Page):
    key = "acct.in"
    icon = "line-account"
    color = "#39c653"

    def __init__(self, on_change):
        super().__init__()
        self.set_margin_top(0)
        self.set_margin_start(0)
        self.set_margin_end(0)
        self.on_change = on_change

    def words(self):
        return "line account cont email password parola 2fa picture poza devices dispozitive support tichet"

    def shown(self):
        if self.loaded:
            return
        self.loaded = True
        if accountui is None:
            self.pack_start(label("Line Account is not installed.", xalign=0.5), True, True, 0)
        else:
            view = accountui.AccountView()
            view.on_change = self.on_change
            self.pack_start(view, True, True, 0)
        self.show_all()


class WifiPage(Page):
    key = "wifi"
    icon = "network-wireless"
    color = "#2f7bd8"

    def words(self):
        return "wireless internet retea network"

    def build(self):
        top = Gtk.Box(spacing=12)
        top.pack_start(label(t("wifi"), "st-strong"), True, True, 0)
        self.switch = Gtk.Switch()
        self.switch.set_active(run(["nmcli", "radio", "wifi"]) != "disabled")
        self.switch.connect("notify::active", self.toggle)
        top.pack_end(self.switch, False, False, 0)
        self.pack_start(top, False, False, 0)
        self.pack_start(label(t("wifi.p"), "st-sub"), False, False, 0)
        self.list = self.group()
        scan = Gtk.Button(label=t("wifi.scan"), halign=Gtk.Align.START)
        scan.connect("clicked", lambda *_: self.refresh(True))
        self.pack_start(scan, False, False, 0)
        self.status = label("", "st-sub")
        self.pack_start(self.status, False, False, 0)
        self.refresh(False)

    def toggle(self, sw, _p):
        background(lambda: run(["nmcli", "radio", "wifi", "on" if sw.get_active() else "off"]), lambda *_: self.refresh(False))

    def refresh(self, rescan):
        def work():
            args = ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list"]
            if rescan:
                args += ["--rescan", "yes"]
            nets, seen = [], set()
            for line in run(args, 20).splitlines():
                parts = re.split(r"(?<!\\):", line)
                if len(parts) < 4 or not parts[1] or parts[1] in seen:
                    continue
                seen.add(parts[1])
                nets.append({"use": parts[0] == "*", "ssid": parts[1].replace("\\:", ":"),
                             "signal": int(parts[2] or 0), "secure": parts[3] not in ("", "--")})
            return sorted(nets, key=lambda n: (not n["use"], -n["signal"]))

        def done(nets, _e):
            for c in self.list.get_children():
                self.list.remove(c)
            if not nets:
                self.row(self.list, t("wifi.none"))
            for n in nets or []:
                bars = "network-wireless-signal-" + ("excellent" if n["signal"] > 75 else "good" if n["signal"] > 50 else "ok" if n["signal"] > 25 else "weak")
                box = Gtk.Box(spacing=12)
                box.pack_start(Gtk.Image.new_from_icon_name(bars + "-symbolic", Gtk.IconSize.BUTTON), False, False, 0)
                box.pack_start(label(n["ssid"], wrap=False), True, True, 0)
                if n["secure"]:
                    box.pack_start(Gtk.Image.new_from_icon_name("changes-prevent-symbolic", Gtk.IconSize.BUTTON), False, False, 0)
                if n["use"]:
                    box.pack_end(label(t("wifi.connected"), "st-ok", wrap=False), False, False, 0)
                else:
                    b = Gtk.Button(label=t("wifi.join"))
                    b.connect("clicked", lambda _b, n=n: self.join(n))
                    box.pack_end(b, False, False, 0)
                self.list.add(box)
            self.list.show_all()
        background(work, done)

    def join(self, n):
        pw = None
        if n["secure"] and not run(["nmcli", "-t", "-f", "NAME", "connection", "show"]).count(n["ssid"]):
            d = Gtk.Dialog(title=t("wifi"), transient_for=self.get_toplevel(), modal=True)
            box = d.get_content_area()
            box.set_border_width(16)
            box.set_spacing(10)
            box.pack_start(label(t("wifi.pw", n=n["ssid"]), "st-strong"), False, False, 0)
            e = Gtk.Entry(visibility=False, activates_default=True)
            e.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            box.pack_start(e, False, False, 0)
            d.add_button(t("cancel"), Gtk.ResponseType.CANCEL)
            ok = d.add_button(t("wifi.join"), Gtk.ResponseType.OK)
            ok.get_style_context().add_class("suggested-action")
            d.set_default_response(Gtk.ResponseType.OK)
            d.show_all()
            r = d.run()
            pw = e.get_text()
            d.destroy()
            if r != Gtk.ResponseType.OK:
                return
        self.status.set_text("…")
        cmd = ["nmcli", "device", "wifi", "connect", n["ssid"]] + (["password", pw] if pw else [])

        def done(_r, _e):
            ok = run(["nmcli", "-t", "-f", "ACTIVE,SSID", "device", "wifi"]).find("yes:" + n["ssid"]) >= 0
            self.status.set_text("" if ok else t("wifi.fail", n=n["ssid"]))
            self.refresh(False)
        background(lambda: run(cmd, 40), done)


class BluetoothPage(Page):
    key = "bt"
    icon = "preferences-system-bluetooth"
    color = "#2f6bd8"

    def build(self):
        has = bool(glob.glob("/sys/class/bluetooth/hci*"))
        if not has:
            self.pack_start(label(t("bt.none"), "st-sub"), False, False, 0)
            return
        g = self.group()
        sw = Gtk.Switch()
        sw.set_active("Powered: yes" in run(["bluetoothctl", "show"]))
        sw.connect("notify::active", lambda w, _p: background(lambda: run(["bluetoothctl", "power", "on" if w.get_active() else "off"]), lambda *_: None))
        self.row(g, t("bt"), sw, t("bt.p"))
        devs = run(["bluetoothctl", "devices", "Paired"]).splitlines()
        if devs:
            g2 = self.group()
            for d in devs:
                parts = d.split(" ", 2)
                if len(parts) == 3:
                    self.row(g2, parts[2], None, parts[1])


class AppearancePage(Page):
    key = "appearance"
    icon = "preferences-desktop-theme"
    color = "#1d1f1e"

    def words(self):
        return "theme tema dark light intunecat luminos culori colors"

    def dark_now(self):
        if PLASMA:
            return "dark" in run(["kreadconfig6", "--group", "General", "--key", "ColorScheme"]).lower()
        return "dark" in run(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName"]).lower()

    def set_mode(self, dark):
        if PLASMA:
            if shutil.which("plasma-apply-lookandfeel"):
                feels = run(["plasma-apply-lookandfeel", "--list"]).split()
                want = [f for f in feels if ("dark" in f.lower()) == dark and ("lineos" in f.lower() or "breeze" in f.lower())]
                if want:
                    want.sort(key=lambda f: "lineos" not in f.lower())
                    run(["plasma-apply-lookandfeel", "-a", want[0]], 30)
                    return
            run(["plasma-apply-colorscheme", "BreezeDark" if dark else "BreezeLight"])
        else:
            cur = run(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName"]) or "Adwaita"
            base = re.sub(r"-?[Dd]ark$", "", cur)
            run(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-s", base + "-dark" if dark else base])
            run(["xfconf-query", "-c", "xfwm4", "-p", "/general/theme", "-s", "Default-dark" if dark else "Default"])

    def build(self):
        self.pack_start(label(t("look.p"), "st-sub"), False, False, 0)
        row = Gtk.Box(spacing=18)
        dark = self.dark_now()
        first = None
        for key, is_dark in (("light", False), ("dark", True)):
            b = Gtk.RadioButton.new_from_widget(first)
            first = first or b
            b.set_mode(False)
            b.get_style_context().add_class("st-mode")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            prev = Gtk.Box()
            prev.set_size_request(150, 96)
            prev.get_style_context().add_class("st-prev-" + key)
            box.pack_start(prev, False, False, 0)
            box.pack_start(label(t(key), xalign=0.5), False, False, 0)
            b.add(box)
            b.set_active(dark == is_dark)
            b.connect("toggled", lambda w, d=is_dark: w.get_active() and background(lambda: self.set_mode(d), lambda *_: None))
            row.pack_start(b, False, False, 0)
        self.pack_start(row, False, False, 0)


class WallpaperPage(Page):
    key = "wallpaper"
    icon = "preferences-desktop-wallpaper"
    color = "#2a9d8f"

    def words(self):
        return "background fundal desktop poza picture"

    def pictures(self):
        """Every wallpaper on the system: the LineOS ones first, then the others
        (KDE Plasma, XFCE, ...). From a KDE wallpaper package, its biggest picture."""
        exts = (".jpg", ".jpeg", ".png", ".webp", ".svg")
        seen, line, other = set(), [], []

        def add(path, dest):
            real = os.path.realpath(path)
            if real not in seen and path.lower().endswith(exts) and os.path.isfile(real):
                seen.add(real)
                dest.append(path)

        def size_of(f):
            m = re.match(r"(\d+)x(\d+)", os.path.basename(f))
            return int(m.group(1)) * int(m.group(2)) if m else 0

        for d in sorted(glob.glob("/usr/share/wallpapers/*/")):
            imgs = glob.glob(d + "contents/images/*") or glob.glob(d + "contents/images_dark/*")
            if imgs:
                best = max(imgs, key=size_of)
                add(best, line if os.path.basename(d.rstrip("/")).startswith("LineOS") else other)
            else:
                for f in sorted(glob.glob(d + "*")):
                    add(f, other)
        for f in sorted(glob.glob("/usr/share/wallpapers/*.*")):
            add(f, other)
        for f in sorted(glob.glob("/usr/share/backgrounds/**/*", recursive=True)):
            add(f, line if "lineos" in f.lower() else other)
        return line + other

    def apply(self, path):
        if PLASMA and shutil.which("plasma-apply-wallpaperimage"):
            run(["plasma-apply-wallpaperimage", path], 20)
        else:
            for prop in run(["xfconf-query", "-c", "xfce4-desktop", "-l"]).splitlines():
                if prop.endswith("/last-image"):
                    run(["xfconf-query", "-c", "xfce4-desktop", "-p", prop, "-s", path])

    def build(self):
        self.pack_start(label(t("wp.p"), "st-sub"), False, False, 0)
        flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=5, min_children_per_line=2,
                           column_spacing=10, row_spacing=10, homogeneous=True)
        from gi.repository import GdkPixbuf
        pics = self.pictures()
        slots = []
        for p in pics:
            b = Gtk.Button(relief=Gtk.ReliefStyle.NONE, tooltip_text=os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p))))
                           if "/contents/images" in p else os.path.basename(p))
            b.get_style_context().add_class("st-wp")
            b.set_halign(Gtk.Align.CENTER)
            img = Gtk.Image()
            img.set_size_request(160, 100)
            b.add(img)
            b.connect("clicked", lambda _b, p=p: background(lambda: self.apply(p), lambda *_: None))
            flow.add(b)
            slots.append((p, img))

        # big photos (some are 5120 pixels wide) take a moment to shrink: do it
        # away from the window, and keep the small copies for the next time
        cache = os.path.join(GLib.get_user_cache_dir(), "lineos-settings", "wallpapers")

        def thumb(p):
            st = os.stat(p)
            key = os.path.join(cache, "%x-%x-%s.png" % (st.st_ino, int(st.st_mtime), os.path.basename(p)[:40]))
            if os.path.isfile(key):
                return key
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(p, 320, 200, True)
            w, h = pb.get_width(), pb.get_height()
            scale = max(320 / w, 200 / h)
            full = pb.scale_simple(max(320, int(w * scale)), max(200, int(h * scale)), GdkPixbuf.InterpType.BILINEAR)
            crop = full.new_subpixbuf((full.get_width() - 320) // 2, (full.get_height() - 200) // 2, 320, 200)
            os.makedirs(cache, exist_ok=True)
            crop.savev(key, "png", [], [])
            return key

        def work():
            for p, img in slots:
                try:
                    f = thumb(p)
                except (GLib.Error, OSError):
                    GLib.idle_add(lambda i=img: i.get_parent().get_parent().hide() if i.get_parent() else None)
                    continue
                GLib.idle_add(lambda i=img, f=f: i.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(f, 160, 100, True)))

        threading.Thread(target=work, daemon=True).start()
        self.pack_start(flow, False, False, 0)
        own = Gtk.Button(label=t("wp.own"), halign=Gtk.Align.START)
        own.connect("clicked", self.choose)
        self.pack_start(own, False, False, 0)

    def choose(self, *_):
        fc = Gtk.FileChooserNative(title=t("wp.own"), transient_for=self.get_toplevel(), action=Gtk.FileChooserAction.OPEN)
        flt = Gtk.FileFilter()
        flt.set_name(t("wallpaper"))
        for m in ("image/jpeg", "image/png", "image/webp"):
            flt.add_mime_type(m)
        fc.add_filter(flt)
        if fc.run() == Gtk.ResponseType.ACCEPT:
            path = fc.get_filename()
            background(lambda: self.apply(path), lambda *_: None)


class SoundPage(Page):
    key = "sound"
    icon = "audio-volume-high"
    color = "#d0572f"

    def words(self):
        return "volume volum audio speakers boxe casti headphones microphone"

    def build(self):
        if not shutil.which("pactl") or not run(["pactl", "get-default-sink"]):
            self.pack_start(label(t("snd.none"), "st-sub"), False, False, 0)
            return
        g = self.group()
        vol = re.search(r"(\d+)%", run(["pactl", "get-sink-volume", "@DEFAULT_SINK@"]))
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        scale.set_value(int(vol.group(1)) if vol else 50)
        scale.set_size_request(260, -1)
        scale.set_draw_value(False)
        scale.connect("value-changed", lambda s: run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "%d%%" % s.get_value()]))
        self.row(g, t("vol"), scale)
        mute = Gtk.Switch()
        mute.set_active("yes" in run(["pactl", "get-sink-mute", "@DEFAULT_SINK@"]))
        mute.connect("notify::active", lambda w, _p: run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1" if w.get_active() else "0"]))
        self.row(g, t("mute"), mute)
        sinks = []
        try:
            sinks = json.loads(run(["pactl", "-f", "json", "list", "sinks"]) or "[]")
        except ValueError:
            pass
        if len(sinks) > 1:
            combo = Gtk.ComboBoxText()
            cur = run(["pactl", "get-default-sink"])
            for i, s in enumerate(sinks):
                combo.append(s.get("name", ""), s.get("description", s.get("name", "")))
                if s.get("name") == cur:
                    combo.set_active(i)
            combo.connect("changed", lambda c: run(["pactl", "set-default-sink", c.get_active_id()]))
            self.row(g, t("out"), combo)


class DateTimePage(Page):
    key = "datetime"
    icon = "preferences-system-time"
    color = "#8a3f6b"

    def words(self):
        return "time ora data clock ceas timezone fus"

    def build(self):
        info = run(["timedatectl", "show"])
        kv = dict(line.split("=", 1) for line in info.splitlines() if "=" in line)
        g = self.group()
        self.row(g, t("now"), label(GLib.DateTime.new_now_local().format("%d.%m.%Y %H:%M"), "st-sub", wrap=False))
        self.row(g, t("tz"), label(kv.get("Timezone", "") or run(["cat", "/etc/timezone"]), "st-sub", wrap=False))
        sw = Gtk.Switch()
        sw.set_active(kv.get("NTP") == "yes")
        sw.set_sensitive(bool(shutil.which("timedatectl")))
        sw.connect("notify::active", lambda w, _p: background(lambda: run(["timedatectl", "set-ntp", "true" if w.get_active() else "false"], 30), lambda *_: None))
        self.row(g, t("ntp"), sw)


class UsersPage(Page):
    key = "users"
    icon = "system-users"
    color = "#3d4fb8"

    def build(self):
        import pwd
        me = pwd.getpwuid(os.getuid())
        g = self.group()
        face = os.path.expanduser("~/.face.icon")
        pic = accountui.avatar(me.pw_gecos.split(",")[0] or me.pw_name, "", 64, face if os.path.isfile(face) else None) if accountui else Gtk.Box()
        box = self.row(g, me.pw_gecos.split(",")[0] or me.pw_name, None, me.pw_name)
        box.pack_start(pic, False, False, 0)
        box.reorder_child(pic, 0)
        change = Gtk.Button(label=t("user.pic"), valign=Gtk.Align.CENTER)
        change.connect("clicked", self.change_picture)
        box.pack_end(change, False, False, 0)
        self.pack_start(label(t("user.p"), "st-sub"), False, False, 0)

    def change_picture(self, *_):
        win = self.get_toplevel()
        if la and la.load():  # the Line account picture, also used for this user
            win.show_page("account")
            view = win.pages["account"].get_children()[0]
            return view.picture_dialog()
        fc = Gtk.FileChooserNative(title=t("user.pic"), transient_for=win, action=Gtk.FileChooserAction.OPEN)
        for d in ("/usr/share/plasma/avatars", "/usr/share/lineos-lite/avatars"):
            if os.path.isdir(d):
                fc.set_current_folder(d)
        flt = Gtk.FileFilter()
        flt.set_name(t("user.pic"))
        for m in ("image/jpeg", "image/png", "image/webp"):
            flt.add_mime_type(m)
        fc.add_filter(flt)
        if fc.run() == Gtk.ResponseType.ACCEPT and accountui:
            accountui.set_face_icon(fc.get_filename())
            self.loaded = False
            for c in self.get_children():
                c.destroy()
            self.shown()


class UpdatePage(Page):
    key = "update"
    icon = "system-software-update"
    color = "#1f8a7a"

    def words(self):
        return "update actualizare upgrade pacman apk"

    def build(self):
        self.pack_start(label(t("upd.p"), "st-sub"), False, False, 0)
        cmd = "lineos-lite-update" if shutil.which("lineos-lite-update") else "lineos-update"
        b = Gtk.Button(label=t("upd.go"), halign=Gtk.Align.START)
        b.get_style_context().add_class("suggested-action")
        b.connect("clicked", lambda *_: terminal(t("update"), cmd))
        self.pack_start(b, False, False, 0)


class SimplePage(Page):
    """Pages whose settings live in the desktop's own page."""
    more_button = False  # the page's own button opens it

    def __init__(self, key, icon, color, words=""):
        super().__init__()
        self.key, self.icon, self.color, self._words = key, icon, color, words

    def words(self):
        return self._words

    def build(self):
        self.pack_start(label(t(self.key + ".p"), "st-sub"), False, False, 0)
        b = Gtk.Button(label=t("open", n=t(self.key)), halign=Gtk.Align.START)
        b.get_style_context().add_class("suggested-action")
        b.connect("clicked", lambda *_: open_more(self.key))
        self.pack_start(b, False, False, 0)



class HelpPage(Page):
    key = "help"
    icon = "help-browser"
    color = "#39a852"

    def words(self):
        return "support suport community comunitate error eroare line-xxxx ticket tichet"

    def build(self):
        g = self.group()
        for key, url, icon in (("help.support", "https://support.lineinc.ro/", "help-browser-symbolic"),
                               ("help.codes", "https://support.lineinc.ro/errors/", "dialog-warning-symbolic"),
                               ("help.community", "https://community.lineinc.ro/", "system-users-symbolic"),
                               ("help.report", None, "mail-send-symbolic")):
            b = Gtk.Button.new_from_icon_name("go-next-symbolic", Gtk.IconSize.BUTTON)
            if url:
                b.connect("clicked", lambda _b, u=url: webbrowser.open(u))
            else:
                b.connect("clicked", lambda *_: spawn(["line-account", "--report"]))
            box = self.row(g, t(key), b, t(key + ".p"))
            img = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DND)
            box.pack_start(img, False, False, 0)
            box.reorder_child(img, 0)


class AboutPage(Page):
    key = "about"
    icon = "computer"
    color = "#5b6b60"

    def words(self):
        return "version versiune system sistem cpu ram memory hostname nume"

    def build(self):
        rel = {}
        for f in ("/etc/lineos-lite-release", "/etc/os-release"):
            try:
                for line in open(f):
                    if "=" in line:
                        k, v = line.rstrip("\n").split("=", 1)
                        rel.setdefault(k, v.strip('"'))
            except OSError:
                pass
        # always LineOS here, even if a package update put the Arch / Alpine os-release back
        name = "LineOS Lite" if LITE else "LineOS"
        pretty = rel.get("PRETTY_NAME", "")
        edition = pretty[len(name):].strip() if pretty.startswith(name + " ") else ""
        version = rel.get("VERSION") or rel.get("VERSION_ID") or rel.get("BUILD_ID", "")
        theme = Gtk.IconTheme.get_default()
        logo_name = next((n for n in ("lineos-lite", "lineos", "lineos-icon") if theme.has_icon(n)), None)
        logo = None
        for f in ("/usr/share/lineos/lineos-icon.png", "/usr/share/pixmaps/lineos.png", "/usr/share/pixmaps/lineos-lite.png"):
            if not logo_name and os.path.isfile(f):
                from gi.repository import GdkPixbuf
                try:
                    logo = Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(f, 88, 88, True))
                    break
                except GLib.Error:
                    pass
        if logo is None:
            logo = Gtk.Image.new_from_icon_name(logo_name or "computer", Gtk.IconSize.DIALOG)
            logo.set_pixel_size(88)
        card = Gtk.Box(spacing=20)
        card.get_style_context().add_class("st-about")
        card.pack_start(logo, False, False, 0)
        txt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, valign=Gtk.Align.CENTER)
        txt.pack_start(label(name, "st-big"), False, False, 0)
        if edition or version:
            txt.pack_start(label(edition or t("about.v", v=version), "st-sub"), False, False, 0)
        txt.pack_start(label(t("about.base", b="Alpine Linux" if LITE else "Arch Linux"), "st-small"), False, False, 0)
        card.pack_start(txt, True, True, 0)
        self.pack_start(card, False, False, 0)
        g = self.group()
        host = Gtk.Entry(text=socket.gethostname(), width_chars=20)
        ren = Gtk.Button(label=t("about.rename"))
        ren.connect("clicked", lambda *_: spawn(["pkexec", "hostnamectl", "set-hostname", host.get_text().strip()]) if host.get_text().strip() else None)
        hb = Gtk.Box(spacing=6)
        hb.pack_start(host, False, False, 0)
        hb.pack_start(ren, False, False, 0)
        self.row(g, t("about.name"), hb)
        cpu = re.search(r"model name\s*:\s*(.+)", open("/proc/cpuinfo").read() if os.path.exists("/proc/cpuinfo") else "")
        mem = re.search(r"MemTotal:\s*(\d+)", open("/proc/meminfo").read() if os.path.exists("/proc/meminfo") else "")
        du = shutil.disk_usage("/")
        gpu = ""
        for line in run(["lspci"]).splitlines():
            if " VGA " in line or "3D controller" in line:
                gpu = line.split(": ", 1)[-1]
                break
        gb = lambda b: "%.0f GB" % (b / 1e9)  # noqa: E731
        for k, v in (("about.version", rel.get("VERSION") or rel.get("VERSION_ID") or rel.get("BUILD_ID", "")),
                     ("about.cpu", cpu.group(1).strip() if cpu else ""),
                     ("about.mem", "%.1f GB" % (int(mem.group(1)) / 1048576) if mem else ""),
                     ("about.gpu", gpu),
                     ("about.disk", t("about.free", f=gb(du.free), t=gb(du.total))),
                     ("about.kernel", os.uname().release),
                     ("about.desktop", "KDE Plasma" if PLASMA else "XFCE")):
            if v:
                self.row(g, t(k), label(v, "st-sub", wrap=False))
        links = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
        for key, url in (("help.support", "https://support.lineinc.ro/"), ("help.community", "https://community.lineinc.ro/"),
                         ("about.legal", "https://lineinc.ro/legal.html")):
            b = Gtk.LinkButton(uri=url, label=t(key))
            links.pack_start(b, False, False, 0)
        self.pack_start(links, False, False, 0)
        self.pack_start(label("© 2023–2026 Line Inc.", "st-small", xalign=0.5), False, False, 0)


# ------------------------------------------------------------------ the window

CSS = b"""
/* LineOS look: flat, square-ish, green accent bar, mono labels (like lineinc.ro) */
.st-side { background-color: alpha(currentColor, .035); border-right: 1px solid alpha(currentColor, .1); }
.st-side list, .st-side row { background-color: transparent; }
.st-side row { border-radius: 4px; margin: 0 10px; padding: 6px 10px; box-shadow: inset 3px 0 0 transparent; }
.st-side row:hover { background-color: alpha(currentColor, .06); }
.st-side row:selected, .st-side row:selected:focus { background-color: alpha(#39c653, .16); color: inherit; box-shadow: inset 3px 0 0 #39c653; }
.st-side row:selected label { font-weight: 700; }
.st-head { font-family: monospace; font-size: 8pt; letter-spacing: 1px; opacity: .55; margin: 16px 20px 4px; }
.st-icon { min-width: 24px; min-height: 24px; opacity: .8; }
.st-side row:selected .st-icon { color: #1f9a3e; opacity: 1; }
.st-search { border-radius: 4px; margin: 12px 10px 4px; }
.st-acct { border-radius: 4px; margin: 6px 10px 6px; padding: 10px; border: 1px solid alpha(currentColor, .14); box-shadow: inset 3px 0 0 #39c653; }
.st-acct-name { font-weight: 700; }
.st-eyebrow { font-family: monospace; font-size: 8.5pt; letter-spacing: 1px; color: #1f9a3e; margin-top: 4px; }
.st-h1 { font-size: 19pt; font-weight: 800; }
.st-big { font-size: 16pt; font-weight: 800; }
.st-strong { font-weight: 700; }
.st-sub { opacity: .7; }
.st-small { font-size: 9pt; opacity: .65; }
.st-ok { color: #2fa84a; font-weight: 700; }
list.st-group { border-radius: 6px; border: 1px solid alpha(currentColor, .14); }
list.st-group row { padding: 11px 16px; border-bottom: 1px solid alpha(currentColor, .07); }
list.st-group row:last-child { border-bottom: 0; }
.st-mode { border-radius: 6px; padding: 8px; }
.st-mode:checked { box-shadow: inset 0 0 0 3px #39c653; }
.st-prev-light { background: linear-gradient(135deg, #f6f7f6 60%, #39c653 60%); border-radius: 4px; border: 1px solid alpha(#000, .15); }
.st-prev-dark { background: linear-gradient(135deg, #101511 60%, #39c653 60%); border-radius: 4px; border: 1px solid alpha(#000, .3); }
.st-wp { border-radius: 4px; padding: 2px; }
.st-wp:hover { box-shadow: inset 0 0 0 3px #39c653; }
.st-about { border-radius: 6px; padding: 18px; background-color: alpha(#39c653, .08); border: 1px solid alpha(#39c653, .3); }
button.suggested-action { background-image: none; background-color: #39c653; color: #04120a; border-color: #2fa84a; border-radius: 4px; }
"""


# the symbolic icon names differ between Breeze (LineOS) and Adwaita/elementary (Lite)
ICON_ALT = {
    "preferences-system-bluetooth": ("bluetooth-active", "bluetooth"),
    "preferences-desktop-notification": ("preferences-system-notifications", "notifications", "notification"),
    "preferences-desktop-theme": ("preferences-desktop-appearance", "applications-graphics"),
    "network-wired": ("network-wired-activated", "network-workgroup"),
    "battery": ("battery-good", "battery-full"),
    "line-account": ("avatar-default", "system-users"),
}


def icon_tile(icon, color, size=18):
    """The symbolic icon of a page, in the text colour (green when selected)."""
    box = Gtk.Box()
    box.get_style_context().add_class("st-icon")
    theme = Gtk.IconTheme.get_default()
    names = [n for n in (icon, *ICON_ALT.get(icon, ())) if theme.has_icon(n + "-symbolic")]
    img = Gtk.Image.new_from_icon_name((names[0] if names else "emblem-system") + "-symbolic", Gtk.IconSize.MENU)
    img.set_pixel_size(size)
    box.set_halign(Gtk.Align.START)
    box.set_valign(Gtk.Align.CENTER)
    box.pack_start(img, True, True, 3)
    box.set_size_request(24, 24)
    return box


class SettingsWindow(Gtk.ApplicationWindow):
    def __init__(self, app, start=None):
        super().__init__(application=app, title=t("title"))
        self.set_default_size(980, 700)
        self.set_icon_name("preferences-system")
        hb = Gtk.HeaderBar(title=t("title"), show_close_button=True)
        self.set_titlebar(hb)

        self.pages = {}
        self.content = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=120)
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        side.get_style_context().add_class("st-side")
        side.set_size_request(250, -1)
        self.search = Gtk.SearchEntry(placeholder_text=t("search"))
        self.search.get_style_context().add_class("st-search")
        self.search.connect("search-changed", self.filter)
        side.pack_start(self.search, False, False, 0)

        self.acct_btn = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        self.acct_btn.get_style_context().add_class("st-acct")
        self.acct_btn.connect("clicked", lambda *_: self.show_page("account"))
        side.pack_start(self.acct_btn, False, False, 0)
        self.fill_account(la.load() if la else None)

        self.list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.list.set_header_func(self.header)
        self.list.connect("row-selected", self.selected)
        scroller = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroller.add(self.list)
        side.pack_start(scroller, True, True, 0)
        self.nothing = label(t("nothing"), "st-sub", xalign=0.5)
        self.nothing.set_no_show_all(True)
        side.pack_start(self.nothing, False, False, 12)

        self.add_page("account", AccountPage(self.fill_account), None)
        groups = [
            ("g.net", [("wifi", WifiPage()), ("bt", BluetoothPage()),
                       ("net", SimplePage("net", "network-wired", "#2f7bd8", "ethernet vpn proxy"))]),
            ("g.look", [("appearance", AppearancePage()), ("wallpaper", WallpaperPage()),
                        ("displays", SimplePage("displays", "video-display", "#4a5bd0", "monitor ecran rezolutie resolution scale")),
                        ("notif", SimplePage("notif", "preferences-desktop-notification", "#d04040", "notificari do not disturb"))]),
            ("g.devices", [("sound", SoundPage()),
                           ("keyboard", SimplePage("keyboard", "input-keyboard", "#6b7a70", "layout limba shortcuts scurtaturi")),
                           ("mouse", SimplePage("mouse", "input-mouse", "#6b7a70", "touchpad trackpad cursor")),
                           ("printers", SimplePage("printers", "printer", "#6b7a70", "print imprimanta")),
                           ("power", SimplePage("power", "battery", "#2f9d4a", "baterie energie sleep"))]),
            ("g.system", [("datetime", DateTimePage()), ("users", UsersPage()),
                          ("lock", SimplePage("lock", "system-lock-screen", "#1d1f1e", "parola password blocare")),
                          ("update", UpdatePage()), ("help", HelpPage()), ("about", AboutPage())]),
        ]
        for g, items in groups:
            for key, page in items:
                if isinstance(page, SimplePage) and not has_more(key):
                    continue
                if key == "power" and not glob.glob("/sys/class/power_supply/BAT*"):
                    continue
                self.add_page(key, page, g)

        pane = Gtk.Paned()
        pane.pack1(side, False, False)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.add(self.content)
        pane.pack2(scroll, True, False)
        self.add(pane)
        self.show_all()
        self.show_page(start if start in self.pages else ("account" if la and not la.load() else "wifi"))

    def fill_account(self, account):
        for c in self.acct_btn.get_children():
            self.acct_btn.remove(c)
        box = Gtk.Box(spacing=10)
        if accountui:
            pic = la.avatar_file(account) if account and account.get("avatar") else None
            box.pack_start(accountui.avatar((account or {}).get("name"), (account or {}).get("email", "L"), 44, pic), False, False, 0)
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1, valign=Gtk.Align.CENTER)
        if account:
            row = Gtk.Box(spacing=5)
            row.pack_start(label(account.get("name") or account.get("email", ""), "st-acct-name", wrap=False), False, False, 0)
            if account.get("staff") and accountui:  # the green check of Line Inc. staff
                mark = Gtk.Image.new_from_pixbuf(accountui.staff_mark(14))
                mark.set_tooltip_text(account.get("staff_title") or accountui.t("staff"))
                row.pack_start(mark, False, False, 0)
            text.pack_start(row, False, False, 0)
            text.pack_start(label(t("acct.in"), "st-small", wrap=False), False, False, 0)
        else:
            text.pack_start(label(t("acct.out"), "st-acct-name"), False, False, 0)
            text.pack_start(label(t("acct.out2"), "st-small", wrap=False), False, False, 0)
        box.pack_start(text, True, True, 0)
        self.acct_btn.add(box)
        self.acct_btn.show_all()

    def add_page(self, key, page, group):
        self.pages[key] = page
        self.content.add_named(page, key)
        if group is None:
            return
        row = Gtk.ListBoxRow()
        row.key, row.group = key, group
        row.words = (page.title() + " " + page.words()).lower()
        box = Gtk.Box(spacing=10, hexpand=True, halign=Gtk.Align.FILL)
        box.pack_start(icon_tile(page.icon, page.color), False, False, 0)
        name = label(page.title(), wrap=False)
        name.set_halign(Gtk.Align.START)
        box.pack_start(name, True, True, 0)
        row.add(box)
        self.list.add(row)

    def header(self, row, before):
        if before is None or before.group != row.group:
            row.set_header(label(t(row.group).upper(), "st-head"))
        else:
            row.set_header(None)

    def selected(self, _lb, row):
        if row is not None:
            self.show_page(row.key, select=False)

    def show_page(self, key, select=True):
        page = self.pages[key]
        page.shown()
        self.content.set_visible_child_name(key)
        if select:
            for r in self.list.get_children():
                if r.key == key:
                    self.list.select_row(r)
                    break
            else:
                self.list.unselect_all()

    def filter(self, entry):
        q = entry.get_text().strip().lower()
        shown = 0
        for r in self.list.get_children():
            ok = not q or all(w in r.words for w in q.split())
            r.set_visible(ok)
            shown += ok
        self.list.invalidate_headers()
        self.nothing.set_visible(shown == 0)
        if q and shown:
            first = next(r for r in self.list.get_children() if r.get_visible())
            self.list.select_row(first)


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="ro.lineinc.Settings")
        self.start = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        for css in ([CSS, accountui.CSS] if accountui else [CSS]):
            prov = Gtk.CssProvider()
            prov.load_from_data(css)
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        win = self.get_active_window() or SettingsWindow(self, self.start)
        win.present()


def main():
    app = App()
    args = sys.argv[1:]
    if args and not args[0].startswith("-"):
        app.start = args.pop(0)  # lineos-settings wifi / account / about ...
    return app.run([sys.argv[0]] + args)
