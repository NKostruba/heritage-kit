"""Локальні тести походження даних."""
import contextlib
import csv
import io
from pathlib import Path
import tempfile
import unittest

import checks
import kit
import provenance as p


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/'Sample'
        with contextlib.redirect_stdout(io.StringIO()):
            kit.init(self.root, True)
        self.source = '05_Documents/letter.txt'
        self.file = self.root/self.source
        self.album = self.root/p.ALBUM
        self.bio = '02_People/P4.md'
        (self.root/self.bio).write_text('P4 · C6', encoding='utf8')
        p.record_bio(self.root, self.bio, ['C6'])

    def test_baseline(self):
        status, = p.source_status(self.root)
        self.assertEqual(status['status'], 'UNTRACKED')
        self.assertEqual(len(status['mentions']), 8)
        self.assertFalse(p.private(self.root, 'sources').exists())
        with self.assertRaises(ValueError):
            p.trust(self.root, self.source, '0'*64)
        old = p.sha(self.file)
        p.trust(self.root, self.source, old)
        p.trust(self.root, self.source, old)
        self.assertEqual(len(p.baseline(self.root)['history']), 1)
        self.assertEqual(p.source_status(self.root)[0]['status'], 'OK')
        self.file.write_bytes(self.file.read_bytes()+b'!')
        self.assertEqual(p.source_status(self.root)[0]['status'], 'CHANGED')
        with self.assertRaises(ValueError):
            p.assert_trusted_if_known(self.root)
        new = p.sha(self.file)
        with self.assertRaises(ValueError):
            p.trust(self.root, self.source, new)
        p.trust(self.root, self.source, new, old)
        self.assertEqual(len(p.baseline(self.root)['history']), 2)
        self.assertFalse(checks.album_current(self.root))
        self.file.unlink()
        self.assertEqual(p.source_status(self.root)[0]['status'], 'MISSING')
        self.assertIn('M8', p.source_status(self.root)[0]['mentions'])
        self.assertFalse(p.bio_current(self.root, self.bio))

    def test_private_changes(self):
        before = self.album.read_bytes()
        self.assertTrue(checks.album_current(self.root))
        self.assertTrue(p.bio_current(self.root, self.bio))
        self.assertEqual([x.name for x in self.album.parent.iterdir()], ['album.html'])
        self.file.write_bytes(self.file.read_bytes()+b'\n')
        self.assertFalse(checks.album_current(self.root))
        self.assertFalse(p.bio_current(self.root, self.bio))
        self.assertEqual(self.album.read_bytes(), before)

    def test_publications(self):
        expected = {p.ALBUM: True, self.bio: True}
        self.assertEqual(dict(p.publications(self.root)), expected)
        (self.root/self.bio).unlink()
        expected[self.bio] = False
        self.assertEqual(dict(p.publications(self.root)), expected)
        self.file.unlink()
        expected[p.ALBUM] = False
        self.assertEqual(dict(p.publications(self.root)), expected)

    def test_quote(self):
        path = kit.table(self.root, 'mentions')
        with path.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f, delimiter=';'))
        rows[-1][rows[0].index('quote')] += ' PRIVATE_CORRECTION'
        with path.open('w', encoding='utf-8-sig', newline='') as f:
            csv.writer(f, delimiter=';').writerows(rows)
        self.assertFalse(p.bio_current(self.root, self.bio))
        self.assertFalse(checks.album_current(self.root))
        self.assertNotIn(b'PRIVATE_CORRECTION', self.album.read_bytes())

    def test_legacy_and_bio(self):
        p.private(self.root, 'album').unlink()
        self.assertFalse(checks.album_current(self.root))
        with contextlib.redirect_stdout(io.StringIO()):
            kit.show(self.root)
        self.assertTrue(checks.album_current(self.root))
        (self.root/self.bio).write_text('Edited', encoding='utf8')
        self.assertFalse(p.bio_current(self.root, self.bio))
        with self.assertRaises(ValueError):
            p.record_bio(self.root, self.bio, ['missing'])
        with self.assertRaises(ValueError):
            p.record_bio(self.root, '../outside.txt', ['C6'])
        with self.assertRaises(ValueError):
            p.trust(self.root, '../outside.txt', '0'*64)


if __name__ == '__main__':
    unittest.main()
