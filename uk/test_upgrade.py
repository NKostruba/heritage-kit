"""Migration tests using disposable workspaces only."""
import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import kit
import upgrade


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.src = Path(tmp.name).resolve()/'Old'
        self.dst = self.src.with_name('New')
        with patch.object(kit, 'FILES', sorted(upgrade.LEGACY)), patch.object(kit, "show"):
            kit.init(self.src, True)
        for marker in ('.heritage-schema', '.heritage-language'):
            (self.src/marker).unlink()
        for table in kit.EXTRA:
            kit.table(self.src, table).unlink()
        (self.src/'kit.py').write_bytes(b'local edits')
        (self.src/'12_Tools/local.py').write_bytes(b'custom')

    def test_roundtrip(self):
        before = upgrade.inventory(self.src)
        upgrade.migrate(self.src, self.dst)
        self.assertFalse(self.dst.exists())
        sha = upgrade.migrate(self.src, self.dst, True)
        self.assertEqual(sha, upgrade.verify(self.dst))
        self.assertEqual(upgrade.inventory(self.src), before)
        self.assertEqual((self.dst/upgrade.ARCHIVE/'kit.py.bak').read_bytes(), b'local edits')
        self.assertEqual((self.dst/'12_Tools/local.py').read_bytes(), b'custom')
        self.assertEqual((self.dst/'kit.py').read_bytes(), (kit.ROOT/'kit.py').read_bytes())
        for table in kit.EXTRA:
            self.assertEqual(list(kit.read(self.dst, table)), [])
        (self.dst/upgrade.ARCHIVE/'kit.py.bak').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            upgrade.verify(self.dst)

    def test_conflicts(self):
        other = self.dst.with_name('Existing')
        other.mkdir()
        for dest in (other, self.src, self.src/'child', self.src/'..'/'child'):
            with self.assertRaises(ValueError):
                upgrade.migrate(self.src, dest, True)
        for name in ('upgrade.py', '.busy', 'a.pdf.part', '.heritage-schema'):
            with self.subTest(name=name):
                (self.src/name).touch()
                with self.assertRaises(ValueError):
                    upgrade.migrate(self.src, self.dst, True)
                (self.src/name).unlink()
        self.assertFalse(self.dst.exists())

    def test_physical_link(self):
        try:
            os.link(self.src/'kit.py', self.src/'alias')
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(ValueError):
            upgrade.migrate(self.src, self.dst, True)

    def test_concurrent_edit(self):
        verify = upgrade.verify

        def edit(path):
            result = verify(path)
            (self.src/'12_Tools/local.py').write_bytes(b'changed')
            return result

        with patch.object(upgrade, 'verify', side_effect=edit), self.assertRaises(ValueError):
            upgrade.migrate(self.src, self.dst, True)
        self.assertFalse(self.dst.exists())

    def test_concurrent_destination(self):
        publish = upgrade.publish

        def compete(stage, dest):
            dest.mkdir()
            publish(stage, dest)

        with patch.object(upgrade, 'publish', side_effect=compete), self.assertRaises(OSError):
            upgrade.migrate(self.src, self.dst, True)
        self.assertEqual(list(self.dst.iterdir()), [])

    def test_language(self):
        (self.src/'.heritage-language').write_text('uk' if kit.LANGUAGE == 'en' else 'en')
        with self.assertRaises(ValueError):
            upgrade.migrate(self.src, self.dst, True)

    def test_handoff_history(self):
        packet = self.src/'03_Families/lantern/handoffs/id'
        packet.mkdir(parents=True)
        (packet/'packet.json').write_bytes(b'{}')
        with self.assertRaises(ValueError):
            upgrade.migrate(self.src, self.dst, True)
        (packet/'READY').write_text(upgrade.digest(packet/'packet.json'), encoding='ascii')
        upgrade.migrate(self.src, self.dst, True)
        self.assertTrue(upgrade.verify(self.dst))

    def test_existing_sidecar(self):
        kit.save(self.src, 'relationships', [('C1', 'unknown', 'review')])
        upgrade.migrate(self.src, self.dst, True)
        self.assertEqual(list(kit.read(self.dst, 'relationships')), list(kit.read(self.src, 'relationships')))


if __name__ == '__main__':
    unittest.main()
