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
        output = patch("sys.stdout", new_callable=io.StringIO)
        output.start()
        self.addCleanup(output.stop)
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'Family with spaces É'
        kit.init(self.root,False)

    def append(self,name,*values):
        with kit.table(self.root,name).open('a',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerow(values)

    def test_redirected_unicode(self):
        import os, subprocess, sys
        folder=self.root.parent/'Копія É'
        proc=subprocess.run([sys.executable,'-B',str(kit.ROOT/'kit.py'),'init',str(folder),'--demo'],
                            env={**os.environ,'PYTHONIOENCODING':'cp1252'},capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertIn(folder.name,proc.stdout.decode('utf-8'))

    def test_language_guard(self):
        flag=self.root/'.heritage-language'
        self.assertEqual(flag.read_text(encoding='ascii'),kit.LANGUAGE)
        other='uk' if kit.LANGUAGE=='en' else 'en'
        flag.write_text(other,encoding='ascii')
        with self.assertRaises(ValueError):
            kit.branch(self.root,'mixed')
        self.assertFalse((self.root/'03_Families/mixed').exists())
        flag.unlink()
        kit.audit(self.root)
        (self.root/'view.html').write_text(f'<html lang="{other}">',encoding='utf8')
        with self.assertRaises(ValueError):
            kit.show(self.root)
        self.assertFalse((self.root/'11_Publications/album.html').exists())

    def test_profiles(self):
        for role in kit.ROLES:
            cfg=tomllib.loads((self.root/f'.codex/agents/{role}.toml').read_text(encoding='utf8'))
            self.assertEqual(cfg['name'],role)
            self.assertIn(cfg['developer_instructions'],(self.root/f'.claude/agents/{role}.md').read_text(encoding='utf8'))

    def test_album_assets(self):
        private=kit.album_assets(False)
        demo=kit.album_assets(True)
        self.assertEqual(set(demo)-set(private),{'orysia','family','letter'})
        self.assertEqual(len(private['licenses']),2)
        for key in ('sans','sansUk','serif','serifUk'):
            self.assertTrue(private[key].startswith('data:font/woff2;base64,'))
        self.assertNotIn('data:image/jpeg;base64,',kit.album_html(self.root))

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

    def test_schema(self):
        flag=self.root/'.heritage-schema'
        self.assertEqual(flag.read_text(encoding='ascii'),'2')
        flag.write_text('99',encoding='ascii')
        with self.assertRaisesRegex(ValueError,'heritage-schema'):
            kit.branch(self.root,'blocked')
        self.assertFalse((self.root/'03_Families/blocked').exists())

    def family(self):
        import links
        for pid in ('A','B','C'):
            self.append('people',pid,pid,'','yes')
        self.append('mentions','M','E','A','role','A','A','README.md','1','A','origin','?','?','?','test','2026-01-01')
        for pid in ('B','C'):
            self.append('claims',pid,'A','','Relative',links.OK,pid,'yes','caption')
            self.append('evidence',pid,'M','support')

    def test_kinship(self):
        import links
        self.family()
        data=kit.audit(self.root)
        self.assertFalse(list(links.route(data,'biological')))
        self.append('relationships','B','biological','private basis B')
        self.append('relationships','C','step','private basis C')
        data=kit.audit(self.root)
        people=set('ABC')
        self.assertEqual(links.impact(people,links.route(data,'biological'),'A')[0],{'B'})
        self.assertEqual(links.impact(people,links.route(data,'all'),'A')[0],{'B','C'})
        html=kit.album_html(self.root)
        self.assertIn('"parents": ["B"]',html)
        self.assertIn('"kind": "step"',html)
        self.assertNotIn('private basis',html)
        self.append('relationships','C','adoptive','conflict')
        with self.assertRaises(ValueError):
            kit.audit(self.root)

    def test_working(self):
        import links
        self.family()
        self.append('claims','D','B','','Relative',kit.WORKING,'C','no','')
        self.append('evidence','D','M','support')
        with self.assertRaisesRegex(ValueError,'decisions'):
            kit.audit(self.root)
        self.append('decisions','D','basis','revisit if the address changes')
        data=kit.audit(self.root)
        certain,total,_=links.impact(set('ABC'),data['claims'],'B')
        self.assertEqual((certain,total),(set(),{'C'}))
        self.append('mentions','N','F','B','role','B','B','README.md','1','B','other','?','?','?','test','2026-01-01')
        self.append('evidence','D','N','oppose')
        with self.assertRaises(ValueError):
            kit.audit(self.root)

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

    def test_trace_and_sample(self):
        import checks
        root=self.root.parent/'Demo'
        kit.init(root,True)
        d=kit.audit(root)
        result=list(checks.trace(d,'M8').values())
        self.assertEqual(result[0],{'C6'})
        self.assertEqual(result[5],{'HR1'})
        self.assertEqual(result[6],{'R1'})
        with self.assertRaises(ValueError):
            checks.trace(d,'M80')
        d['mentions'][-1]['origin']='second'
        picked=list(checks.sample(d,2))
        self.assertEqual([x[0] for x in picked],['C1','C6'])
        self.assertEqual(len(list(checks.sample(d,50))),6)

    def test_quotes(self):
        import checks
        root=self.root.parent/'Demo'
        kit.init(root,True)
        d=kit.audit(root)
        self.assertEqual([s for _,s in checks.quotes(root,d)],['MATCH']*8)
        d['mentions'][0]['locator']='line 2'
        d['mentions'][1]['locator']='line 99'
        d['mentions'][2]['locator']='PDF 1'
        result=dict(checks.quotes(root,d))
        self.assertEqual([result[k] for k in ('M1','M2','M3')],['CHECK','RANGE','SKIP'])

    def test_album_themes(self):
        import checks, provenance, json
        root=self.root
        for theme in kit.THEMES:
            kit.show(root,theme)
            page=(root/provenance.ALBUM).read_text(encoding='utf8')
            self.assertIn('"theme": "'+theme+'"',page)
            self.assertNotIn('data:image/jpeg;base64,',page)
            self.assertTrue(checks.album_current(root))
            path=provenance.private(root,'album')
            meta=json.loads(path.read_text(encoding='utf8'))
            self.assertEqual(meta['theme'],theme)
            meta['theme']='generations' if theme=='archive' else 'archive'
            path.write_text(json.dumps(meta),encoding='utf8')
            self.assertFalse(checks.album_current(root))
        kit.show(root)
        self.assertEqual(kit.album_html(root),kit.album_html(root,'archive'))
        before=(root/provenance.ALBUM).read_bytes()
        with self.assertRaises(ValueError):
            kit.show(root,'invalid')
        self.assertEqual(before,(root/provenance.ALBUM).read_bytes())
        self.assertTrue(checks.album_current(root))

    def test_album_check(self):
        import checks
        root=self.root.parent/'Demo'
        kit.init(root,True)
        path=root/'11_Publications/album.html'
        before=path.read_bytes()
        self.assertTrue(checks.album_current(root))
        with kit.table(root,'people').open('a',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerow(['P9','Hidden name','','no'])
        self.assertTrue(checks.album_current(root))
        claims=kit.table(root,'claims')
        body=claims.read_text(encoding='utf-8-sig')
        claims.write_text(body.replace(';yes;',';no;',1),encoding='utf-8-sig')
        self.assertFalse(checks.album_current(root))
        self.assertEqual(path.read_bytes(),before)
        kit.show(root)
        self.assertTrue(checks.album_current(root))
        path.write_bytes(before+b'!')
        self.assertFalse(checks.album_current(root))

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
    import sys
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    unittest.main()
