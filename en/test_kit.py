import io
import csv
import tempfile
import tomllib
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
import kit
import team
import fetch

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'Family with spaces É'
        kit.init(self.root,False)

    def append(self,name,*values):
        with kit.table(self.root,name).open('a',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerow(values)

    def test_profiles(self):
        for role in kit.ROLES:
            cfg=tomllib.loads((self.root/f'.codex/agents/{role}.toml').read_text(encoding='utf8'))
            self.assertEqual(cfg['name'],role)
            self.assertIn(cfg['developer_instructions'],(self.root/f'.claude/agents/{role}.md').read_text(encoding='utf8'))

    def test_demo(self):
        root=self.root.parent/'Demo'
        kit.init(root,True)
        d=kit.audit(root)
        self.assertEqual(len(d['mentions']),8)
        self.assertEqual(len(d['claims']),6)
        with self.assertRaises(FileExistsError):
            kit.init(root,False)
        (root/'05_Documents/letter.txt').unlink()
        with self.assertRaises(ValueError):
            kit.audit(root)

    def test_cycle(self):
        self.append('people','A','A','','no')
        self.append('people','B','B','','no')
        self.append('mentions','M','E','A','role','A','A','README.md','1','A','origin','?','?','?','test','2026-01-01')
        for child,parent in [('A','B'),('B','A')]:
            self.append('claims',child,child,'','Relative','confirmed',parent,'no','')
            self.append('evidence',child,'M','support')
        with self.assertRaisesRegex(ValueError,'cycle'):
            kit.audit(self.root)

    def test_opposition(self):
        self.append('people','A','A','','no')
        self.append('claims','C','A','','Claim','confirmed','','no','')
        for mid,stance in [('M1','support'),('M2','oppose')]:
            self.append('mentions',mid,'E','A','role','A','A','README.md','1','A','origin','?','?','?','test','2026-01-01')
            self.append('evidence','C',mid,stance)
        with self.assertRaisesRegex(ValueError,'opposing evidence'):
            kit.audit(self.root)

    def test_private(self):
        self.append('people','A','SECRET_TEST','','no')
        self.append('people','B','</script><img src=x>','','yes')
        kit.show(self.root)
        html=(self.root/'11_Publications/album.html').read_text(encoding='utf8')
        self.assertNotIn('SECRET_TEST',html)
        self.assertNotIn('<img src=x>',html)
        self.append('people','B','Duplicate','','no')
        with self.assertRaises(ValueError):
            kit.audit(self.root)

    def test_team(self):
        kit.branch(self.root,'north')
        def take(who):
            try:
                team.run(self.root,'take','north',who)
                return who
            except FileExistsError:
                return None
        with ThreadPoolExecutor(2) as pool:
            result=list(pool.map(take,['ira','max']))
        self.assertEqual(result.count(None),1)
        owner=next(filter(bool,result))
        with self.assertRaises(ValueError):
            team.run(self.root,'release','north','other')
        team.run(self.root,'submit','north',owner)
        packet=next((self.root/'03_Families/north/handoffs').iterdir())
        team.verify(packet)
        (packet/'packet.json').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            team.verify(packet)
        team.run(self.root,'release','north',owner)
        self.assertEqual(take('other'),'other')
        with self.assertRaises(FileNotFoundError):
            team.run(self.root/'offline','take','north','ira')

    def test_download(self):
        self.append('queue','K7','REF','https://example.org','https://example.org/1.pdf','approved','')
        r=io.BytesIO(b'%PDF-1.4\n%%EOF\n')
        r.status=200
        r.headers={}
        with patch('fetch._open',return_value=r) as op:
            with self.assertRaises(ValueError):
                fetch.fetch(self.root,'K7','wrong.org')
            path=fetch.fetch(self.root,'K7','example.org')
            self.assertTrue(path.is_file())
            with self.assertRaises(FileExistsError):
                fetch.fetch(self.root,'K7','example.org')
            self.assertEqual(op.call_count,1)

    def test_429(self):
        self.append('queue','K7','REF','https://example.org','https://example.org/1.pdf','approved','')
        r=io.BytesIO()
        r.status=429
        r.headers={'Retry-After':'65'}
        with patch('fetch._open',return_value=r) as op:
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    fetch.fetch(self.root,'K7','example.org')
            self.assertEqual(op.call_count,1)

    def test_first_case_guide(self):
        import json
        import re
        guide=(kit.ROOT/'FIRST-CASE.md').read_text(encoding='utf8')
        root=self.root
        kit.branch(root,'loom')
        lines=re.findall(r'~~~text\n(.*?)\n~~~',guide,re.S)
        self.assertEqual(len(lines),1)
        for directory in ('10_Inbox','05_Documents'):
            (root/directory/'L01.txt').write_text(lines[0]+'\n',encoding='utf8')
        tables=dict(re.findall(r'\*\*([\w/]+\.csv)\*\*\s+~~~csv\n(.*?)\n~~~',guide,re.S))
        self.assertEqual(len(tables),8)
        def fill(path,body):
            fields=list(csv.reader(io.StringIO(body),delimiter=';',strict=True))
            self.assertEqual(fields[0],kit.TABLES[path.stem].split())
            with path.open('a',encoding='utf-8-sig',newline='') as f:
                csv.writer(f,delimiter=';').writerows(fields[1:])
        fill(root/'06_Research/assignments.csv',tables.pop('06_Research/assignments.csv'))
        queue=tables.pop('07_Archives/queue.csv')
        team.run(root,'take','loom','ira')
        for path,body in tables.items():
            fill(root/path,body)
        self.assertEqual(kit.audit(root)['mentions'],[])
        team.run(root,'submit','loom','ira')
        path=next((root/'03_Families/loom/handoffs').iterdir())
        team.verify(path)
        team.run(root,'release','loom','ira')
        snapshot=json.loads((path/'packet.json').read_text(encoding='utf8'))['files']
        self.assertEqual(set(snapshot),set(team.FILES))
        fill(kit.table(root,'queue'),queue)
        for name in ('people','mentions','claims','evidence','review','requests'):
            fill(kit.table(root,name),snapshot[name+'.csv'])
        data=kit.audit(root)
        self.assertEqual([len(data[n]) for n in ('people','mentions','claims','evidence','review','requests')],[1,2,2,3,1,1])
        self.assertEqual([r['quote'] for r in data['mentions']],lines[0].splitlines())
        self.assertEqual(data['review'][0]['status'],'open')
        self.assertTrue(all(r['show']=='no' for r in data['people']+data['claims']))

    def test_practice(self):
        import practice
        draft=self.root.parent/'Draft'
        answer=self.root.parent/'Answer'
        practice.make(draft,False)
        kit.audit(draft)
        before=kit.table(draft,'claims').read_bytes()
        with self.assertRaises(SystemExit) as ex:
            practice.check(draft)
        self.assertEqual(ex.exception.code,1)
        practice.make(answer,True)
        practice.check(answer)
        self.assertEqual(before,kit.table(draft,'claims').read_bytes())
        with self.assertRaises(FileExistsError):
            practice.make(draft,True)

    def test_practice_guard(self):
        import practice
        with self.assertRaises(FileNotFoundError):
            practice.check(self.root)

if __name__=='__main__':
    unittest.main()
