# LineOS - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro
#
# The Line account screens (sign in, 2-step code, picture, devices, support),
# used by the Line Account window (line-account) and by LineOS Settings.
import os
import sys
import threading
import time
import webbrowser

sys.path.insert(0, "/usr/lib/line-account")
import lineaccount as la  # noqa: E402

import gi  # noqa: E402
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

RO = os.environ.get("LANG", "").startswith("ro") or os.environ.get("LANGUAGE", "").startswith("ro")
T = {
    "title": ("Line Account", "Cont Line"),
    "si.h": ("Sign in with your Line account", "Conectează-te cu contul Line"),
    "si.p": ("The same account as on lineinc.ro and in LineBrowser.", "Același cont ca pe lineinc.ro și în LineBrowser."),
    "email": ("Email", "E-mail"),
    "password": ("Password", "Parolă"),
    "name": ("Name (optional)", "Nume (opțional)"),
    "newpass": ("Password (at least 10 characters)", "Parolă (cel puțin 10 caractere)"),
    "signin": ("Sign In", "Conectare"),
    "create.link": ("Create a Line account", "Creează un cont Line"),
    "forgot": ("Forgot password?", "Ai uitat parola?"),
    "su.h": ("Create your Line account", "Creează-ți contul Line"),
    "su.p": ("One account for LineOS, LineBrowser and Line Inc. support.", "Un singur cont pentru LineOS, LineBrowser și suportul Line Inc."),
    "agree": ("I agree to the Terms and the account privacy notice", "Sunt de acord cu Termenii și nota de confidențialitate a contului"),
    "read": ("Read them", "Citește-le"),
    "create": ("Create Account", "Creează contul"),
    "back": ("Back", "Înapoi"),
    "privacy": ("Line Inc. keeps your email, name and the list of your devices. Your password is never stored, and nothing is shared or sold.",
                "Line Inc. păstrează e-mailul, numele și lista dispozitivelor tale. Parola nu este păstrată, iar nimic nu este partajat sau vândut."),
    "since": ("Member since {d}", "Membru din {d}"),
    "this": ("This computer", "Acest calculator"),
    "devices": ("Devices", "Dispozitive"),
    "devices.p": ("Everywhere your Line account is signed in.", "Peste tot unde este conectat contul tău Line."),
    "k.web": ("Website", "Site"),
    "k.device": ("LineBrowser", "LineBrowser"),
    "k.lineos": ("LineOS computer", "Calculator LineOS"),
    "k.lineos-lite": ("LineOS Lite computer", "Calculator LineOS Lite"),
    "k.community": ("Line Community", "Line Community"),
    "k.dashboard": ("Line Inc. dashboard", "Dashboard Line Inc."),
    "used": ("last used {w}", "folosit {w}"),
    "now": ("just now", "chiar acum"),
    "min": ("{n} min ago", "acum {n} min"),
    "hours": ("{n} h ago", "acum {n} h"),
    "day": ("yesterday", "ieri"),
    "days": ("{n} days ago", "acum {n} zile"),
    "out": ("Sign Out", "Deconectează"),
    "out.q": ("Sign out {label}?", "Deconectezi {label}?"),
    "out.p": ("It will have to sign in again to use your Line account.", "Va trebui să se conecteze din nou pentru a folosi contul Line."),
    "support": ("Support", "Suport"),
    "report": ("Report a Problem…", "Raportează o problemă…"),
    "tickets": ("Your tickets", "Tichetele tale"),
    "tickets.0": ("No support tickets.", "Niciun tichet de suport."),
    "st.open": ("open", "deschis"), "st.answered": ("answered", "răspuns primit"), "st.closed": ("closed", "închis"),
    "manage": ("Manage on lineinc.ro", "Gestionează pe lineinc.ro"),
    "signout": ("Sign Out of This Computer", "Deconectează acest calculator"),
    "signout.q": ("Sign out of your Line account on this computer?", "Deconectezi contul Line de pe acest calculator?"),
    "offline": ("No internet connection. Showing the details saved on this computer.", "Fără conexiune la internet. Se afișează datele salvate pe acest calculator."),
    "removed": ("This computer was signed out of your Line account (on lineinc.ro, or because the password changed).",
                "Acest calculator a fost deconectat din contul Line (de pe lineinc.ro sau pentru că s-a schimbat parola)."),
    "rp.title": ("Report a Problem", "Raportează o problemă"),
    "rp.product": ("Product", "Produs"),
    "rp.subject": ("Subject", "Subiect"),
    "rp.code": ("Error code", "Cod de eroare"),
    "rp.nocode": ("No error code", "Fără cod de eroare"),
    "rp.attach": ("Attach the crash report (error details and system information, no personal files)",
                  "Atașează raportul de eroare (detaliile erorii și informații despre sistem, fără fișiere personale)"),
    "rp.msg": ("What happened? What were you doing?", "Ce s-a întâmplat? Ce făceai?"),
    "rp.send": ("Send", "Trimite"),
    "rp.cancel": ("Cancel", "Anulează"),
    "rp.done": ("Sent. Ticket #{id}: Line Inc. will answer by email and in Line Account.", "Trimis. Tichetul #{id}: Line Inc. îți va răspunde pe e-mail și în Cont Line."),
    "p.lineos": ("LineOS", "LineOS"), "p.lineos-lite": ("LineOS Lite", "LineOS Lite"), "p.linebrowser": ("LineBrowser", "LineBrowser"),
    "p.linecamera": ("LineCamera", "LineCamera"), "p.website": ("lineinc.ro", "lineinc.ro"), "p.other": ("Something else", "Altceva"),
    "e.wrong_login": ("The email or password is not right.", "E-mailul sau parola nu sunt corecte."),
    "e.email_not_verified": ("Confirm your email first: open the link we sent you (we just sent it again), then sign in.",
                             "Confirmă mai întâi e-mailul: deschide linkul primit (tocmai l-am retrimis), apoi conectează-te."),
    "check_email": ("Almost done. We sent a link to {e}. Open it to confirm your email, then sign in.",
                    "Aproape gata. Am trimis un link la {e}. Deschide-l ca să confirmi e-mailul, apoi conectează-te."),
    "e.email_taken": ("There is already a Line account with this email. Sign in instead.", "Există deja un cont Line cu acest e-mail. Conectează-te."),
    "e.weak_password": ("The password needs at least 10 characters.", "Parola trebuie să aibă cel puțin 10 caractere."),
    "e.invalid_email": ("That does not look like an email address.", "Aceasta nu pare o adresă de e-mail."),
    "e.too_many_attempts": ("Too many tries. Wait a few minutes and try again.", "Prea multe încercări. Așteaptă câteva minute."),
    "e.offline": ("No connection to lineinc.ro. Check the internet connection and try again.", "Nu există conexiune cu lineinc.ro. Verifică internetul și încearcă din nou."),
    "e.invalid_subject": ("Write a short subject (3 to 120 characters).", "Scrie un subiect scurt (3–120 caractere)."),
    "e.invalid_body": ("Tell us a bit more (at least 10 characters).", "Spune-ne puțin mai mult (cel puțin 10 caractere)."),
    "tf.h": ("2-step verification", "Verificare în doi pași"),
    "tf.p": ("Type the 6-digit code from the authenticator app on your phone.", "Scrie codul de 6 cifre din aplicația de autentificare de pe telefon."),
    "tf.code": ("Code", "Cod"),
    "tf.go": ("Continue", "Continuă"),
    "tf.lost": ("Lost your phone? Type one of your backup codes.", "Ți-ai pierdut telefonul? Scrie unul dintre codurile de rezervă."),
    "tf.on": ("2-step verification is on.", "Verificarea în doi pași este pornită."),
    "tf.off": ("2-step verification is off. Turn it on so that your password alone is not enough to sign in.",
               "Verificarea în doi pași este oprită. Pornește-o ca parola singură să nu fie de ajuns pentru conectare."),
    "tf.setup": ("Set Up on lineinc.ro", "Pornește pe lineinc.ro"),
    "tf.manage": ("Manage", "Gestionează"),
    "sec": ("Security", "Securitate"),
    "pic": ("Change Picture…", "Schimbă poza…"),
    "staff": ("Line Inc. staff", "Echipa Line Inc."),
    "staff.p": ("This account belongs to a verified member of the Line Inc. team.", "Contul aparține unui membru verificat al echipei Line Inc."),
    "pic.h": ("Profile picture", "Poza de profil"),
    "pic.p": ("Shown on lineinc.ro, Line Community, LineBrowser and every LineOS computer you sign in to.",
              "Apare pe lineinc.ro, pe Line Community, în LineBrowser și pe fiecare calculator LineOS în care te conectezi."),
    "pic.lineos": ("LineOS pictures", "Poze LineOS"),
    "pic.file": ("Choose from Folder…", "Alege din folder…"),
    "pic.remove": ("Remove Picture", "Scoate poza"),
    "pic.face": ("Also use it as the picture of this computer's user", "Folosește-o și ca poză a utilizatorului de pe acest calculator"),
    "pic.close": ("Done", "Gata"),
    "pic.images": ("Pictures", "Imagini"),
    "help": ("Help", "Ajutor"),
    "help.support": ("Line Support", "Line Support"),
    "help.support.p": ("Guides and every LINE error code", "Ghiduri și toate codurile de eroare LINE"),
    "help.community": ("Line Community", "Line Community"),
    "help.community.p": ("Ask other people and the Line Inc. team", "Întreabă alți utilizatori și echipa Line Inc."),
    "e.wrong_code": ("The code is not right. Check the time on your computer and phone, then try a new code.",
                     "Codul nu este corect. Verifică ora pe calculator și pe telefon, apoi încearcă un cod nou."),
    "e.ticket_expired": ("That took too long. Sign in again.", "A durat prea mult. Conectează-te din nou."),
    "e.bad_image": ("That file is not a picture Line can use. Use JPG, PNG or WebP.", "Fișierul nu e o poză pe care Line o poate folosi. Folosește JPG, PNG sau WebP."),
    "e.too_large": ("The picture is too big (more than 8 MB).", "Poza este prea mare (peste 8 MB)."),
    "e.other": ("Something went wrong. Try again, or write to contact@lineinc.ro.", "Ceva nu a mers. Încearcă din nou sau scrie la contact@lineinc.ro."),
}


def t(key, **kw):
    v = T.get(key, (key, key))[1 if RO else 0]
    return v.format(**kw) if kw else v


def err(e):
    code = getattr(e, "code", "other")
    return t("e." + code) if "e." + code in T else t("e.other")


def ago(ts):
    s = max(0, time.time() - ts)
    if s < 120:
        return t("now")
    if s < 3600:
        return t("min", n=int(s // 60))
    if s < 86400:
        return t("hours", n=int(s // 3600))
    if s < 2 * 86400:
        return t("day")
    if s < 30 * 86400:
        return t("days", n=int(s // 86400))
    return time.strftime("%d.%m.%Y", time.localtime(ts))


def background(work, done):
    """Runs work() in a thread, then done(result, error) in the GTK thread."""
    def run():
        try:
            r, e = work(), None
        except Exception as ex:  # noqa: BLE001 - shown to the user
            r, e = None, ex
        GLib.idle_add(lambda: done(r, e) and False)
    threading.Thread(target=run, daemon=True).start()


CSS = b"""
.la-title { font-size: 20pt; font-weight: 800; }
.la-staff { font-weight: 700; color: #04120a; background: #39c653; border-radius: 999px; padding: 2px 10px; }
.la-sub { opacity: .72; }
.la-small { font-size: 9pt; opacity: .7; }
.la-error { color: #e05252; }
.la-ok { color: #2fa84a; }
.la-tag { font-size: 8pt; font-weight: 700; color: #04120a; background: #39c653; border-radius: 999px; padding: 1px 8px; }
.la-section { font-weight: 800; font-size: 12pt; }
.la-banner { background: alpha(#39c653, .14); border-radius: 10px; padding: 10px 12px; }
list.la-list { border-radius: 12px; border: 1px solid alpha(currentColor, .16); }
list.la-list row { padding: 10px 12px; }
.la-otp { font-family: monospace; font-size: 18pt; letter-spacing: 4px; }
button.suggested-action { background-image: none; background-color: #39c653; color: #04120a; border-color: #2fa84a; }
"""


def load_pixbuf(path):
    """A picture as a pixbuf. WebP needs webp-pixbuf-loader; without it (Alpine)
    Pillow reads the picture instead."""
    from gi.repository import GdkPixbuf
    try:
        return GdkPixbuf.Pixbuf.new_from_file(path)
    except GLib.Error:
        import io
        from PIL import Image  # py3-pillow / python-pillow
        buf = io.BytesIO()
        Image.open(path).convert("RGBA").save(buf, "PNG")
        loader = GdkPixbuf.PixbufLoader.new_with_type("png")
        loader.write(buf.getvalue())
        loader.close()
        return loader.get_pixbuf()


def round_pixbuf(path, size):
    try:
        from gi.repository import GdkPixbuf
        pb = load_pixbuf(path)
        side = min(pb.get_width(), pb.get_height())
        pb = pb.new_subpixbuf((pb.get_width() - side) // 2, (pb.get_height() - side) // 2, side, side)
        return pb.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR)
    except Exception:  # noqa: BLE001 - unreadable picture: initials instead
        return None


def avatar(name, email, size=72, picture=None):
    letter = ((name or email or "?").strip()[:1] or "?").upper()
    area = Gtk.DrawingArea()
    area.set_size_request(size, size)
    pb = round_pixbuf(picture, size) if picture else None

    def draw(_w, cr):
        cr.arc(size / 2, size / 2, size / 2, 0, 6.2832)
        if pb is not None:
            Gdk.cairo_set_source_pixbuf(cr, pb, 0, 0)
            cr.fill()
            return
        cr.set_source_rgb(0.224, 0.776, 0.325)
        cr.fill()
        cr.set_source_rgb(0.016, 0.071, 0.039)
        cr.select_font_face("Sans", 0, 1)
        cr.set_font_size(size * 0.46)
        ext = cr.text_extents(letter)
        cr.move_to(size / 2 - ext.width / 2 - ext.x_bearing, size / 2 - ext.height / 2 - ext.y_bearing)
        cr.show_text(letter)
    area.connect("draw", draw)
    return area


def staff_mark(size=16):
    """The Line staff check: a green rosette with a white tick (same drawing as the web)."""
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    cr = cairo.Context(surf)
    cr.scale(size / 16.0, size / 16.0)
    pts = [(8, 0), (9.9, 1.4), (12.2, 1.2), (13, 3.4), (15, 4.6), (14.4, 6.9), (15.3, 9), (13.6, 10.6), (13.3, 12.9),
           (11, 13.3), (9.5, 15.1), (8, 14.8), (5.9, 15.7), (4.4, 13.9), (2.1, 13.5), (1.8, 11.2), (0.1, 9.6), (1, 7.5),
           (0.4, 5.2), (2.4, 4), (3.2, 1.8), (5.5, 2)]
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()
    cr.set_source_rgb(0x1a / 255, 0x8f / 255, 0x3a / 255)
    cr.fill()
    cr.move_to(4.8, 8.2)
    cr.line_to(6.9, 10.3)
    cr.line_to(11.2, 5.9)
    cr.set_source_rgb(1, 1, 1)
    cr.set_line_width(1.7)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()
    return Gdk.pixbuf_get_from_surface(surf, 0, 0, size, size)


def label(text, cls=None, wrap=True, xalign=0, selectable=False):
    lb = Gtk.Label(label=text, xalign=xalign)
    lb.set_line_wrap(wrap)
    if wrap:
        lb.set_max_width_chars(48)
    lb.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    lb.set_selectable(selectable)
    if cls:
        for c in cls.split():
            lb.get_style_context().add_class(c)
    return lb


ICON_FILE = "/usr/share/icons/hicolor/scalable/apps/line-account.svg"


def app_icon(size):
    if Gtk.IconTheme.get_default().has_icon("line-account"):
        img = Gtk.Image.new_from_icon_name("line-account", Gtk.IconSize.DIALOG)
        img.set_pixel_size(size)
        return img
    try:
        from gi.repository import GdkPixbuf
        return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(ICON_FILE, size, size))
    except Exception:  # noqa: BLE001 - no picture is better than no window
        return Gtk.Box()


def field(caption, widget):
    """A caption above an entry (the placeholder alone disappears while typing)."""
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    box.pack_start(label(caption, "la-small", wrap=False), False, False, 0)
    box.pack_start(widget, False, False, 0)
    return box


def entry(placeholder, password=False, purpose=None):
    e = Gtk.Entry(placeholder_text=placeholder)
    e.set_activates_default(True)
    if password:
        e.set_visibility(False)
        e.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        e.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, "view-reveal-symbolic")
        e.connect("icon-press", lambda w, *_: w.set_visibility(not w.get_visibility()))
    if purpose:
        e.set_input_purpose(purpose)
    return e


def set_face_icon(path):
    """The picture of this computer's user (Plasma and XFCE read ~/.face.icon)."""
    home = os.path.expanduser("~")
    targets = [os.path.join(home, ".face.icon"), os.path.join(home, ".face")]
    try:
        if not path:
            for f in targets:
                if os.path.lexists(f):
                    os.remove(f)
            return
        pb = round_pixbuf(path, 256)
        if pb is None:
            return
        pb.savev(targets[0], "png", [], [])
        if os.path.lexists(targets[1]):
            os.remove(targets[1])
        os.symlink(".face.icon", targets[1])
    except (OSError, GLib.Error):
        pass


class AccountView(Gtk.Box):
    """Everything about the Line account: in the Line Account window and in
    the Settings app (LineOS Settings shows it as its first page)."""

    def __init__(self, report_code=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.pack_start(self.stack, True, True, 0)
        self.on_change = None  # called with the account (or None) after sign-in, sign-out, a new picture
        self.notice = None
        self.report_code = report_code
        self.account = la.load()
        self.show_account() if self.account else self.show_signin()

    # ------------------------------------------------------------ pages
    def page(self, name, child, centered=True):
        old = self.stack.get_child_by_name(name)
        if old:
            self.stack.remove(old)
        scroller = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        clamp = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=28)
        clamp.set_halign(Gtk.Align.CENTER)
        clamp.set_size_request(440 if centered else 560, -1)
        if centered:
            clamp.set_valign(Gtk.Align.CENTER)
        clamp.pack_start(child, False, False, 0)
        scroller.add(clamp)
        self.stack.add_named(scroller, name)
        scroller.show_all()
        self.stack.set_visible_child_name(name)

    def form_box(self, title, sub):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.pack_start(app_icon(72), False, False, 4)
        box.pack_start(label(title, "la-title", xalign=0.5), False, False, 0)
        box.pack_start(label(sub, "la-sub", xalign=0.5), False, False, 0)
        return box

    def show_signin(self, message=None, info=False):
        box = self.form_box(t("si.h"), t("si.p"))
        email = entry(t("email"), purpose=Gtk.InputPurpose.EMAIL)
        pw = entry(t("password"), password=True)
        status = label(message or "", "la-error" if message and not info else None, xalign=0.5)
        go = Gtk.Button(label=t("signin"), can_default=True)
        go.get_style_context().add_class("suggested-action")
        for w in (Gtk.Box(margin_top=8), field(t("email"), email), field(t("password"), pw), status, go):
            box.pack_start(w, False, False, 0)
        links = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER)
        create = Gtk.LinkButton(uri="", label=t("create.link"))
        create.connect("activate-link", lambda *_: self.show_signup() or True)
        forgot = Gtk.LinkButton(uri=la.server() + "/login.html#forgot", label=t("forgot"))
        links.pack_start(create, False, False, 0)
        links.pack_start(forgot, False, False, 0)
        box.pack_start(links, False, False, 0)
        box.pack_start(label(t("privacy"), "la-small", xalign=0.5), False, False, 8)

        def submit(*_):
            if not email.get_text().strip() or not pw.get_text():
                return
            self.busy([email, pw, go], True)
            status.set_text("")
            background(lambda: la.sign_in(email.get_text().strip(), pw.get_text()),
                       lambda r, e: self.after_signin(r, e, status, [email, pw, go]))
        go.connect("clicked", submit)
        pw.connect("activate", submit)
        self.page("signin", box)
        go.grab_default()
        email.grab_focus()

    def show_signup(self):
        box = self.form_box(t("su.h"), t("su.p"))
        name = entry(t("name"))
        email = entry(t("email"), purpose=Gtk.InputPurpose.EMAIL)
        pw = entry(t("newpass"), password=True)
        agree = Gtk.CheckButton(label=t("agree"))
        terms = Gtk.LinkButton(uri=la.server() + "/privacy.html", label=t("read"), halign=Gtk.Align.START)
        status = label("", "la-error", xalign=0.5)
        go = Gtk.Button(label=t("create"), sensitive=False)
        go.get_style_context().add_class("suggested-action")
        agree.connect("toggled", lambda w: go.set_sensitive(w.get_active()))
        back = Gtk.Button(label=t("back"), relief=Gtk.ReliefStyle.NONE)
        back.connect("clicked", lambda *_: self.show_signin())
        for w in (Gtk.Box(margin_top=8), field(t("name"), name), field(t("email"), email), field(t("newpass"), pw),
                  agree, terms, status, go, back):
            box.pack_start(w, False, False, 0)

        def submit(*_):
            self.busy([name, email, pw, go], True)
            status.set_text("")
            background(lambda: la.create_account(name.get_text().strip(), email.get_text().strip(), pw.get_text(), "ro" if RO else "en"),
                       lambda r, e: self.after_signin(r, e, status, [name, email, pw, go]))
        go.connect("clicked", submit)
        self.page("signup", box)
        name.grab_focus()

    def busy(self, widgets, on):
        for w in widgets:
            w.set_sensitive(not on)
        top = self.get_toplevel()
        top.get_window() and top.get_window().set_cursor(
            Gdk.Cursor.new_from_name(top.get_display(), "progress") if on else None)

    def after_signin(self, account, error, status, widgets):
        self.busy(widgets, False)
        if error:
            status.get_style_context().add_class("la-error")
            status.set_text(err(error))
            return
        if account.get("ticket") and not account.get("token"):
            return self.show_code(account["ticket"])
        if account.get("verify"):
            # created: the email has to be confirmed before signing in
            return self.show_signin(t("check_email").replace("{e}", account.get("email", "")), info=True)
        self.account = account
        self.show_account()
        self.changed()

    def changed(self):
        if self.on_change:
            self.on_change(self.account)

    def show_code(self, ticket):
        box = self.form_box(t("tf.h"), t("tf.p"))
        code = entry("123456")
        code.set_input_purpose(Gtk.InputPurpose.DIGITS)
        code.set_max_length(11)
        code.get_style_context().add_class("la-otp")
        status = label("", "la-error", xalign=0.5)
        go = Gtk.Button(label=t("tf.go"), can_default=True)
        go.get_style_context().add_class("suggested-action")
        back = Gtk.Button(label=t("back"), relief=Gtk.ReliefStyle.NONE)
        back.connect("clicked", lambda *_: self.show_signin())
        for w in (Gtk.Box(margin_top=8), field(t("tf.code"), code), status, go,
                  label(t("tf.lost"), "la-small", xalign=0.5), back):
            box.pack_start(w, False, False, 0)

        def done(r, e):
            if e and getattr(e, "code", "") == "ticket_expired":
                return self.show_signin(err(e))
            self.after_signin(r, e, status, [code, go])

        def submit(*_):
            if not code.get_text().strip():
                return
            self.busy([code, go], True)
            status.set_text("")
            background(lambda: la.sign_in_code(ticket, code.get_text()), done)
        go.connect("clicked", submit)
        code.connect("activate", submit)
        self.page("code", box)
        code.grab_focus()

    # ------------------------------------------------------------ signed in
    def show_account(self):
        a = self.account
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        head = Gtk.Box(spacing=18)
        self.head_pic = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.head_pic.pack_start(avatar(a.get("name"), a.get("email"), 84, la.avatar_file(a) if a.get("avatar") else None), False, False, 0)
        pic = Gtk.Button(label=t("pic"), relief=Gtk.ReliefStyle.NONE)
        pic.get_style_context().add_class("la-small")
        pic.connect("clicked", lambda *_: self.picture_dialog())
        self.head_pic.pack_start(pic, False, False, 0)
        head.pack_start(self.head_pic, False, False, 0)
        who = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        name = Gtk.Box(spacing=8)
        name.pack_start(label(a.get("name") or a.get("email", ""), "la-title"), False, False, 0)
        self.staff_check = Gtk.Image.new_from_pixbuf(staff_mark(24))
        self.staff_check.set_tooltip_text(t("staff.p"))
        self.staff_check.set_no_show_all(True)
        name.pack_start(self.staff_check, False, False, 0)
        who.pack_start(name, False, False, 0)
        self.staff_row = Gtk.Box(spacing=6)
        self.staff_row.set_no_show_all(True)
        who.pack_start(self.staff_row, False, False, 0)
        self.fill_staff(a)
        who.pack_start(label(a.get("email", ""), "la-sub"), False, False, 0)
        if a.get("created"):
            who.pack_start(label(t("since", d=time.strftime("%d.%m.%Y", time.localtime(a["created"]))), "la-small"), False, False, 0)
        head.pack_start(who, True, True, 0)
        box.pack_start(head, False, False, 0)

        self.banner = label("", "la-banner")
        self.banner.set_no_show_all(True)
        box.pack_start(self.banner, False, False, 0)

        box.pack_start(label(t("devices"), "la-section"), False, False, 10)
        box.pack_start(label(t("devices.p"), "la-sub"), False, False, 0)
        self.devices = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.devices.get_style_context().add_class("la-list")
        box.pack_start(self.devices, False, False, 0)

        box.pack_start(label(t("support"), "la-section"), False, False, 10)
        report = Gtk.Button(label=t("report"), halign=Gtk.Align.START)
        report.connect("clicked", lambda *_: self.report_dialog())
        box.pack_start(report, False, False, 0)
        self.tickets = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.tickets.get_style_context().add_class("la-list")
        self.tickets.set_no_show_all(True)
        box.pack_start(self.tickets, False, False, 0)

        box.pack_start(label(t("sec"), "la-section"), False, False, 10)
        sec = Gtk.Box(spacing=12)
        self.sec_text = label(t("tf.on") if a.get("twofa") else t("tf.off"), "la-sub")
        sec.pack_start(self.sec_text, True, True, 0)
        sbtn = Gtk.Button(label=t("tf.manage") if a.get("twofa") else t("tf.setup"), valign=Gtk.Align.CENTER)
        sbtn.connect("clicked", lambda *_: webbrowser.open(la.server() + "/account.html#security"))
        sec.pack_end(sbtn, False, False, 0)
        box.pack_start(sec, False, False, 0)

        box.pack_start(label(t("help"), "la-section"), False, False, 10)
        helps = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        helps.get_style_context().add_class("la-list")
        for key, url, icon in (("help.support", "https://support.lineinc.ro/", "help-browser-symbolic"),
                               ("help.community", "https://community.lineinc.ro/", "system-users-symbolic")):
            row = Gtk.Box(spacing=12)
            row.pack_start(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DND), False, False, 0)
            txt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            txt.pack_start(label(t(key), wrap=False), False, False, 0)
            txt.pack_start(label(t(key + ".p"), "la-small"), False, False, 0)
            row.pack_start(txt, True, True, 0)
            go = Gtk.Button.new_from_icon_name("go-next-symbolic", Gtk.IconSize.BUTTON)
            go.set_valign(Gtk.Align.CENTER)
            go.connect("clicked", lambda _b, u=url: webbrowser.open(u))
            row.pack_end(go, False, False, 0)
            helps.add(row)
        box.pack_start(helps, False, False, 0)

        bottom = Gtk.Box(spacing=8, margin_top=18)
        manage = Gtk.Button(label=t("manage"))
        manage.connect("clicked", lambda *_: webbrowser.open(la.server() + "/account.html"))
        out = Gtk.Button(label=t("signout"))
        out.get_style_context().add_class("destructive-action")
        out.connect("clicked", lambda *_: self.sign_out())
        bottom.pack_start(manage, False, False, 0)
        bottom.pack_end(out, False, False, 0)
        box.pack_start(bottom, False, False, 0)
        if self.notice:
            self.set_banner(self.notice)
            self.notice = None
        self.page("account", box, centered=False)
        self.load()
        if self.report_code is not None:
            code, self.report_code = self.report_code, None
            GLib.idle_add(lambda: self.report_dialog(code) and False)

    def set_banner(self, text):
        self.banner.set_text(text)
        self.banner.set_visible(bool(text))

    def load(self, keep_banner=False):
        def work():
            me = la.refresh()
            return me, la.call("GET", "sessions")["sessions"], la.call("GET", "tickets")["tickets"]

        def done(r, e):
            if e:
                if getattr(e, "status", 0) == 401:
                    self.account = None
                    self.show_signin(t("removed"))
                elif getattr(e, "code", "") == "offline":
                    self.set_banner(t("offline"))
                else:
                    self.set_banner(err(e))
                return
            me, sessions, tickets = r
            old_pic = (self.account or {}).get("avatar")
            self.account = me
            self.sec_text.set_text(t("tf.on") if me.get("twofa") else t("tf.off"))
            self.fill_staff(me)
            if me.get("avatar") != old_pic:
                self.refresh_picture()
            if not keep_banner:
                self.set_banner("")
            self.fill_devices(sessions)
            self.fill_tickets(tickets)
        background(work, done)

    def fill_staff(self, a):
        """The green check of Line Inc. staff, as on Line Community and lineinc.ro
        (given when a staff member links their Line account in dashboard.lineinc.ro)."""
        for c in self.staff_row.get_children():
            self.staff_row.remove(c)
        staff = bool((a or {}).get("staff"))
        self.staff_check.set_visible(staff)
        self.staff_row.set_visible(staff)
        if not staff:
            return
        self.staff_row.pack_start(label(a.get("staff_title") or t("staff"), "la-staff", wrap=False), False, False, 0)
        self.staff_row.set_tooltip_text(t("staff.p"))
        for c in self.staff_row.get_children():
            c.show()

    def fill_devices(self, sessions):
        for c in self.devices.get_children():
            self.devices.remove(c)
        icons = {"web": "web-browser-symbolic", "device": "web-browser-symbolic",
                 "community": "system-users-symbolic", "dashboard": "web-browser-symbolic",
                 "lineos": "computer-symbolic", "lineos-lite": "computer-symbolic"}
        for s in sessions:
            kind = t("k." + s["kind"]) if "k." + s["kind"] in T else t("k.web")
            row = Gtk.Box(spacing=12)
            row.pack_start(Gtk.Image.new_from_icon_name(icons.get(s["kind"], "computer-symbolic"), Gtk.IconSize.DND), False, False, 0)
            text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            top = Gtk.Box(spacing=8)
            top.pack_start(label(s["label"] or kind, wrap=False), False, False, 0)
            if s.get("current"):
                top.pack_start(label(t("this"), "la-tag", wrap=False), False, False, 0)
            text.pack_start(top, False, False, 0)
            text.pack_start(label(f'{kind} · {t("used", w=ago(s["last_seen"]))}', "la-small"), False, False, 0)
            row.pack_start(text, True, True, 0)
            if not s.get("current"):
                b = Gtk.Button(label=t("out"), valign=Gtk.Align.CENTER)
                b.connect("clicked", lambda _b, s=s: self.sign_out_device(s))
                row.pack_end(b, False, False, 0)
            self.devices.add(row)
        self.devices.show_all()

    def fill_tickets(self, tickets):
        for c in self.tickets.get_children():
            self.tickets.remove(c)
        if not tickets:
            self.tickets.hide()
            return
        for tk in tickets[:6]:
            row = Gtk.Box(spacing=12)
            text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            text.pack_start(label(tk["subject"], wrap=False), False, False, 0)
            extra = f' · {tk["crash_code"]}' if tk.get("crash_code") else ""
            text.pack_start(label(f'#{tk["id"]}{extra} · {t("st." + tk["status"])} · {ago(tk["updated"])}', "la-small"), False, False, 0)
            row.pack_start(text, True, True, 0)
            b = Gtk.Button.new_from_icon_name("go-next-symbolic", Gtk.IconSize.BUTTON)
            b.set_valign(Gtk.Align.CENTER)
            b.set_tooltip_text(t("manage"))
            b.connect("clicked", lambda _b, i=tk["id"]: webbrowser.open(f"{la.server()}/account.html#ticket-{i}"))
            row.pack_end(b, False, False, 0)
            self.tickets.add(row)
        self.tickets.set_no_show_all(False)
        self.tickets.show_all()

    def confirm(self, question, detail, action):
        d = Gtk.MessageDialog(transient_for=self.get_toplevel(), modal=True, message_type=Gtk.MessageType.QUESTION,
                              buttons=Gtk.ButtonsType.NONE, text=question)
        d.format_secondary_text(detail)
        d.add_button(t("rp.cancel"), Gtk.ResponseType.CANCEL)
        ok = d.add_button(action, Gtk.ResponseType.OK)
        ok.get_style_context().add_class("destructive-action")
        r = d.run()
        d.destroy()
        return r == Gtk.ResponseType.OK

    def sign_out_device(self, s):
        if not self.confirm(t("out.q", label=s["label"]), t("out.p"), t("out")):
            return
        background(lambda: la.call("DELETE", "sessions/" + s["id"]), lambda r, e: self.set_banner(err(e)) if e else self.load())

    def sign_out(self):
        if not self.confirm(t("signout.q"), "", t("out")):
            return
        background(la.sign_out, lambda r, e: self.after_signout())

    def after_signout(self):
        self.account = None
        self.show_signin()
        self.changed()

    # ------------------------------------------------------------ picture
    def refresh_picture(self):
        a = self.account or {}
        kids = self.head_pic.get_children()
        if kids:
            self.head_pic.remove(kids[0])

        def work():
            return la.avatar_file(a) if a.get("avatar") else None

        def done(path, _e):
            pic = avatar(a.get("name"), a.get("email"), 84, path)
            self.head_pic.pack_start(pic, False, False, 0)
            self.head_pic.reorder_child(pic, 0)
            pic.show()
            self.changed()
        background(work, done)

    def picture_dialog(self):
        d = Gtk.Dialog(title=t("pic.h"), transient_for=self.get_toplevel(), modal=True)
        d.set_default_size(460, -1)
        area = d.get_content_area()
        area.set_spacing(10)
        area.set_border_width(16)
        area.pack_start(label(t("pic.p"), "la-sub"), False, False, 0)
        area.pack_start(label(t("pic.lineos"), "la-section"), False, False, 4)
        grid = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=6, column_spacing=8, row_spacing=8)
        status = label("", "la-error")
        face = Gtk.CheckButton(label=t("pic.face"), active=True)

        def apply(work, local_file):
            for w in (grid, face):
                w.set_sensitive(False)

            def done(r, e):
                for w in (grid, face):
                    w.set_sensitive(True)
                if e:
                    status.set_text(err(e))
                    return
                if self.account is not None:
                    self.account["avatar"] = r.get("avatar", "")
                if face.get_active():
                    set_face_icon(local_file)
                self.refresh_picture()
                d.destroy()
            background(work, done)

        for name in la.PRESETS:
            f = la.preset_file(name)
            if not f:
                continue
            b = Gtk.Button(relief=Gtk.ReliefStyle.NONE, tooltip_text=name.capitalize())
            b.add(avatar(name, "", 56, f))
            b.connect("clicked", lambda _b, n=name, f=f: apply(lambda: la.set_avatar_preset(n), f))
            grid.add(b)
        area.pack_start(grid, False, False, 0)

        def choose(*_):
            fc = Gtk.FileChooserNative(title=t("pic.file"), transient_for=d, action=Gtk.FileChooserAction.OPEN)
            flt = Gtk.FileFilter()
            flt.set_name(t("pic.images"))
            for m in ("image/jpeg", "image/png", "image/webp", "image/gif"):
                flt.add_mime_type(m)
            fc.add_filter(flt)
            pics = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
            if pics and os.path.isdir(pics):
                fc.set_current_folder(pics)
            if fc.run() == Gtk.ResponseType.ACCEPT:
                path = fc.get_filename()
                apply(lambda: la.set_avatar_file(path), path)
        row = Gtk.Box(spacing=8)
        pick = Gtk.Button(label=t("pic.file"))
        pick.connect("clicked", choose)
        rm = Gtk.Button(label=t("pic.remove"), relief=Gtk.ReliefStyle.NONE)
        rm.connect("clicked", lambda *_: apply(la.remove_avatar, None))
        row.pack_start(pick, False, False, 0)
        row.pack_start(rm, False, False, 0)
        area.pack_start(row, False, False, 0)
        area.pack_start(face, False, False, 0)
        area.pack_start(status, False, False, 0)
        d.add_button(t("pic.close"), Gtk.ResponseType.CLOSE)
        d.connect("response", lambda *_: d.destroy())
        d.show_all()

    # ------------------------------------------------------------ report a problem
    def report_dialog(self, code=None):
        d = Gtk.Dialog(title=t("rp.title"), transient_for=self.get_toplevel(), modal=True)
        d.set_default_size(520, -1)
        area = d.get_content_area()
        area.set_spacing(8)
        area.set_border_width(16)
        products = ["lineos-lite" if la.device_kind() == "lineos-lite" else "lineos",
                    "linebrowser", "linecamera", "website", "other"]
        product = Gtk.ComboBoxText()
        for p in products:
            product.append(p, t("p." + p))
        product.set_active(0)
        reports = la.recent_crash_reports()
        crash = Gtk.ComboBoxText()
        crash.append("", t("rp.nocode"))
        for r in reports:
            crash.append(r["txt"], f'{r["code"]}  {r["title"]}  ({r["time"]})')
        crash.set_active(0)
        if code:
            for i, r in enumerate(reports):
                if r["code"] == code:
                    crash.set_active(i + 1)
                    break
        attach = Gtk.CheckButton(label=t("rp.attach"), active=True)
        subject = entry(t("rp.subject"))
        msg = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=8, left_margin=8, right_margin=8, bottom_margin=8)
        msg_frame = Gtk.ScrolledWindow(min_content_height=150)
        msg_frame.add(msg)
        msg_frame.set_shadow_type(Gtk.ShadowType.IN)
        status = label("", "la-error")

        def on_crash(*_):
            active = crash.get_active()
            attach.set_visible(active > 0)
            if active > 0 and not subject.get_text().strip():
                r = reports[active - 1]
                subject.set_text(f'{r["code"]}: {r["title"]}'[:120])
        crash.connect("changed", on_crash)
        for caption, w in ((t("rp.product"), product), (t("rp.code"), crash), (None, attach),
                           (t("rp.subject"), subject), (t("rp.msg"), msg_frame), (None, status)):
            if caption:
                area.pack_start(label(caption, "la-small", wrap=False), False, False, 0)
            area.pack_start(w, w is msg_frame, w is msg_frame, 0)
        d.add_button(t("rp.cancel"), Gtk.ResponseType.CANCEL)
        send = d.add_button(t("rp.send"), Gtk.ResponseType.OK)
        send.get_style_context().add_class("suggested-action")
        area.show_all()
        on_crash()

        def respond(dialog, resp):
            if resp != Gtk.ResponseType.OK:
                dialog.destroy()
                return
            buf = msg.get_buffer()
            text = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False).strip()
            active = crash.get_active()
            crash_code = reports[active - 1]["code"] if active > 0 else ""
            if active > 0 and attach.get_active():
                try:
                    with open(reports[active - 1]["txt"]) as f:
                        text += "\n\n--- LineOS crash report ---\n" + f.read()[:6000]
                except OSError:
                    pass
            data = {"product": product.get_active_id(), "subject": subject.get_text().strip(),
                    "crash_code": crash_code, "body": text}
            send.set_sensitive(False)
            status.set_text("")

            def done(r, e):
                send.set_sensitive(True)
                if e:
                    status.set_text(err(e))
                    return
                dialog.destroy()
                self.set_banner(t("rp.done", id=r["id"]))
                self.load(keep_banner=True)
            background(lambda: la.call("POST", "tickets", data), done)
        d.connect("response", respond)
        d.show()


