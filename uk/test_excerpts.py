import base64
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import excerpts as ex
import kit


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/'06_Research').mkdir()
        (self.root/'05_Documents').mkdir()
        (self.root/'.heritage').write_text('private', encoding='utf8')
        self.image = '05_Documents/PRIVATE.png'
        self.scan = ex.encode(6, 2, 0, b'\0SECRET\0ABCDXY')
        self.scan = self.scan[:33] + ex.chunk(b'tEXt', b'Title\0HIDDEN') + self.scan[33:]
        (self.root/self.image).write_bytes(self.scan)
        self.data = dict(
            people=[dict(id='A', show='yes', name='A', bio='')],
            claims=[dict(id='C1', person='A', date='', text='Fact', status='підтверджено',
                         parent='', show='yes', caption='Page 1')],
            mentions=[dict(id='M1')], evidence=[dict(claim='C1', mention='M1')],
            relationships=[])
        self.expected = ex.encode(2, 1, 0, b'\0BC')
        self.row = dict(claim='C1', mention='M1', image=self.image, x=1, y=1,
                        width=2, height=1, sha256=hashlib.sha256(self.expected).hexdigest(),
                        permission='yes')

    def save(self, copies=1, **fields):
        with (self.root/'06_Research/excerpts.csv').open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=ex.HEADER, delimiter=';')
            writer.writeheader()
            for _ in range(copies):
                writer.writerow(self.row | fields)

    def test_explicit_consent(self):
        self.assertEqual(ex.approved(self.root, self.data), {})
        self.save(permission='no', image='missing.png')
        self.assertEqual(ex.approved(self.root, self.data), {})
        self.save()
        self.data['claims'][0]['show'] = 'no'
        self.assertEqual(ex.approved(self.root, self.data), {})
        self.data['claims'][0]['show'] = 'yes'
        self.data['people'][0]['show'] = 'no'
        self.assertEqual(ex.approved(self.root, self.data), {})

    def test_crop_only(self):
        self.save()
        uri = ex.approved(self.root, self.data)['C1']
        self.assertEqual(base64.b64decode(uri.split(',')[1]), self.expected)
        with patch.object(kit, 'audit', return_value=self.data):
            html = kit.album_html(self.root)
        self.assertIn(uri, html)
        self.assertNotIn(self.image, html)
        self.assertNotIn(base64.b64encode(self.scan).decode(), html)
        self.assertNotIn(self.row['sha256'], html)

    def test_refusals(self):
        for fields in [dict(sha256=''), dict(x=0), dict(x=-1), dict(width=16),
                       dict(mention='X'), dict(image='../PRIVATE.png'), dict(copies=2),
                       dict(permission='maybe')]:
            with self.subTest(fields=fields):
                self.save(**fields)
                with self.assertRaises(ValueError):
                    ex.approved(self.root, self.data)
        with self.assertRaises(ValueError):
            ex.crop(self.scan, 0, 0, 6, 2)
        with self.assertRaises(ValueError):
            ex.crop(self.scan[:-1], 0, 0, 1, 1)

    def test_png_filters(self):
        for method, prediction in enumerate((0, 25, 30, 27, 30)):
            data = ex.encode(2, 2, 2, b'\0'+bytes([20]*3+[30]*3)+bytes([method])+
                             bytes([25-(0,0,20,10,20)[method]]*3+[80-prediction]*3))
            self.assertEqual(ex.crop(data, 1, 1, 1, 1), ex.encode(1, 1, 2, b'\0PPP'))


if __name__ == '__main__':
    unittest.main()
