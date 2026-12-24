#!/usr/bin/env bash
#
# Builds the LineOS packages and the [lineos] pacman repository.
# Runs inside an archlinux:base-devel container (GitHub Actions), as root.
#   $1 = repository checkout (full git history), $2 = output folder (the website)
# Result: $2/x86_64/{lineos.db,lineos.files,*.pkg.tar.zst} + $2/index.html, and
# the Education Edition repository [lineos-edu] (lineos-edu, veyon) with its own
# page: $2/edu/x86_64/ + $2/edu/index.html

set -euo pipefail
SRC="$1"
OUT="$2"

pacman -Syu --noconfirm --needed git >/dev/null
git config --global --add safe.directory '*'

# signing key (GitHub secret LINEOS_SIGNING_KEY): never publish unsigned packages.
# Either of the two LineOS keys in lineos-keyring (see KEYS.md): the main key,
# or the offline backup key if the main key is ever lost or leaked.
MAIN_FPR=6512D4EDF4720AE7D26B0BD8F4E7BD868B40FF28
BACKUP_FPR=9D420DD6E428C86CDC5C3016074118C010AD9BBA
[[ -n "${LINEOS_SIGNING_KEY:-}" ]] || { echo "ERROR: LINEOS_SIGNING_KEY secret is missing" >&2; exit 1; }

# makepkg refuses to run as root
useradd -m builder 2>/dev/null || true
export GNUPGHOME=/tmp/lineos-gnupg
rm -rf "$GNUPGHOME"; install -d -m 700 -o builder -g builder "$GNUPGHOME"
printf '%s\n' "$LINEOS_SIGNING_KEY" | sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --quiet --import
FPR=$(sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --with-colons --list-secret-keys \
      | awk -F: '/^fpr/{print $10; exit}')
[[ "$FPR" == "$MAIN_FPR" || "$FPR" == "$BACKUP_FPR" ]] \
    || { echo "ERROR: the key in LINEOS_SIGNING_KEY ($FPR) is not a LineOS key" >&2; exit 1; }
echo "==> signing key $FPR imported"
work=/tmp/lineos-build
rm -rf "$work"
cp -a "$SRC" "$work"
chown -R builder:builder "$work"

export LINEOS_PKGVER="$("$work/pkgbuilds/lineos-version")"
echo "==> LineOS package version: $LINEOS_PKGVER"

repo="$OUT/x86_64"
mkdir -p "$repo"
for p in lineos-keyring lineos-branding lineos-crash lineos-account lineos-settings lineos-welcome linebrowser; do
    echo "==> building $p"
    sudo -u builder env LINEOS_PKGVER="$LINEOS_PKGVER" PKGDEST="$work/out" \
        bash -c "cd '$work/pkgbuilds/$p' && makepkg -d -f --noconfirm"
done
cp "$work/out/"*.pkg.tar.zst "$repo/"
chown -R builder:builder "$OUT"

echo "==> signing the packages"
for f in "$repo/"*.pkg.tar.zst; do
    sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --yes --detach-sign --no-armor --local-user "$FPR" "$f"
done

echo "==> creating and signing the repository database"
sudo -u builder env GNUPGHOME="$GNUPGHOME" repo-add --sign --key "$FPR" "$repo/lineos.db.tar.gz" "$repo/"*.pkg.tar.zst
# GitHub Pages serves no symlinks: replace lineos.db / lineos.files (and
# their signatures) with copies
for db in lineos.db lineos.files; do
    rm -f "$repo/$db" "$repo/$db.sig"
    cp "$repo/$db.tar.gz" "$repo/$db"
    cp "$repo/$db.tar.gz.sig" "$repo/$db.sig"
done
rm -f "$repo/"*.old "$repo/"*.old.sig

echo "==> test: the packages install on today's Arch Linux (dependencies still exist)"
# trust the LineOS keys like an installed LineOS does (signatures are checked)
pacman-key --init >/dev/null 2>&1
pacman-key --add "$work/pkgbuilds/lineos-keyring/lineos.gpg" >/dev/null 2>&1
pacman-key --lsign-key "$MAIN_FPR" >/dev/null 2>&1
pacman-key --lsign-key "$BACKUP_FPR" >/dev/null 2>&1
pacman -Sy >/dev/null 2>&1
pacman -U --noconfirm --needed "$repo/"*.pkg.tar.zst >/tmp/lineos-install-test.log 2>&1 \
    || { tail -30 /tmp/lineos-install-test.log; echo "ERROR: the LineOS packages do not install" >&2; exit 1; }
python -m py_compile /usr/bin/line-crash /usr/bin/line-crash-screen /usr/lib/line-crash/linecrash.py \
    || { echo "ERROR: line-crash is broken" >&2; exit 1; }
python -m py_compile /usr/bin/lineos-app-names && /usr/bin/lineos-app-names \
    || { echo "ERROR: lineos-app-names is broken" >&2; exit 1; }
[[ "$(linebrowser --version 2>/dev/null)" == *LineBrowser* ]] || { echo "ERROR: Line Browser does not start" >&2; exit 1; }
python -m py_compile /usr/bin/line-account /usr/lib/line-account/lineaccount.py \
        /usr/bin/lineos-firstrun /usr/lib/line-account/setupui.py \
    || { echo "ERROR: line-account is broken" >&2; exit 1; }
for b in lineos-update lineos-update-notifier lineos-welcome lineos-branding; do
    bash -n "/usr/bin/$b" || { echo "ERROR: /usr/bin/$b is broken" >&2; exit 1; }
done
echo "==> install test OK"

# ---- Education Edition: [lineos-edu] -------------------------------------
edu="$OUT/edu/x86_64"
mkdir -p "$edu"
for p in lineos-edu veyon; do
    echo "==> building $p (Education Edition)"
    # build dependencies of the package, installed as root (makepkg -d then)
    (makedepends=(); depends=()
     source "$work/pkgbuilds/$p/PKGBUILD"
     deps=("${makedepends[@]}")
     if [[ $p == veyon ]]; then deps+=("${depends[@]}"); fi
     if [[ ${#deps[@]} -gt 0 ]]; then pacman -S --noconfirm --needed "${deps[@]}" >/dev/null; fi)
    sudo -u builder env LINEOS_PKGVER="$LINEOS_PKGVER" PKGDEST="$work/out-edu" \
        bash -c "cd '$work/pkgbuilds/$p' && makepkg -d -f --noconfirm"
done
cp "$work/out-edu/"*.pkg.tar.zst "$edu/"
chown -R builder:builder "$OUT"
for f in "$edu/"*.pkg.tar.zst; do
    sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --yes --detach-sign --no-armor --local-user "$FPR" "$f"
done
sudo -u builder env GNUPGHOME="$GNUPGHOME" repo-add --sign --key "$FPR" "$edu/lineos-edu.db.tar.gz" "$edu/"*.pkg.tar.zst
for db in lineos-edu.db lineos-edu.files; do
    rm -f "$edu/$db" "$edu/$db.sig"
    cp "$edu/$db.tar.gz" "$edu/$db"
    cp "$edu/$db.tar.gz.sig" "$edu/$db.sig"
done
rm -f "$edu/"*.old "$edu/"*.old.sig
echo "==> test: the Education packages install"
pacman -U --noconfirm --needed "$edu/"*.pkg.tar.zst >/tmp/lineos-edu-install-test.log 2>&1 \
    || { tail -30 /tmp/lineos-edu-install-test.log; echo "ERROR: the Education packages do not install" >&2; exit 1; }
for b in lineos-edu-apply lineos-edu-panel lineos-edu-shell; do
    python3 -m py_compile "/usr/bin/$b" || { echo "ERROR: /usr/bin/$b is broken" >&2; exit 1; }
done
command -v veyon-cli >/dev/null || { echo "ERROR: veyon is not installed" >&2; exit 1; }
echo "==> Education install test OK"

echo "==> verifying every signature"
for f in "$repo/"*.pkg.tar.zst "$repo/lineos.db" "$repo/lineos.files" \
         "$edu/"*.pkg.tar.zst "$edu/lineos-edu.db" "$edu/lineos-edu.files"; do
    sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --quiet --verify "$f.sig" "$f" 2>/dev/null \
        || { echo "ERROR: bad signature for ${f##*/}" >&2; exit 1; }
done
# the main public key, for "lineos-update" on systems that do not have it yet
# (from lineos-keyring, so it is published whichever key signs)
kh=$(mktemp -d)
gpg --homedir "$kh" --batch --quiet --import "$work/pkgbuilds/lineos-keyring/lineos.gpg"
gpg --homedir "$kh" --batch --armor --export "$MAIN_FPR" > "$OUT/lineos.asc"
gpg --homedir "$kh" --batch --armor --export "$BACKUP_FPR" > "$OUT/lineos-backup.asc"
rm -rf "$kh"

# Rich download page from site/index.html, with the latest build stamped in.
python3 - "$work/site/index.html" "$OUT/index.html" "$(date -u '+%Y-%m-%d %H:%M UTC')" "$LINEOS_PKGVER" << 'PY'
import sys
src, dst, built, ver = sys.argv[1:5]
t = open(src).read()
open(dst, "w").write(t.replace("@BUILT@", built).replace("@BUILT_VERSION@", ver))
PY
# Copy every other file from site/ (logo.png and the like) alongside index.html.
for f in "$work/site/"*; do
    [ -f "$f" ] && [ "${f##*/}" != "index.html" ] && cp "$f" "$OUT/"
done
# Also list every package at /x86_64/, for people who look there directly.
cat > "$repo/index.html" << HTML
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>LineOS packages &mdash; x86_64</title></head>
<body style="font-family:sans-serif;max-width:46em;margin:3em auto;padding:0 1em">
<h1>LineOS packages (x86_64)</h1>
<p>Version <b>$LINEOS_PKGVER</b>, built $(date -u '+%Y-%m-%d %H:%M UTC'). <a href="../">&larr; back to the LineOS page</a></p>
<ul>
$(cd "$repo" && for f in *.pkg.tar.zst; do echo "<li><a href=\"$f\">$f</a></li>"; done)
</ul>
</body></html>
HTML
# the Education Edition page (edu/site/index.html, its own update page)
pkgs=$(cd "$edu" && for f in *.pkg.tar.zst; do
    n=${f%-*-*.pkg.tar.zst}; v=${f#"$n"-}; v=${v%-*.pkg.tar.zst}
    echo "<tr><td>$n</td><td>$v</td><td><a href=\"x86_64/$f\">download</a></td></tr>"; done)
python3 - "$work/edu/site/index.html" "$OUT/edu/index.html" "$(date -u '+%Y-%m-%d %H:%M UTC')" "$pkgs" << 'PY'
import sys
src, dst, built, rows = sys.argv[1:5]
t = open(src).read()
table = "<table><tr><th>Package</th><th>Version</th><th></th></tr>\n" + rows + "\n</table>"
open(dst, "w").write(t.replace("@BUILT@", built).replace("@PACKAGES@", table))
PY
mkdir -p "$OUT/screenshots"
cp "$work/docs/screenshots/edu/"panel-*.png "$OUT/screenshots/" 2>/dev/null || true
for f in "$OUT/screenshots/"panel-*.png; do [ -e "$f" ] && mv "$f" "$OUT/screenshots/edu-${f##*/}"; done
ls -l "$repo" "$edu"
