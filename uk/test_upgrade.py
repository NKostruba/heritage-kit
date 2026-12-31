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

    def test_new_release_not_treated_as_17(self):
        kit.init(self.dst,False)
        self.assertEqual((self.dst/'KIT-VERSION.txt').read_text().strip(),'1.8.0')
        with self.assertRaisesRegex(ValueError,'KIT-VERSION'):
            upgrade.migrate(self.dst,self.dst.with_name('Twice'))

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

    def make16(self, prior=False):
        root = self.src.with_name('Family16')
        with patch.object(kit, 'FILES', sorted(upgrade.V16)):
            if prior:
                upgrade.migrate(self.src, root, True)
            else:
                kit.init(root, False)
        (root/'view.html').write_bytes((root/'view.html').read_bytes() + b'<!-- local -->')
        (root/'upgrade.py').write_bytes(b'local 1.6 tool')
        return root

    def test_16_workspace(self):
        src = self.make16()
        before = upgrade.inventory(src)
        upgrade.migrate(src, self.dst)
        self.assertFalse(self.dst.exists())
        sha = upgrade.migrate(src, self.dst, True)
        self.assertEqual(sha, upgrade.verify(self.dst))
        self.assertEqual(before, upgrade.inventory(src))
        for name in ('view.html', 'upgrade.py', '.heritage-schema', '.heritage-language'):
            self.assertEqual((self.dst/upgrade.ARCHIVE16/(name+'.bak')).read_bytes(),
                             (src/name).read_bytes())
        for name in kit.FILES:
            self.assertEqual((self.dst/name).read_bytes(), (kit.ROOT/name).read_bytes())
        self.assertFalse((self.dst/upgrade.MANIFEST).exists())

    def test_16_keeps_prior_snapshot_and_subsequent_edits(self):
        src = self.make16(prior=True)
        journal = '03_Families/lantern/journal.md'
        (src/journal).write_bytes(b'work after the first upgrade')
        upgrade.migrate(src, self.dst, True)
        for name in (journal, upgrade.MANIFEST, upgrade.ARCHIVE+'/kit.py.bak'):
            self.assertEqual((src/name).read_bytes(), (self.dst/name).read_bytes())
        self.assertTrue(upgrade.verify(self.dst))
        (self.dst/upgrade.ARCHIVE/'kit.py.bak').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            upgrade.verify(self.dst)

    def test_16_rejects_tampered_prior_backup(self):
        src = self.make16(prior=True)
        (src/upgrade.ARCHIVE/'kit.py.bak').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            upgrade.migrate(src, self.dst, True)
        self.assertFalse(self.dst.exists())

    def test_16_rejects_reserved_path_collision(self):
        src = self.make16()
        for name in [upgrade.ARCHIVE16, *sorted(set(kit.FILES) - upgrade.V16)]:
            p = src/name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b'private')
            with self.assertRaises(ValueError):
                upgrade.migrate(src, self.dst, True)
            self.assertEqual(p.read_bytes(), b'private')
            p.unlink()
        self.assertFalse(self.dst.exists())

    def test_16_requires_complete_workspace(self):
        src = self.make16()
        (src/'.heritage-schema').write_bytes(b'99')
        with self.assertRaises(ValueError):
            upgrade.migrate(src, self.dst, True)
        (src/'.heritage-schema').write_bytes(b'2')
        (src/'excerpts.py').unlink()
        with self.assertRaises(ValueError):
            upgrade.migrate(src, self.dst, True)
        self.assertFalse(self.dst.exists())

    def make17(self, prior=False):
        root = self.src.with_name('Family17')
        previous = self.make16(prior=True) if prior else None
        with patch.object(kit, 'FILES', sorted(upgrade.V17)):
            if prior:
                upgrade.migrate(previous, root, True)
            else:
                kit.init(root, False)
        return root

    def test_17_workspace_preserves_assets_and_local_edits(self):
        src = self.make17()
        (src/'view.html').write_bytes(b'local 1.7 template')
        (src/'assets/private.jpg').write_bytes(b'private')
        (src/'04_Photos/originals/family.jpg').write_bytes(b'family')
        before = upgrade.inventory(src)
        upgrade.migrate(src, self.dst)
        self.assertFalse(self.dst.exists())
        sha = upgrade.migrate(src, self.dst, True)
        self.assertEqual(sha, upgrade.verify(self.dst))
        self.assertEqual(before, upgrade.inventory(src))
        self.assertTrue((self.dst/upgrade.MANIFEST17).is_file())
        for name in upgrade.ASSETS17 | {'view.html'}:
            self.assertEqual((self.dst/upgrade.ARCHIVE17/(name+'.bak')).read_bytes(),
                             (src/name).read_bytes())
        for name in ('assets/private.jpg', '04_Photos/originals/family.jpg'):
            self.assertEqual((self.dst/name).read_bytes(), (src/name).read_bytes())
        for name in kit.FILES:
            self.assertEqual((self.dst/name).read_bytes(), (kit.ROOT/name).read_bytes())

    def test_17_rejects_replaced_images_and_partial_assets(self):
        src = self.make17()
        for name in upgrade.DEMO17:
            photo = src/name
            original = photo.read_bytes()
            photo.write_bytes(b'private photo')
            for apply in (False, True):
                with self.assertRaisesRegex(ValueError, name):
                    upgrade.migrate(src, self.dst, apply)
            self.assertEqual(photo.read_bytes(), b'private photo')
            photo.write_bytes(original)
        (src/'assets/sans.woff2').unlink()
        with self.assertRaises(ValueError):
            upgrade.migrate(src, self.dst, True)
        self.assertFalse(self.dst.exists())

    def test_17_preserves_chain_and_rejects_corruption(self):
        src = self.make17(prior=True)
        journal = '03_Families/lantern/journal.md'
        (src/journal).write_bytes(b'work after multiple upgrades')
        upgrade.migrate(src, self.dst, True)
        self.assertTrue(upgrade.verify(self.dst))
        for name in (journal, upgrade.MANIFEST, upgrade.MANIFEST16,
                     upgrade.ARCHIVE+'/kit.py.bak', upgrade.ARCHIVE16+'/upgrade.py.bak'):
            self.assertEqual((src/name).read_bytes(), (self.dst/name).read_bytes())
        (src/upgrade.ARCHIVE16/'upgrade.py.bak').write_bytes(b'corrupted')
        with self.assertRaises(ValueError):
            upgrade.migrate(src, self.dst.with_name('Another'), True)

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
