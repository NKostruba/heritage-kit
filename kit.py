"""Heritage Kit · offline research workspace."""
import argparse
import base64
import team
import csv
import json
import re
import shutil
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent
LANGUAGE = 'en'
R = '06_Research'
A = '07_Archives'
SCHEMA = '2'
WORKING = 'working'
KINDS = ('biological','adoptive','step','guardian','other','unknown')
EXTRA = ('relationships','decisions')
TABLES = {
    'relationships': 'claim kind basis',
    'decisions': 'claim basis revisit',
    'people': 'id name bio show',
    'mentions': 'id event person role original normalized source locator quote origin reading identity kinship reader checked',
    'claims': 'id person date text status parent show caption',
    'evidence': 'claim mention stance',
    'review': 'id mention question options consequence status reviewer date decision',
    'queue': 'key archive_ref page url status sha256',
    'requests': 'id branch key person place period event reason target',
    'assignments': 'branch owner key scope status resume',
}
ASSETS = ['orysia.jpg', 'family.jpg', 'letter.jpg', 'sans.woff2', 'sans-uk.woff2', 'serif.woff2', 'serif-uk.woff2', 'manrope-LICENSE.txt', 'cormorant-garamond-LICENSE.txt']
FILES = ["KIT-VERSION.txt"] + ["assets/"+n for n in ASSETS] + ['provenance.py', 'PROVENANCE.md', 'test_provenance.py', 'upgrade.py', 'UPGRADE.md', 'test_upgrade.py', 'excerpts.py', 'EXCERPTS.md', 'test_excerpts.py', 'RELATIONSHIPS.md'] + ['checks.py', 'links.py', 'coverage_log.py', 'CHECKS.md', 'LINKS.md', 'COVERAGE.md'] + ['FIRST-CASE.md', 'SEARCH.md', 'ROLES.md', 'READING.md', 'CONTINUE.md'] + ['PRACTICE.md', 'FIELDWORK.md', 'STORIES.md', 'OPERATIONS.md', 'practice.py'] + ['LICENSE','kit.py','fetch.py','view.html','README.md','METHOD.md','AGENTS.md','CLAUDE.md','WORKFLOW.md','test_kit.py','team.py','TEAM.md','demo.html','START.html',
         '.agents/skills/heritage-start/SKILL.md','.agents/skills/heritage-start/agents/openai.yaml',
         '.claude/skills/heritage-start/SKILL.md']
ROLES = ['coordinator','downloader','family','reviewer','presenter']
for role in ROLES:
    FILES += [f'.codex/agents/{role}.toml', f'.claude/agents/{role}.md']

def table(root, name):
    return root / (A if name in ('queue','requests') else R) / (name+'.csv')

def save(root,name,rows):
    with table(root,name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(TABLES[name].split())
        for row in rows:
            assert len(row)==len(TABLES[name].split())
            w.writerow(row)

def read(root,name):
    if name in EXTRA and not table(root,name).exists() and not (root/'.heritage-schema').exists():
        return
    with table(root,name).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,delimiter=';',strict=True)
        if reader.fieldnames != TABLES[name].split():
            raise ValueError(f'{name}: check the headers and delimiter')
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'{name}:{reader.line_num} wrong number of fields')
            yield {k:v.strip() for k,v in row.items()}

def check_language(root):
    schema=root/'.heritage-schema'
    if schema.exists() and schema.read_text(encoding='ascii').strip()!=SCHEMA:
        raise ValueError('Unsupported .heritage-schema. Check UPGRADE.md.')
    marker=root/'.heritage-language'
    template=root/'view.html'
    recorded=marker.read_text(encoding='utf-8-sig').strip() if marker.is_file() else None
    legacy=None
    if template.is_file():
        with template.open(encoding='utf-8-sig') as f:
            tag=re.search(r'<html\s+lang="([a-z]+)"', f.read(1024))
            legacy=tag[1] if tag else None
    if (recorded is None and legacy is None) or any(
            x is not None and x!=LANGUAGE for x in (recorded,legacy)):
        raise ValueError('Workspace language mismatch or unknown. Check .heritage-language and view.html and use the matching edition.')


def branch(root,key):
    check_language(root)
    if not re.fullmatch('[a-z][a-z0-9-]{0,39}',key):
        raise ValueError('Start the branch key with a lowercase ASCII letter. Use lowercase letters, digits or hyphens after that.')
    team.token(key)
    folder=root/'03_Families'/key
    folder.mkdir()
    (folder/'journal.md').write_text(f"""# {key}

## Assignment
Date, researcher, IDs, place, years, volume, pages, first gap, candidates, cost of checking.

## Search and decisions
Query, variants, search route, coverage and gaps, quotation, mention and claim IDs, alternatives, H7 checks.

## Handoff
Requests, 👁 manual review, other branches, changes, where to resume.
""",encoding='utf8')
    for name in ('people','mentions','claims','evidence','review','requests',*EXTRA):
        with (folder/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerow(TABLES[name].split())

def sample(root):
    src='05_Documents/letter.txt'
    lines=['I, Orysia Likhtar, am the daughter of Marko Likhtar and Lada Rosynka.',
           'My brother Levko is the son of Marko Likhtar and Lada Rosynka.',
           'In 1912 I learned to weave.','I think Levko was already training in a workshop by then.']
    (root/src).write_text('\n'.join(lines),encoding='utf8')
    p=[('P1','Orysia Likhtar','Letter writer','yes'),('P2','Marko Likhtar','','yes'),
       ('P3','Lada Rosynka','','yes'),('P4','Levko Likhtar','','yes')]
    m=[]
    for i,(line,who,role,raw) in enumerate([(1,1,'daughter','Orysia Likhtar'),(1,2,'father','Marko Likhtar'),
        (1,3,'mother','Lada Rosynka'),(2,4,'son','Levko'),(2,2,'father','Marko Likhtar'),
        (2,3,'mother','Lada Rosynka'),(3,1,'writer','I'),(4,4,'apprentice?','Levko')],1):
        m.append((f'M{i}',f'E{line}',f'P{who}',role,raw,p[who-1][1],src,f'line {line}',lines[line-1],
                  'letter','clear','certain','as stated in the letter','AI · example','2026-01-01'))
    c=[]; e=[]
    for i,(who,parent,mid) in enumerate([(1,2,2),(1,3,3),(4,2,5),(4,3,6)],1):
        c.append((f'C{i}',f'P{who}','',('Father' if parent==2 else 'Mother')+' according to the letter — '+p[parent-1][1],
                  'confirmed',f'P{parent}','yes','Letter from Orysia, line '+('1' if who==1 else '2')))
        e.extend([(f'C{i}',f'M{mid}','support'),(f'C{i}','M1' if who==1 else 'M4','support')])
    c.extend([('C5','P1','1912','Orysia recalls learning to weave.','confirmed','','yes','Letter from Orysia, line 3'),
              ('C6','P4','c. 1912','Levko may have trained in a workshop.','hypothesis','','yes','Letter from Orysia, line 4')])
    e.extend([('C5','M7','support'),('C6','M8','support')])
    return dict(people=p,mentions=m,claims=c,evidence=e,
        review=[('HR1','M8','Which year does “then” refer to?','1912 or earlier','date of training','open','','','')],
        queue=[('K1','Reference pending','','','clarify','')],
        requests=[('R1','lantern','K1','P4','Example Town','1911–1913','training','C6','workshop apprentice register')],
        assignments=[('lantern','AI','letter','lines 1–4','done','HR1, R1')])

def init(root,demo):
    root.mkdir()
    for file in FILES:
        dest=root/file
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/file,dest)
    for folder in ('01_Tree','02_People','03_Families','04_Photos/originals','05_Documents/archive-books',
                   R,'06_Research/search-log',A,'08_Interviews','09_Backups','10_Inbox','11_Publications','12_Tools','wiki'):
        (root/folder).mkdir(parents=True,exist_ok=True)
    (root/'.gitignore').write_text('*\n',encoding='utf8')
    (root/'.heritage-schema').write_text(SCHEMA,encoding='ascii')
    (root/'.heritage-language').write_text(LANGUAGE,encoding='ascii')
    (root/'.heritage').write_text('demo' if demo else 'private',encoding='utf8')
    data=sample(root) if demo else {}
    for name in TABLES:
        save(root,name,data.get(name,[]))
    if demo:
        branch(root,'lantern')
        with (root/'03_Families/lantern/journal.md').open('a',encoding='utf8') as f:
            f.write('\n2026-01-01 · AI · Worked example. Undated letter by Orysia, calendar unknown. Read lines 1–4. C1–C4 reflect direct statements about her family. Single origin group “letter”. C6 depends on “I think” and “by then”. Check HR1 and follow up on R1.\n')
        show(root)
    print(root.resolve())


def audit(root):
    check_language(root)
    data={n:list(read(root,n)) for n in TABLES}
    def check(ok,msg):
        if not ok:
            raise ValueError(msg)
    def unique(name,field):
        rows=data[name]
        result={r[field]:r for r in rows}
        check(len({k.casefold() for k in result})==len(rows) and all(result),f'{name}: duplicate or empty {field}')
        return result
    people=unique('people','id')
    claims=unique('claims','id')
    mentions=unique('mentions','id')
    queue=unique('queue','key')
    unique('review','id')
    unique('requests','id')
    for field in ('url','archive_ref'):
        values=[r[field].casefold() if field=='archive_ref' else r[field] for r in queue.values()
                if r[field] and r[field]!='Reference pending']
        check(len(values)==len(set(values)),f'queue: duplicate {field}')
    for k,q in queue.items():
        check(q['status'] in ('clarify','pending','approved','received','hold'),k+' invalid queue status')
        if q['status']=='approved':
            check(q['url'].startswith('https://') and q['page'].startswith('https://') and
                  q['archive_ref'] not in ('','Reference pending'),k+' missing source details')
    for r in data['requests']:
        check(r['key'] in queue and r['person'] in people and all(r.values()),r['id']+' incomplete request')
    for name in ('people','claims'):
        for r in data[name]:
            check(r['show'] in ('','yes','no'),r['id']+' show')
    for k,p in people.items():
        check(p['name'],k+' missing name')
    for k,m in mentions.items():
        check(m['person'] in people and all(v for f,v in m.items() if f!='origin'),k+' incomplete mention')
        path=Path(m['source'])
        check(not path.anchor and '..' not in path.parts and ':' not in str(path)
              and (root/path).resolve().is_relative_to(root.resolve()) and (root/path).is_file(),k+' local source file missing or invalid')
    for h in data['review']:
        check(h['mention'] in mentions and h['question'] and h['status'] in ('open','closed'),h['id']+' invalid review')
        if h['status']=='closed':
            check(h['reviewer'] and h['date'] and h['decision'],h['id']+' missing human review decision')
    links=set()
    groups={k:set() for k in claims}
    against=set()
    for r in data['evidence']:
        c,m,s=r['claim'],r['mention'],r['stance']
        check(c in claims and m in mentions and s in ('support','oppose','context') and (c,m) not in links,
              f'evidence: {c} {m}')
        links.add((c,m))
        if s=='support' and mentions[m]['origin']:
            groups[c].add(mentions[m]['origin'])
        if s=='oppose':
            against.add(c)
    relations=unique('relationships','claim')
    decisions=unique('decisions','claim')
    for k,r in relations.items():
        check(k in claims and claims[k]['parent'] and r['kind'] in KINDS and r['basis'],
              k+' · relationships.csv · kind / basis')
    for k,r in decisions.items():
        check(k in claims and r['basis'] and r['revisit'],k+' · decisions.csv · basis / revisit')
    parents={k:set() for k in people}
    for k,c in claims.items():
        p,t,a=c['person'],c['status'],c['parent']
        check(p in people and c['text'] and t in (WORKING,'confirmed','hypothesis','disputed','rejected'),k+' invalid claim')
        check(not a or a in people,k+' unknown parent ID')
        check(any(x==k for x,_ in links),k+' no linked mentions')
        if t==WORKING:
            check(k in decisions and groups[k] and k not in against,k+' · decisions.csv / evidence')
        if a:
            check(a!=p,k+' · parent = person')
        if t=='confirmed':
            check(groups[k] and k not in against,k+' check source provenance or opposing evidence')
            if a and relations.get(k,{}).get('kind') not in ('guardian','step','other'):
                parents[p].add(a)
        if c['show']=='yes':
            check(people[p]['show']=='yes' and c['caption'] and t!='rejected' and
                  (not a or people[a]['show']=='yes'),k+' check sharing permissions and source caption')
        print(f"{k} · {t} · independent groups in support {len(groups[k])} · opposing evidence {int(k in against)}")
    seen=set()
    def visit(k,path):
        check(k not in path,k+' parentage cycle')
        if k not in seen:
            for a in parents[k]:
                visit(a,path|{k})
            seen.add(k)
    for k in people:
        visit(k,set())
    print('People',len(people),'· mentions',len(mentions),'· open questions',sum(r['status']=='open' for r in data['review']))
    return data

def album_assets(demo):
    folder=ROOT/'assets'
    names={'sans':'sans.woff2','sansUk':'sans-uk.woff2','serif':'serif.woff2','serifUk':'serif-uk.woff2'}
    if demo:
        names.update(orysia='orysia.jpg',family='family.jpg',letter='letter.jpg')
    result={}
    for key,name in names.items():
        mime='font/woff2' if name.endswith('.woff2') else 'image/jpeg'
        result[key]='data:'+mime+';base64,'+base64.b64encode((folder/name).read_bytes()).decode('ascii')
    result['licenses']=[(folder/name).read_text(encoding='utf8') for name in ASSETS if name.endswith('LICENSE.txt')]
    return result


THEMES = ('archive', 'generations')


def album_html(root, theme='archive'):
    if theme not in THEMES:
        raise ValueError('Unknown album theme')
    d=audit(root)
    people={r['id']:dict(id=r['id'],name=r['name'],bio=r['bio'],parents=[])
            for r in d['people'] if r['show']=='yes'}
    import excerpts
    images=excerpts.approved(root,d)
    kinds={r['claim']:r['kind'] for r in d['relationships']}
    events=[]
    for c in d['claims']:
        if c['show']!='yes':
            continue
        event=dict(person=c['person'],date=c['date'],text=c['text'],status=c['status'],source=c['caption'])
        if c['parent'] and c['status']=='confirmed':
            kind=kinds.get(c['id'],'unknown')
            event.update(kind=kind,relative=c['parent'])
            parents=people[c['person']]['parents']
            if kind in ('biological','adoptive','unknown') and c['parent'] not in parents:
                parents.append(c['parent'])
        if c['id'] in images:
            event['excerpt']=images[c['id']]
        events.append(event)
    obj=dict(title='Family Memories',demo=(root/'.heritage').read_text(encoding='utf8')=='demo',
             people=list(people.values()),events=events)
    obj['theme']=theme
    obj['assets']=album_assets(obj['demo'])
    html=(ROOT/'view.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(obj,ensure_ascii=False).replace('<',r'\u003c'))
    return html

def show(root, theme='archive'):
    import provenance
    check_language(root)
    provenance.assert_trusted_if_known(root)
    html=album_html(root, theme)
    dest=root/'11_Publications/album.html'
    with NamedTemporaryFile(dir=dest.parent,delete=False,mode='w',encoding='utf8',newline='\n') as f:
        f.write(html)
    Path(f.name).replace(dest)
    provenance.record_album(root, theme)
    print(dest)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    commands=parser.add_subparsers(dest='cmd',required=True)
    new=commands.add_parser('init')
    new.add_argument('folder',type=Path)
    new.add_argument('--demo',action='store_true')
    commands.add_parser('branch').add_argument('key')
    commands.add_parser('audit')
    commands.add_parser('show').add_argument('--theme', choices=THEMES, default='archive',
                                       help='Opening theme (default: archive)')
    get=commands.add_parser('fetch')
    get.add_argument('key')
    get.add_argument('host')
    for action in ('take','submit','release'):
        sub=commands.add_parser(action)
        sub.add_argument('branch')
        sub.add_argument('owner')
    commands.add_parser('verify').add_argument('path',type=Path)
    args=parser.parse_args()
    root=args.root.resolve()
    if args.cmd=='init':
        return init(args.folder,args.demo)
    if not (root/'.heritage').is_file():
        raise ValueError('Run init first, then switch to the new folder')
    check_language(root)
    if args.cmd in ('take','submit','release'):
        return team.run(root,args.cmd,args.branch,args.owner)
    if args.cmd=='verify':
        return team.verify(args.path)
    if args.cmd=='branch':
        branch(root,args.key)
    elif args.cmd=='show':
        show(root, args.theme)
    elif args.cmd=='audit':
        audit(root)
    else:
        import fetch
        audit(root)
        print(fetch.fetch(root,args.key,args.host))

if __name__=='__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    try:
        main()
    except (ValueError,OSError,RuntimeError,csv.Error) as exc:
        sys.exit(f'Stopped · {exc}')
