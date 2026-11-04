#!/usr/bin/env python3
"""Review or atomically patch only approved public SITE variables; never upload .env."""

import argparse
import os
from pathlib import Path
import re
import stat
import tempfile


APPROVED = {
    'SITE_NAME': "Dano's 209 Auto Sales",
    'SITE_SHORT_NAME': "Dano's 209 Auto Sales",
    'SITE_TAGLINE': 'Your next drive starts in Port Jervis.',
    'SITE_DOMAIN': 'danos209autosales.com',
    'SITE_ADDRESS': '333 US-209, Port Jervis, NY 12771',
    'SITE_CITY': 'Port Jervis',
    'SITE_STATE': 'NY',
    'SITE_ZIP': '12771',
    'SITE_COUNTRY': 'US',
    'SITE_PHONE': '+1 845-856-2117',
    'SITE_PHONE_TEL': '+18458562117',
    'SITE_EMAIL': 'sales@danos209autosales.com',
    'SITE_MAPS_URL': 'https://maps.app.goo.gl/D6dJG84Qe6wyNhXb7',
    'SITE_MAPS_EMBED_URL': 'https://www.google.com/maps?q=333+US-209,+Port+Jervis,+NY+12771&output=embed',
}
ASSIGNMENT = re.compile(rb'^[ \t]*(?:export[ \t]+)?([A-Z_][A-Z0-9_]*)[ \t]*=')


def updated_env(original):
    """Preserve all other lines byte-for-byte, including credentials and comments."""
    newline = b'\r\n' if b'\r\n' in original else b'\n'
    lines, seen, changed = [], set(), []
    for line in original.splitlines(keepends=True):
        match = ASSIGNMENT.match(line)
        key = match[1].decode('ascii') if match else None
        if key not in APPROVED:
            lines.append(line)
            continue
        # Refuse ambiguous multiline public values rather than touching other lines.
        value = line[match.end():].strip()
        if value[:1] in (b'"', b"'") and not re.search(rb'^([\x22\x27]).*\1\s*(?:#.*)?$', value):
            raise ValueError('Multiline SITE values require manual review.')
        replacement = key.encode() + b'="' + APPROVED[key].encode() + b'"' + newline
        if key in seen:
            changed.append(key)
            continue
        seen.add(key)
        lines.append(replacement)
        if replacement != line:
            changed.append(key)
    for key in APPROVED.keys() - seen:
        if lines and not lines[-1].endswith(b'\n'):
            lines[-1] += newline
        lines.append(key.encode() + b'="' + APPROVED[key].encode() + b'"' + newline)
        changed.append(key)
    return b''.join(lines), sorted(set(changed))


def patch_env(path, apply=False, backup_dir=None):
    path = Path(path)
    metadata = path.lstat()
    if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
        raise ValueError('Expected a regular, unlinked .env file.')
    original = path.read_bytes()
    updated, changed = updated_env(original)
    if not changed or not apply:
        return changed, None
    backup_fd, backup_name = tempfile.mkstemp(prefix='.env.identity-backup-', dir=backup_dir or path.parent)
    with os.fdopen(backup_fd, 'wb') as backup:
        backup.write(original)
        backup.flush()
        os.fsync(backup.fileno())
    # mkstemp creates the backup with 0600. A retry never overwrites a backup.
    temp_fd, temp_name = tempfile.mkstemp(prefix='.env.identity-patch-', dir=path.parent)
    try:
        with os.fdopen(temp_fd, 'wb') as output:
            output.write(updated)
            output.flush()
            os.fsync(output.fileno())
            if (os.fstat(output.fileno()).st_uid, os.fstat(output.fileno()).st_gid) != (metadata.st_uid, metadata.st_gid):
                os.fchown(output.fileno(), metadata.st_uid, metadata.st_gid)
            os.fchmod(output.fileno(), stat.S_IMODE(metadata.st_mode) & 0o640)
        current = path.lstat()
        fingerprint = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        if fingerprint(current) != fingerprint(metadata) or path.read_bytes() != original:
            raise ValueError('The .env changed during review; no replacement performed.')
        os.replace(temp_name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return changed, backup_name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('env_file', type=Path)
    parser.add_argument('--apply', action='store_true', help='Write after creating a 0600 backup. Default: review only.')
    parser.add_argument('--backup-dir', type=Path, help='Existing protected backup directory, preferably outside the worktree.')
    args = parser.parse_args()
    try:
        changed, backup = patch_env(args.env_file, args.apply, args.backup_dir)
    except (OSError, ValueError):
        # Exceptions can contain paths or content; do not expose configuration.
        print('Identity patch refused. Check file ownership, permissions and single-line SITE assignments. No credentials printed.')
        return 1
    print(('Updated: ' if args.apply else 'Would update: ') + (', '.join(changed) if changed else 'none'))
    if backup:
        print('Backup (0600): ' + backup)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
