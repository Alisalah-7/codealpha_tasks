import contextlib
import io
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import app
from src import storage
from src.domain import PolicyError, transition

EMPTY = {'EQ-001': None, 'EQ-002': None, 'EQ-003': None}


class Loans(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.path = self.home / '.codealpha-loans' / 'inventory.db'

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = app.main(list(args), self.home)
        return status, out.getvalue(), err.getvalue()

    def test_list_without_init(self):
        self.assertEqual(self.cli('list')[0], 1)
        self.assertFalse(self.path.parent.exists())

    def test_availability_privacy(self):
        storage.initialize(self.home)
        storage.change(self.home, 'checkout', 'EQ-001', 'LAB-01')
        code, out, err = self.cli('availability')
        self.assertEqual((code, err), (0, ''))
        self.assertIn('EQ-001  |  On loan', out)
        self.assertEqual(out.count('Available'), 2)
        self.assertNotIn('LAB-', out)
        self.assertIn('LAB-01', self.cli('list')[1])

    def test_init_once(self):
        self.assertEqual(self.cli('init')[0], 0)
        self.cli('checkout','EQ-003','LAB-01')
        self.assertEqual(self.cli('init')[0], 1)
        self.assertEqual(storage.inventory(self.home)['EQ-003'], 'LAB-01')

    def test_init_retry(self):
        with patch.object(storage, 'SCHEMA', 'INVALID'):
            self.assertEqual(self.cli('init')[0], 1)
        self.assertEqual(self.cli('init')[0], 0)

    def test_read_only(self):
        storage.initialize(self.home)
        before = self.path.read_bytes()
        self.assertEqual(self.cli('list')[1].count('Available'),3)
        self.assertEqual(self.path.read_bytes(),before)
        with storage.connect(self.path, 'ro') as db:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('UPDATE loans SET borrower=NULL')

    def test_round_trip(self):
        self.cli('init')
        self.assertEqual(self.cli('checkout','EQ-001','LAB-02')[0],0)
        self.assertIn('LAB-02', self.cli('list')[1])
        self.assertEqual(self.cli('return','EQ-001')[0],0)
        self.assertEqual(storage.inventory(self.home), EMPTY)

    def test_duplicate(self):
        storage.initialize(self.home)
        storage.change(self.home,'checkout','EQ-001','LAB-01')
        self.assertEqual(self.cli('checkout','EQ-001','LAB-02')[0],2)
        self.assertEqual(storage.inventory(self.home)['EQ-001'],'LAB-01')
        self.assertEqual(self.cli('return','EQ-003')[0],2)

    def test_bad_ids(self):
        storage.initialize(self.home)
        for item in ('','EQ-000','EQ-００１','eq-001','EQ-001\\n','X'*5000):
            self.assertRaises(PolicyError, storage.change, self.home,'checkout',item,'LAB-01')
        for who in (None,'LAB-99','LAB-1','LAB-01 '):
            self.assertRaises(PolicyError, storage.change, self.home,'checkout','EQ-002',who)
        self.assertEqual(storage.inventory(self.home), EMPTY)

    def test_policy(self):
        self.assertRaises(PolicyError,transition,'return','EQ-001','LAB-01','LAB-02')
        self.assertRaises(PolicyError,transition,'other','EQ-001',None,None)

    def test_output_privacy(self):
        for args in [('checkout','EQ-001'),('MARKER',),('return','MARKER'),('list','MARKER')]:
            status, out, err = self.cli(*args)
            self.assertEqual((status,out),(2,''))
            self.assertNotIn('MARKER',err)
            self.assertNotIn('Traceback',err)
        self.assertFalse(self.path.exists())

    def test_storage_errors(self):
        self.path.parent.write_text('occupied')
        code, out, err = self.cli('init')
        self.assertEqual((code,out),(1,''))
        self.assertNotIn(str(self.home),err)
        self.assertEqual(self.path.parent.read_text(),'occupied')

    def test_constraints(self):
        storage.initialize(self.home)
        with storage.connect(self.path,'rw') as db:
            with self.assertRaises(sqlite3.IntegrityError), db:
                db.execute('UPDATE loans SET borrower=?',('UNKNOWN',))
        self.assertEqual(storage.inventory(self.home),EMPTY)

    def test_partial_inventory(self):
        storage.initialize(self.home)
        with storage.connect(self.path,'rw') as db, db:
            db.execute('DELETE FROM loans WHERE item=?',('EQ-002',))
        self.assertEqual(self.cli('list')[:2],(1,''))
        self.assertEqual(self.cli('checkout','EQ-001','LAB-01')[0],1)

    def test_rollback(self):
        storage.initialize(self.home)
        with patch.object(storage,'checked_rows',side_effect=[EMPTY,sqlite3.DatabaseError('MARKER')]):
            code, out, err = self.cli('checkout','EQ-001','LAB-01')
        self.assertEqual((code,out),(1,''))
        self.assertNotIn('MARKER',err)
        self.assertEqual(storage.inventory(self.home),EMPTY)

    def test_competing_checkouts(self):
        storage.initialize(self.home)
        def attempt(who):
            try:
                storage.change(self.home,'checkout','EQ-002',who)
                return who
            except PolicyError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            winners = list(filter(None,pool.map(attempt,['LAB-01','LAB-02'])))
        self.assertEqual(len(winners),1)
        self.assertEqual(storage.inventory(self.home)['EQ-002'],winners[0])

    def test_wrong_file_type(self):
        self.path.mkdir(parents=True)
        self.assertEqual(self.cli('list')[0],1)

    def test_private_storage(self):
        storage.initialize(self.home)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
        if os.name == 'posix':
            self.assertFalse(self.path.stat().st_mode & 0o077)
            self.assertEqual(self.path.stat().st_uid, os.getuid())
            self.assertEqual(self.path.parent.stat().st_uid, os.getuid())
            self.path.chmod(0o640)
            self.assertEqual(self.cli('list')[0], 1)
            self.path.chmod(0o600)
            self.assertEqual(self.cli('list')[0], 0)
            self.path.parent.chmod(0o755)
            self.assertEqual(self.cli('list')[0],1)

    def test_interrupt(self):
        with patch.object(storage,'inventory',side_effect=KeyboardInterrupt):
            self.assertEqual(self.cli('list')[0],130)

    def test_demo_isolation(self):
        self.assertEqual(self.cli('demo')[0],0)
        self.assertFalse(self.path.parent.exists())
