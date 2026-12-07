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

# signing key (GitHub secret LINEOS_SIGNING_KEY): never publish unsigned packages
FPR=6512D4EDF4720AE7D26B0BD8F4E7BD868B40FF28
[[ -n "${LINEOS_SIGNING_KEY:-}" ]] || { echo "ERROR: LINEOS_SIGNING_KEY secret is missing" >&2; exit 1; }

# makepkg refuses to run as root
useradd -m builder 2>/dev/null || true
export GNUPGHOME=/tmp/lineos-gnupg
rm -rf "$GNUPGHOME"; install -d -m 700 -o builder -g builder "$GNUPGHOME"
printf '%s\n' "$LINEOS_SIGNING_KEY" | sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --quiet --import
sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --list-secret-keys "$FPR" >/dev/null \
    || { echo "ERROR: the signing key in LINEOS_SIGNING_KEY is not $FPR" >&2; exit 1; }
echo "==> signing key $FPR imported"
work=/tmp/lineos-build
rm -rf "$work"
cp -a "$SRC" "$work"
chown -R builder:builder "$work"

export LINEOS_PKGVER="$("$work/pkgbuilds/lineos-version")"
echo "==> LineOS package version: $LINEOS_PKGVER"

repo="$OUT/x86_64"
mkdir -p "$repo"
for p in lineos-keyring lineos-branding lineos-welcome; do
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

echo "==> verifying every signature"
for f in "$repo/"*.pkg.tar.zst "$repo/lineos.db" "$repo/lineos.files"; do
    sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --quiet --verify "$f.sig" "$f" 2>/dev/null \
        || { echo "ERROR: bad signature for ${f##*/}" >&2; exit 1; }
done
# the public key, for "lineos-update" on systems that do not have it yet
sudo -u builder env GNUPGHOME="$GNUPGHOME" gpg --batch --armor --export "$FPR" > "$OUT/lineos.asc"

cat > "$OUT/index.html" << HTML
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>LineOS package repository</title></head>
<body style="font-family:sans-serif;max-width:46em;margin:3em auto;padding:0 1em">
<h1>LineOS package repository</h1>
<p>Updates for LineOS by Line Inc. &ndash; <a href="https://lineinc.ro">lineinc.ro</a></p>
<p>Version <b>$LINEOS_PKGVER</b>, built $(date -u '+%Y-%m-%d %H:%M UTC').</p>
<p>Already part of LineOS. To update: <code>lineos-update</code> or <code>sudo pacman -Syu</code></p>
<p>Packages are signed with the LineOS key <code>6512 D4ED F472 0AE7 D26B 0BD8 F4E7 BD86 8B40 FF28</code> (<a href="lineos.asc">lineos.asc</a>).</p>
<pre>[lineos]
SigLevel = Required
Server = https://line-incorporated.github.io/lineiso/\$arch</pre>
<ul>
$(cd "$repo" && for f in *.pkg.tar.zst; do echo "<li><a href=\"x86_64/$f\">$f</a></li>"; done)
</ul>
</body></html>
HTML
ls -l "$repo"
