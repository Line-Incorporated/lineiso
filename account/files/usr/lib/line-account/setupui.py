# LineOS - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro
#
# The full-screen setup look shared by two programs of LineOS and LineOS Lite:
#   lineos-firstrun  (this package)  the assistant at the first start after the
#                                    installation: Hello, Wi-Fi, Line account
#   lineos-setup     (live ISO)      "Install LineOS" of the boot menu
# Wallpaper, top bar with the network state, cards, Wi-Fi page.

import os
import shutil
import subprocess
import threading
import urllib.request

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402

LITE = os.path.exists("/etc/alpine-release")
PRODUCT = "LineOS Lite" if LITE else "LineOS"
VERSION = "1.0" if LITE else "1.0 Cookie"
LOGO = "/usr/share/pixmaps/lineos-icon.png" if LITE else "/usr/share/lineos/lineos-icon.png"
ACCOUNT_ICON = "/usr/share/icons/hicolor/scalable/apps/line-account.svg"
# Dash, the Line mascot (lineos-account ships the pictures)
DASH = "/usr/share/line-account/dash/dash-{}.png"
WALLPAPERS = "/usr/share/backgrounds/lineos-lite" if LITE else "/usr/share/lineos/backgrounds"
CHECK_URLS = ("https://lineinc.ro",
              "https://dl-cdn.alpinelinux.org" if LITE else "https://archlinux.org")

COMMON_TEXT = {
    "en": {
        "continue": "Continue",
        "back": "Back",
        "cancel": "Cancel",
        "net_title": "Connect to the internet",
        "wired": "Connected with a network cable.",
        "net_ok": "You are connected to the internet.",
        "skip_net": "Continue without internet",
        "scan": "Refresh",
        "connect": "Connect",
        "password_for": "Password for “{s}”",
        "connecting": "Connecting to “{s}”…",
        "connected": "Connected to “{s}”.",
        "conn_fail": "Could not connect: {e}",
        "no_wifi": "No Wi-Fi adapter found. Plug in a network cable, or use a USB Wi-Fi adapter.",
        "no_nets": "No networks found. Click Refresh to search again.",
        "searching": "Looking for networks…",
        "secured": "secured",
        "open": "open",
        "net_on": "Connected",
        "net_off": "Not connected",
        "restart": "Restart",
        "shutdown": "Shut Down",
    },
    "ro": {
        "continue": "Continuă",
        "back": "Înapoi",
        "cancel": "Anulează",
        "net_title": "Conectează-te la internet",
        "wired": "Conectat prin cablu de rețea.",
        "net_ok": "Ești conectat la internet.",
        "skip_net": "Continuă fără internet",
        "scan": "Reîmprospătează",
        "connect": "Conectează",
        "password_for": "Parola pentru „{s}”",
        "connecting": "Se conectează la „{s}”…",
        "connected": "Conectat la „{s}”.",
        "conn_fail": "Conectarea a eșuat: {e}",
        "no_wifi": "Nu s-a găsit niciun adaptor Wi-Fi. Conectează un cablu de rețea sau un adaptor Wi-Fi USB.",
        "no_nets": "Nu s-au găsit rețele. Apasă Reîmprospătează pentru a căuta din nou.",
        "searching": "Se caută rețele…",
        "secured": "securizată",
        "open": "deschisă",
        "net_on": "Conectat",
        "net_off": "Neconectat",
        "restart": "Repornește",
        "shutdown": "Oprește",
    },
}

CSS = b"""
.ls-root { background: #0b1410; }
.ls-bar { background: rgba(0,0,0,0.45); padding: 6px 16px; }
.ls-bar label { color: #e8f2ea; font-size: 10.5pt; }
.ls-bar button { background: transparent; border: none; box-shadow: none; color: #e8f2ea;
                 padding: 2px 10px; border-radius: 6px; }
.ls-bar button:hover { background: rgba(255,255,255,0.14); }
.ls-card { background: rgba(250,251,250,0.97); border-radius: 18px; padding: 36px 44px;
           box-shadow: 0 18px 60px rgba(0,0,0,0.45); }
.ls-card label { color: #1d2420; }
/* small screens (netbooks) */
.ls-tiny .ls-card { padding: 14px 24px; }
.ls-tiny .ls-title { font-size: 15pt; }
.ls-tiny .ls-hello { font-size: 22pt; }
.ls-title { font-size: 22pt; font-weight: 700; }
.ls-hello { font-size: 34pt; font-weight: 700; }
.ls-sub { color: #5b665f; font-size: 11pt; }
.ls-small { color: #6b766f; font-size: 9.5pt; }
.ls-err { color: #c62828; font-size: 10pt; }
.ls-ok { color: #1e7d32; font-size: 10.5pt; font-weight: 600; }
.ls-field-label { color: #4f5b54; font-size: 9.5pt; }
.ls-card entry { border-radius: 8px; padding: 6px 10px; min-height: 26px; }
list.ls-list { background: transparent; }
list.ls-list row { border-radius: 10px; padding: 8px 12px; margin: 1px 0; }
list.ls-list row:hover { background: rgba(30,125,50,0.08); }
list.ls-list row:selected { background: #39c653; }
list.ls-list row:selected label { color: #0b1a10; }
.ls-box { background: #ffffff; border: 1px solid #dfe5e1; border-radius: 12px; padding: 4px; }
.ls-option { border-radius: 14px; padding: 14px 16px; background: #ffffff; border: 1px solid #dfe5e1; }
.ls-option:hover { border-color: #39c653; background: #f4fbf5; }
label.ls-opt-title { font-size: 12.5pt; font-weight: 600; }
.ls-choice { border-radius: 14px; padding: 16px 18px; background: #ffffff; border: 2px solid #dfe5e1; }
.ls-choice.ls-on { border-color: #39c653; background: #f2fbf3; }
button.ls-primary { background: #39c653; color: #08150c; font-weight: 600; border: none;
                    border-radius: 9px; padding: 8px 26px; box-shadow: none; }
button.ls-primary:hover { background: #45d260; }
button.ls-primary:disabled { background: #b9dcbf; color: #5f7a65; }
button.ls-plain { border-radius: 9px; padding: 8px 20px; }
button.ls-link { background: transparent; border: none; box-shadow: none; color: #1e7d32; padding: 2px 0; }
button.ls-link:hover { text-decoration: underline; }
.ls-card button.ls-link label { color: #1e7d32; font-weight: 600; }
.ls-avatar { background: #39c653; border-radius: 40px; min-width: 80px; min-height: 80px; }
.ls-avatar label { color: #08150c; font-size: 30pt; font-weight: 700; }
"""


def ui_lang(lang):
    return "ro" if lang.startswith("ro") else "en"


def online():
    for url in CHECK_URLS:
        try:
            urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=5)
            return True
        except Exception:  # noqa: BLE001 - any failure means "not online"
            continue
    return False


def wired():
    """A network cable is connected (NetworkManager)."""
    try:
        r = subprocess.run(["nmcli", "-t", "-f", "TYPE,STATE", "device"], capture_output=True, text=True, timeout=5)
        return any(line.startswith("ethernet:connected") for line in r.stdout.splitlines())
    except (OSError, subprocess.SubprocessError):
        return False


def in_thread(work, done):
    """work() in the background, then done(result) in the GTK main loop."""
    def run():
        try:
            res = work()
        except Exception as e:  # noqa: BLE001 - shown to the user by done()
            res = e
        GLib.idle_add(done, res)
    threading.Thread(target=run, daemon=True).start()


def label(text, cls=None, wrap=True, xalign=0.0, markup=False):
    w = Gtk.Label()
    if markup:
        w.set_markup(text)
    else:
        w.set_text(text)
    w.set_xalign(xalign)
    if xalign == 0.5:
        w.set_justify(Gtk.Justification.CENTER)
    w.set_line_wrap(wrap)
    if wrap:
        w.set_max_width_chars(60)
    if cls:
        w.get_style_context().add_class(cls)
    return w


def image(path, size):
    try:
        return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(path, size, size))
    except Exception:  # noqa: BLE001
        return Gtk.Image.new_from_icon_name("system-software-install", Gtk.IconSize.DIALOG)


def mascot(pose, width=200):
    """Dash in one of his poses (hello, happy, thinking, sleep); the LineOS logo without the file."""
    try:
        return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(DASH.format(pose), width, -1, True))
    except Exception:  # noqa: BLE001
        return image(LOGO, 72)


def hidden(widget):
    """Shown only when set_visible(True) is called (show_all() leaves it hidden)."""
    widget.show_all()
    widget.set_no_show_all(True)
    widget.hide()
    return widget


def icon(name, size=40):
    img = Gtk.Image.new_from_icon_name(name, Gtk.IconSize.DIALOG)
    img.set_pixel_size(size)
    return img


def button(text, cls, cb):
    b = Gtk.Button(label=text)
    b.get_style_context().add_class(cls)
    b.connect("clicked", lambda *_: cb())
    return b


def entry(password=False, purpose=None):
    e = Gtk.Entry()
    if password:
        e.set_visibility(False)
        e.set_input_purpose(Gtk.InputPurpose.PASSWORD)
    elif purpose:
        e.set_input_purpose(purpose)
    return e


def field(caption, widget):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    box.pack_start(label(caption, "ls-field-label", wrap=False), False, False, 0)
    box.pack_start(widget, False, False, 0)
    return box


class Background(Gtk.DrawingArea):
    """The wallpaper, scaled to cover the screen and darkened."""

    def __init__(self):
        super().__init__()
        self.pix = None
        try:
            names = sorted(f for f in os.listdir(WALLPAPERS) if f.lower().endswith((".jpg", ".png")))
            if names:
                self.pix = GdkPixbuf.Pixbuf.new_from_file(os.path.join(WALLPAPERS, names[0]))
        except Exception:  # noqa: BLE001 - the plain colour is fine
            self.pix = None
        self.scaled = None
        self.connect("draw", self.on_draw)

    def on_draw(self, _w, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        if self.pix:
            if not self.scaled or self.scaled[0] != (w, h):
                pw, ph = self.pix.get_width(), self.pix.get_height()
                s = max(w / pw, h / ph)
                sw, sh = max(1, int(pw * s)), max(1, int(ph * s))
                self.scaled = ((w, h), self.pix.scale_simple(sw, sh, GdkPixbuf.InterpType.BILINEAR), sw, sh)
            _, pb, sw, sh = self.scaled
            Gdk.cairo_set_source_pixbuf(cr, pb, (w - sw) / 2, (h - sh) / 2)
            cr.paint()
            cr.set_source_rgba(0, 0.03, 0.01, 0.55)
        else:
            cr.set_source_rgb(0.04, 0.08, 0.06)
        cr.paint()
        return False


class WifiList(Gtk.Box):
    """Wi-Fi networks with the password asked right under the list."""

    def __init__(self, t, on_change):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.t = t
        self.on_change = on_change
        self.target = None

        frame = Gtk.Box()
        frame.get_style_context().add_class("ls-box")
        self.listbox = Gtk.ListBox()
        self.listbox.get_style_context().add_class("ls-list")
        self.listbox.connect("row-activated", self.on_row)
        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sw.set_size_request(-1, 220 if Gdk.Screen.get_default().get_height() >= 700 else 120)
        sw.add(self.listbox)
        frame.pack_start(sw, True, True, 0)
        self.frame = hidden(frame)
        self.pack_start(self.frame, False, False, 0)

        self.pwbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.pwlabel = label("", "ls-field-label", wrap=False)
        self.pw = entry(password=True)
        self.pw.connect("activate", lambda *_: self.connect_to(self.target, self.pw.get_text()))
        row = Gtk.Box(spacing=8)
        row.pack_start(self.pw, True, True, 0)
        row.pack_start(button(t["connect"], "ls-primary",
                              lambda: self.connect_to(self.target, self.pw.get_text())), False, False, 0)
        self.pwbox.pack_start(self.pwlabel, False, False, 0)
        self.pwbox.pack_start(row, False, False, 0)
        self.pack_start(hidden(self.pwbox), False, False, 0)

        bottom = Gtk.Box(spacing=8)
        self.status = label("", "ls-small")
        bottom.pack_start(self.status, True, True, 0)
        refresh = button(t["scan"], "ls-link", lambda: self.scan(rescan=True))
        bottom.pack_end(refresh, False, False, 0)
        self.pack_start(bottom, False, False, 0)
        self.scan()

    def scan(self, rescan=False):
        self.status.set_text(self.t["searching"])

        def work():
            if not shutil.which("nmcli"):
                return None
            devs = subprocess.run(["nmcli", "-t", "-f", "TYPE", "device"], capture_output=True, text=True)
            if "wifi" not in devs.stdout.split():
                return None
            cmd = ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list"]
            if rescan:
                cmd += ["--rescan", "yes"]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            seen, nets = set(), []
            for line in r.stdout.splitlines():
                parts = line.replace("\\:", "\x00").split(":")
                if len(parts) < 4:
                    continue
                inuse, ssid, signal, sec = (p.replace("\x00", ":") for p in parts[:4])
                if not ssid or ssid in seen:
                    continue
                seen.add(ssid)
                nets.append((inuse == "*", ssid, int(signal or 0), sec not in ("", "--")))
            return sorted(nets, key=lambda n: (not n[0], -n[2]))

        def done(nets):
            for c in self.listbox.get_children():
                self.listbox.remove(c)
            self.frame.set_visible(isinstance(nets, list))
            if not isinstance(nets, list):
                self.status.set_text(self.t["no_wifi"])
                return
            self.status.set_text("" if nets else self.t["no_nets"])
            for inuse, ssid, signal, secured in nets:
                row = Gtk.ListBoxRow()
                row.ssid, row.secured = ssid, secured
                h = Gtk.Box(spacing=12)
                bars = "excellent" if signal > 75 else "good" if signal > 50 else "ok" if signal > 25 else "weak"
                h.pack_start(icon(f"network-wireless-signal-{bars}-symbolic", 18), False, False, 0)
                h.pack_start(label(ssid, wrap=False), True, True, 0)
                h.pack_end(label("✓" if inuse else ("🔒" if secured else ""), "ls-small", wrap=False),
                           False, False, 0)
                row.add(h)
                self.listbox.add(row)
            self.listbox.show_all()

        in_thread(work, done)

    def on_row(self, _lb, row):
        self.target = row.ssid
        if row.secured:
            self.pwlabel.set_text(self.t["password_for"].format(s=row.ssid))
            self.pw.set_text("")
            self.pwbox.set_visible(True)
            self.pw.grab_focus()
        else:
            self.pwbox.set_visible(False)
            self.connect_to(row.ssid, None)

    def connect_to(self, ssid, pw):
        if not ssid:
            return
        self.status.set_text(self.t["connecting"].format(s=ssid))

        def work():
            cmd = ["nmcli", "device", "wifi", "connect", ssid]
            if pw:
                cmd += ["password", pw]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return r.returncode == 0, ((r.stderr or r.stdout).strip().splitlines() or [""])[-1]

        def done(res):
            if isinstance(res, Exception):
                res = (False, str(res))
            ok, msg = res
            if ok:
                self.pwbox.set_visible(False)
                self.status.set_text(self.t["connected"].format(s=ssid))
            else:
                self.status.set_text(self.t["conn_fail"].format(e=msg.replace("Error: ", "")))
            self.scan()
            self.on_change()

        in_thread(work, done)


class SetupWindow(Gtk.Window):
    """Full screen: wallpaper, top bar, one card at a time in self.stack.

    A program adds its texts, its pages() and what happens after the Wi-Fi page."""

    def __init__(self, title, text, lang):
        super().__init__(title=title)
        self.text = {k: {**COMMON_TEXT[k], **text[k]} for k in COMMON_TEXT}
        self.lang = lang
        self.t = self.text[ui_lang(lang)]
        self.title_text = title
        self.net = None          # None: not checked yet
        self.cable = False

        # light cards on a picture: the same on a dark desktop theme
        st = Gtk.Settings.get_default()
        st.set_property("gtk-theme-name", "Adwaita")
        st.set_property("gtk-application-prefer-dark-theme", False)
        prov = Gtk.CssProvider()
        prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.get_style_context().add_class("ls-root")
        self.connect("delete-event", lambda *_: True)  # left only with the buttons

        overlay = Gtk.Overlay()
        overlay.add(Background())
        layer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        overlay.add_overlay(layer)
        self.add(overlay)
        self.bar = Gtk.Box(spacing=8)
        self.bar.get_style_context().add_class("ls-bar")
        layer.pack_start(self.bar, False, False, 0)
        self.build_bar()

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(260)
        self.stack.set_vhomogeneous(False)
        self.stack.set_hhomogeneous(False)
        self.stack.set_interpolate_size(True)
        self.stack.set_halign(Gtk.Align.CENTER)
        self.stack.set_valign(Gtk.Align.CENTER)
        # small screens (Eee PC: 800x480, 1024x600): a card taller than the
        # screen scrolls instead of losing its buttons
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroll.add(self.stack)
        layer.pack_start(scroll, True, True, 0)
        for name, page in self.pages():
            self.stack.add_named(page, name)

        # the size of the screen even before (or without) the window manager
        # making it full screen
        self.small = False
        try:
            mon = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
            geo = mon.get_geometry()
            self.small = geo.height < 700
            self.set_default_size(geo.width, geo.height)
            self.move(geo.x, geo.y)
        except Exception:  # noqa: BLE001
            self.set_default_size(1280, 800)
        if self.small:
            self.get_style_context().add_class("ls-tiny")
        self.fullscreen()
        self.show_all()
        self.check_net()
        GLib.timeout_add_seconds(8, self.check_net)

    def pages(self):
        raise NotImplementedError

    # ---- helpers ------------------------------------------------------------
    def tx(self, key, **kw):
        return self.t[key].format(p=PRODUCT, **kw)

    def card(self, width=620):
        c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        c.get_style_context().add_class("ls-card")
        c.set_size_request(width, -1)
        return c

    def heading(self, c, title, sub=None, pic=None, size=64):
        if pic:
            c.pack_start(image(pic, size), False, False, 0)
        c.pack_start(label(title, "ls-title", xalign=0.5), False, False, 0)
        if sub:
            c.pack_start(label(sub, "ls-sub", xalign=0.5), False, False, 0)

    def go(self, page):
        self.stack.set_visible_child_name(page)

    def page(self):
        return self.stack.get_visible_child_name()

    def busy(self, widgets, on):
        for w in widgets:
            w.set_sensitive(not on)

    def build_bar(self):
        self.bar.pack_start(label(f"<b>{self.title_text}</b>", wrap=False, markup=True), False, False, 0)
        power = Gtk.MenuButton()
        power.add(icon("system-shutdown-symbolic", 16))
        menu = Gtk.Menu()
        for key, action in (("restart", "reboot"), ("shutdown", "poweroff")):
            it = Gtk.MenuItem(label=self.tx(key))
            it.connect("activate", lambda _i, a=action: self.power(a))
            menu.append(it)
        menu.show_all()
        power.set_popup(menu)
        self.bar.pack_end(power, False, False, 0)
        nb = Gtk.Box(spacing=6)
        self.net_icon = icon("network-offline-symbolic", 16)
        self.net_label = label("", wrap=False)
        nb.pack_start(self.net_icon, False, False, 0)
        nb.pack_start(self.net_label, False, False, 0)
        self.bar.pack_end(nb, False, False, 8)

    def power(self, action):
        # elogind on LineOS Lite, systemd-logind on LineOS: no password needed
        tool = "loginctl" if LITE else "systemctl"
        subprocess.Popen([tool, action])

    # ---- Wi-Fi page ---------------------------------------------------------
    def page_network(self, sub, back, after):
        c = self.card(600)
        self.heading(c, self.tx("net_title"), sub)
        self.net_state = hidden(label("", "ls-ok", xalign=0.5))
        c.pack_start(self.net_state, False, False, 0)
        c.pack_start(WifiList(self.t, self.check_net), False, False, 0)
        btns = Gtk.Box(spacing=10)
        btns.pack_start(button(self.tx("back"), "ls-plain", back), False, False, 0)
        self.net_next = hidden(button(self.tx("continue"), "ls-primary", after))
        self.net_skip = hidden(button(self.tx("skip_net"), "ls-plain", after))
        btns.pack_end(self.net_next, False, False, 0)
        btns.pack_end(self.net_skip, False, False, 0)
        c.pack_start(btns, False, False, 6)
        return c

    def check_net(self):
        def done(res):
            self.net, self.cable = res if isinstance(res, tuple) else (False, False)
            self.net_changed()
        in_thread(lambda: (online(), wired()), done)
        return True

    def net_changed(self):
        on = bool(self.net)
        self.net_label.set_text(self.tx("net_on" if on else "net_off"))
        self.net_icon.set_from_icon_name(
            ("network-wired-symbolic" if self.cable else "network-wireless-signal-excellent-symbolic")
            if on else "network-offline-symbolic", Gtk.IconSize.MENU)
        self.net_state.set_visible(on)
        self.net_state.set_text(self.tx("wired" if self.cable else "net_ok") if on else "")
        self.net_next.set_visible(on)
        self.net_skip.set_visible(not on)
