"""Навчальна справа. Усі записи вигадані."""
import argparse
import csv
import sys
from pathlib import Path
import kit

SOURCE = '05_Documents/K9.txt'
LINES = [
    'Навчальний архів, село Дві Вежі, книга K9. Дати як записано. Стиль невідомий.',
    'Кадр 8, арк. 4 зв. Народження №17. Лев Сніп, нар. 11.02.1904, хр. 13.02. Батьки Роман Сніп і Ніна. Хрещений Данило Сніп.',
    'Кадр 9, арк. 5. Народження №17. Лев Сніп, нар. 19.02.1904, хр. 21.02. Батьки Данило Сніп і М[?]ла.',
    'Кадр 20. Покажчик з книги K9. Лев Сніп, син Романа, №17, арк. 4 зв.',
    'Кадр 32, арк. 16 зв. Поховання №1. Лев, син Романа Снопа і Ніни, 10 місяців. Помер 30.12.1904, похований 02.01.1905.',
    'Кадр 56, арк. 28 зв. Шлюб №6, 25.02.1925. Наречений Лев Данилович Сніп, 21 рік. Походження не вказано. Графа нареченої поза фрагментом.'
]
CONFIRMED, MAYBE, REJECTED = 'підтверджено', 'версія', 'відхилено'
YES, NO = 'за', 'проти'
NAMES = ['Лев Сніп · арк. 4 зв.', 'Роман Сніп', 'Ніна',
         'Данило Сніп · хрещений', 'Лев Сніп · арк. 5',
         'Данило Сніп · батько', 'М[?]ла', 'Лев Данилович Сніп · наречений']
ROLES = [
    (2,1,'дитина','Лев Сніп'),(2,2,'батько','Роман Сніп'),
    (2,3,'мати','Ніна'),(2,4,'хрещений','Данило Сніп'),
    (3,5,'дитина','Лев Сніп'),(3,6,'батько','Данило Сніп'),
    (3,7,'мати','М[?]ла'),(4,1,'покажчик','Лев Сніп'),
    (4,2,'батько','Романа'),(5,1,'померлий','Лев'),
    (5,2,'батько','Романа Снопа'),(5,3,'мати','Ніни'),
    (6,8,'наречений','Лев Данилович Сніп')]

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
        mentions.append((f'M{i}',events[line],f'P{p}',role,raw,NAMES[p-1],SOURCE,f'рядок {line}',
                         LINES[line-1],origin,'?' if i==7 else 'певне',
                         'імовірна' if line==5 else 'у межах запису',
                         'за текстом','автор вправи','2026-01-01'))
    claims=[
        ('C1','P1','1904-02-11','Роман записаний батьком.',CONFIRMED,'P2','no',''),
        ('C2','P1','1904-12-30' if solved else '1905-01-02','Дата смерті першого Лева.',MAYBE,'','no',''),
        ('C3','P8','1925-02-25','Наречений є P5.',MAYBE if solved else CONFIRMED,'','no',''),
        ('C4','P8','1925-02-25','Наречений є P1.',REJECTED if solved else MAYBE,'','no',''),
        ('C5','P4','','Хрещений є батьком з другого акта.',MAYBE if solved else CONFIRMED,'','no','')]
    evidence=[('C1','M2',YES),('C1','M9',YES),('C2','M10',YES),('C3','M13',YES),('C3','M5',YES),
              ('C3','M6',YES),('C4','M1','контекст'),('C4','M13',NO),('C4','M10',NO),('C5','M4',YES),('C5','M6',YES)]
    review=[('HR7','M7','Яка друга літера?','і / и / інша',
             'Пошук шлюбу','open','','','')]
    queue=[('K10','Уточнити шифр','','','clarify','')]
    requests=[('R1','towers','K10','P8','Дві Вежі','1925','шлюб №6','C3',
               'Заява з датою й місцем народження')]
    for name,rows in dict(people=people,mentions=mentions,claims=claims,evidence=evidence,review=review,
                          queue=queue,requests=requests).items():
        with kit.table(root,name).open('a',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,delimiter=';').writerows(rows)
    kit.branch(root,'towers')
    with (root/'03_Families/towers/journal.md').open('a',encoding='utf8') as f:
        f.write('\nK9 · 2026-01-01 · Умовна вправа, рядки 2–6. Див. PRACTICE.md.\n')
    print('Еталон' if solved else 'Чернетка з помилками',root)

def check(root):
    if (root/'.practice-k9').read_text(encoding='utf8')!='K9':
        raise ValueError('K9')
    d=kit.audit(root)
    m,c,h=({r['id']:r for r in d[name]} for name in ('mentions','claims','review'))
    tests=[
        (set(m)=={f'M{i}' for i in range(1,14)} and set(c)=={f'C{i}' for i in range(1,6)} and
         all(m[f'M{i}']['person']==f'P{p}' for i,(_,p,_,_) in enumerate(ROLES,1)),
         'Збережіть 13 ролей, усі тези й окремі ID.'),
        (all(m[f'M{i}']['event']==('B8' if line in (2,4) else {3:'B9',5:'D32',6:'W56'}[line])
             for i,(line,*_) in enumerate(ROLES,1)),'Звірте номери та аркуші.'),
        (all(m[f'M{i}']['origin']==m[f'M{i}']['event'] for i in range(1,14)),
         'Звідки переписано покажчик?'),
        (c['C2']['date']=='1904-12-30' and c['C2']['status']==MAYBE,'Розділіть смерть і поховання.'),
        (c['C3']['status']==MAYBE and c['C4']['status']==REJECTED,'Перевірте обох кандидатів у наречені.'),
        (c['C5']['status']==MAYBE,'Чи достатньо імені хрещеного?'),
        (h['HR7']['status']=='open' and h['HR7']['mention']=='M7','Залиште сумнів людині.')]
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
