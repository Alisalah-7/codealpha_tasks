"""Local SQLite store. Only the application chooses the directory."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import stat
import tempfile

from .domain import BORROWERS, ITEMS, transition, validate

SCHEMA = """CREATE TABLE loans (
    item TEXT NOT NULL PRIMARY KEY CHECK(item IN ('EQ-001','EQ-002','EQ-003')),
    borrower TEXT CHECK(borrower IS NULL OR borrower IN ('LAB-01','LAB-02'))
) STRICT"""


def private(path, directory=False):
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if not expected(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise OSError('Unexpected file type')
    if not directory and info.st_nlink != 1:
        raise OSError('Unexpected file links')
    if os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise OSError('Owner-only storage required')


def location(home, create=False):
    folder = Path(home) / '.codealpha-loans'
    if create:
        folder.mkdir(mode=0o700, exist_ok=True)
    private(folder, True)
    path = folder / 'inventory.db'
    if not create:
        private(path)
    return path


def connect(path, mode):
    db = sqlite3.connect(path.absolute().as_uri() + '?mode=' + mode, uri=True, timeout=2)
    db.execute('PRAGMA trusted_schema=OFF')
    return closing(db)


def initialize(home):
    path = location(home, True)
    # Publish only a complete database. Never replace an existing inventory.
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        draft = Path(staging) / 'inventory.db'
        draft.touch(mode=0o600, exist_ok=False)
        with connect(draft, 'rw') as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute(SCHEMA)
            db.executemany('INSERT INTO loans(item) VALUES (?)', [(item,) for item in ITEMS])
            checked_rows(db)
        if os.name == 'nt':
            draft.rename(path)
        else:
            os.link(draft, path)
            draft.unlink()


def checked_rows(db):
    rows = db.execute('SELECT item, borrower FROM loans ORDER BY item LIMIT 4').fetchall()
    if tuple(key for key, _ in rows) != ITEMS or any(
            value is not None and value not in BORROWERS for _, value in rows):
        raise sqlite3.DatabaseError('Inconsistent inventory')
    return dict(rows)


def inventory(home):
    with connect(location(home), 'ro') as db:
        return checked_rows(db)


def change(home, action, item, borrower=None):
    validate(action, item, borrower)
    with connect(location(home), 'rw') as db, db:
        db.execute('BEGIN IMMEDIATE')
        before = checked_rows(db)
        target = transition(action, item, borrower, before[item])
        result = db.execute('UPDATE loans SET borrower=? WHERE item=? AND borrower IS ?',
                            (target, item, before[item]))
        if result.rowcount != 1 or checked_rows(db) != {**before, item: target}:
            raise sqlite3.DatabaseError('Inventory update failed')
