#!/usr/bin/env bash
#
# Builds the LineOS packages and the [lineos] pacman repository.
# Runs inside an archlinux:base-devel container (GitHub Actions), as root.
#   $1 = repository checkout (full git history), $2 = output folder (the website)
# Result: $2/x86_64/{lineos.db,lineos.files,*.pkg.tar.zst} + $2/index.html

set -euo pipefail
SRC="$1"
OUT="$2"

pacman -Syu --noconfirm --needed git >/dev/null
git config --global --add safe.directory '*'

# makepkg refuses to run as root
useradd -m builder 2>/dev/null || true
work=/tmp/lineos-build
rm -rf "$work"
cp -a "$SRC" "$work"
chown -R builder:builder "$work"

export LINEOS_PKGVER="$("$work/pkgbuilds/lineos-version")"
echo "==> LineOS package version: $LINEOS_PKGVER"

repo="$OUT/x86_64"
mkdir -p "$repo"
for p in lineos-branding lineos-welcome; do
    echo "==> building $p"
    sudo -u builder env LINEOS_PKGVER="$LINEOS_PKGVER" PKGDEST="$work/out" \
        bash -c "cd '$work/pkgbuilds/$p' && makepkg -d -f --noconfirm"
done
cp "$work/out/"*.pkg.tar.zst "$repo/"

echo "==> creating the repository database"
repo-add "$repo/lineos.db.tar.gz" "$repo/"*.pkg.tar.zst
# GitHub Pages serves no symlinks: replace lineos.db / lineos.files with copies
for db in lineos.db lineos.files; do
    rm -f "$repo/$db"
    cp "$repo/$db.tar.gz" "$repo/$db"
done
rm -f "$repo/"*.old

cat > "$OUT/index.html" << HTML
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>LineOS package repository</title></head>
<body style="font-family:sans-serif;max-width:46em;margin:3em auto;padding:0 1em">
<h1>LineOS package repository</h1>
<p>Updates for LineOS by Line Inc. &ndash; <a href="https://lineinc.ro">lineinc.ro</a></p>
<p>Version <b>$LINEOS_PKGVER</b>, built $(date -u '+%Y-%m-%d %H:%M UTC').</p>
<p>Already part of LineOS. To update: <code>lineos-update</code> or <code>sudo pacman -Syu</code></p>
<pre>[lineos]
SigLevel = Optional TrustAll
Server = https://line-incorporated.github.io/lineiso/\$arch</pre>
<ul>
$(cd "$repo" && for f in *.pkg.tar.zst; do echo "<li><a href=\"x86_64/$f\">$f</a></li>"; done)
</ul>
</body></html>
HTML
ls -l "$repo"
