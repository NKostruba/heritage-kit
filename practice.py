"""Practice case. All records are fictional."""
import argparse
import csv
import sys
from pathlib import Path
import kit

SOURCE = '05_Documents/K9.txt'
LINES = [
    'Training archive, Twin Towers village, register K9. Dates as written. Calendar unspecified.',
    'Frame 8, leaf 4v. Birth 17. Lev Snip, born 11 Feb 1904, baptized 13 Feb. Parents Roman Snip and Nina. Godfather Danylo Snip.',
    'Frame 9, leaf 5r. Birth 17. Lev Snip, born 19 Feb 1904, baptized 21 Feb. Parents Danylo Snip and M[?]la.',
    'Frame 20. Index copied from K9. Lev Snip, son of Roman, 17, leaf 4v.',
    'Frame 32, leaf 16v. Burial 1. Lev, son of Roman Snip and Nina, 10 months. Died 30 Dec 1904, buried 2 Jan 1905.',
    'Frame 56, leaf 28v. Marriage 6, 25 Feb 1925. Groom Lev Danylovych Snip, 21. Origin unstated. Bride column outside the excerpt.'
]
CONFIRMED, MAYBE, REJECTED = 'confirmed', 'hypothesis', 'rejected'
YES, NO = 'support', 'oppose'
NAMES = ['Lev Snip · leaf 4v', 'Roman Snip', 'Nina',
         'Danylo Snip · godfather', 'Lev Snip · leaf 5r',
         'Danylo Snip · father', 'M[?]la', 'Lev Danylovych Snip · groom']
ROLES = [
    (2,1,'child','Lev Snip'),(2,2,'father','Roman Snip'),
    (2,3,'mother','Nina'),(2,4,'godfather','Danylo Snip'),
    (3,5,'child','Lev Snip'),(3,6,'father','Danylo Snip'),
    (3,7,'mother','M[?]la'),(4,1,'index','Lev Snip'),
    (4,2,'father','Roman'),(5,1,'deceased','Lev'),
    (5,2,'father','Roman Snip'),(5,3,'mother','Nina'),
    (6,8,'groom','Lev Danylovych Snip')]

def make(root, solved):
    kit.init(root,False)
    (root/'.heritage').write_text('demo',encoding='utf8')
    (root/'.practice-k9').write_text('K9',encoding='utf8')
    (root/SOURCE).write_text('\n'.join(LINES)+'\n',encoding='utf8')
    people=[(f'P{i}',name,'','no') for i,name in enumerate(NAMES,1)]
    events={2:'B8',3:'B9' if solved else 'B8',4:'B8',5:'D32',6:'W56'}
    mentions=[]
    for i,(line,p,role,raw) in enumerate(ROLES,1):
        origin='B8' if line==4 and solved else {2:'B8',3:'B9',4:'IDX',5:'D32',6:'W56'}[line]
        mentions.append((f'M{i}',events[line],f'P{p}',role,raw,NAMES[p-1],SOURCE,f'line {line}',
                         LINES[line-1],origin,'?' if i==7 else 'clear',
                         'probable' if line==5 else 'within entry',
                         'as recorded','exercise author','2026-01-01'))
    claims=[
        ('C1','P1','1904-02-11','Roman is named as the father.',CONFIRMED,'P2','no',''),
        ('C2','P1','1904-12-30' if solved else '1905-01-02','Death date of the first Lev.',MAYBE,'','no',''),
        ('C3','P8','1925-02-25','The groom is P5.',MAYBE if solved else CONFIRMED,'','no',''),
        ('C4','P8','1925-02-25','The groom is P1.',REJECTED if solved else MAYBE,'','no',''),
        ('C5','P4','','The godfather is the father in the second entry.',MAYBE if solved else CONFIRMED,'','no','')]
    evidence=[('C1','M2',YES),('C1','M9',YES),('C2','M10',YES),('C3','M13',YES),('C3','M5',YES),
              ('C3','M6',YES),('C4','M1','context'),('C4','M13',NO),('C4','M10',NO),('C5','M4',YES),('C5','M6',YES)]
    review=[('HR7','M7','What is the second letter?','i / y / other',
             'Marriage search','open','','','')]
    queue=[('K10','Reference pending','','','clarify','')]
    requests=[('R1','towers','K10','P8','Twin Towers','1925','marriage 6','C3',
               'Application showing date and place of birth')]
    for name,rows in dict(people=people,mentions=mentions,claims=claims,evidence=evidence,review=review,
                          queue=queue,requests=requests).items():
        with kit.table(root,name).open('a',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerows(rows)
    kit.branch(root,'towers')
    with (root/'03_Families/towers/journal.md').open('a',encoding='utf8') as f:
        f.write('\nK9 · 2026-01-01 · Synthetic exercise, lines 2–6. See PRACTICE.md.\n')
    print('Reference' if solved else 'Draft with errors',root)

def check(root):
    if (root/'.practice-k9').read_text(encoding='utf8')!='K9':
        raise ValueError('K9')
    d=kit.audit(root)
    m,c,h=({r['id']:r for r in d[name]} for name in ('mentions','claims','review'))
    tests=[
        (set(m)=={f'M{i}' for i in range(1,14)} and set(c)=={f'C{i}' for i in range(1,6)} and
         all(m[f'M{i}']['person']==f'P{p}' for i,(_,p,_,_) in enumerate(ROLES,1)),
         'Keep 13 roles, all claims and separate IDs.'),
        (all(m[f'M{i}']['event']==('B8' if line in (2,4) else {3:'B9',5:'D32',6:'W56'}[line])
             for i,(line,*_) in enumerate(ROLES,1)),'Compare entry numbers and leaves.'),
        (all(m[f'M{i}']['origin']==m[f'M{i}']['event'] for i in range(1,14)),
         'Where did the index come from?'),
        (c['C2']['date']=='1904-12-30' and c['C2']['status']==MAYBE,'Separate death from burial.'),
        (c['C3']['status']==MAYBE and c['C4']['status']==REJECTED,'Compare both candidates for the groom.'),
        (c['C5']['status']==MAYBE,'Is the godfather’s name sufficient?'),
        (h['HR7']['status']=='open' and h['HR7']['mention']=='M7','Keep the ambiguity for human review.')]
    for ok,msg in tests:
        print('OK' if ok else '→',msg)
    if not all(ok for ok,_ in tests):
        raise SystemExit(1)

if __name__=='__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['start','check','solution'])
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    try:
        if args.action=='check':
            check(args.folder)
        else:
            make(args.folder,args.action=='solution')
    except (OSError,ValueError,KeyError,csv.Error) as exc:
        sys.exit(f'K9 · {exc}')
