# LineOS signing keys - backup plan

LineOS packages and the `[lineos]` repository are signed with OpenPGP keys.
Every LineOS system trusts **two** keys, installed by the `lineos-keyring`
package (`pacman-key --populate lineos`):

| Key | Fingerprint | Use | Private key |
|---|---|---|---|
| LineOS Package Signing | `6512 D4ED F472 0AE7 D26B  0BD8 F4E7 BD86 8B40 FF28` | signs every package (CI) | GitHub secret `LINEOS_SIGNING_KEY`, Line Inc. offline backup |
| LineOS Backup Package Signing | `9D42 0DD6 E428 C86C DC5C  3016 0741 18C0 10AD 9BBA` | emergency only | **offline only** |

Both have a revocation certificate (`*-revoke.rev`), kept with the private
key. The private keys are **never** committed to this repository.

## Keep the backups safe

Store each private key **and** its revocation certificate in at least two
offline places (encrypted USB stick at Line Inc., password manager or a second
encrypted stick elsewhere). Check once a year that they still import
(`gpg --show-keys FILE`).

## If the main key is lost (no copy left)

Users keep working, because they already trust the backup key.

1. Put the backup private key (`lineos-backup-PRIVATE.asc`) into the GitHub
   secret `LINEOS_SIGNING_KEY` and push: the packages and the repository are
   now signed with the backup key, and users accept them.
2. Make a new main key, add its public key to `pkgbuilds/lineos-keyring`
   (`lineos.gpg` and `lineos-trusted`), push.
3. After a few weeks, switch the secret to the new key and make a new backup
   key the same way.

## If the main key leaked

As above, and also add the leaked key's fingerprint to
`pkgbuilds/lineos-keyring/lineos-revoked` (and import its revocation
certificate), so pacman refuses packages signed with it. Rebuild the ISO.

## If the backup key is lost or leaked

Make a new backup key, add it to `lineos-keyring`, revoke the old one (as
above), push.
