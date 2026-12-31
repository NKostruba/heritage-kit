"""Кооперація на одному живому файловому ресурсі з атомарним mkdir."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

FILES = ['journal.md','people.csv','mentions.csv','claims.csv','evidence.csv','review.csv','requests.csv','relationships.csv','decisions.csv']

def token(value):
    if not re.fullmatch('[a-z][a-z0-9-]{0,39}',value) or re.fullmatch('con|prn|aux|nul|com[0-9]|lpt[0-9]',value):
        raise ValueError('Потрібен короткий ключ малими латинськими літерами, далі можливі цифри й дефіси')
    return value

def run(root,action,key,owner):
    folder=root/'03_Families'/token(key)
    owner=token(owner)
    lock=folder/'.busy'
    who=lock/'owner.txt'
    now=datetime.now(timezone.utc).isoformat()
    if action=='take':
        lock.mkdir()
        who.write_text(owner+'\n'+now,encoding='utf8')
        print(key,owner,now)
        return
    if who.read_text(encoding='utf8').splitlines()[0]!=owner:
        raise ValueError('Гілка закріплена за іншим учасником')
    if action=='submit':
        files=[n for n in FILES if n not in ('relationships.csv','decisions.csv') or (folder/n).exists()]
        snapshot={n:(folder/n).read_text(encoding='utf-8-sig') for n in files}
        if any((folder/n).read_text(encoding='utf-8-sig')!=v for n,v in snapshot.items()):
            raise RuntimeError('Паралельне редагування. Повторіть після звірки')
        path=folder/'handoffs'/uuid4().hex
        path.mkdir(parents=True)
        body=json.dumps(dict(branch=key,owner=owner,utc=now,files=snapshot),ensure_ascii=False,indent=2).encode()
        (path/'packet.json').write_bytes(body)
        if (path/'packet.json').read_bytes()!=body:
            raise RuntimeError('Помилка передачі')
        checksum=hashlib.sha256(body).hexdigest()
        (path/'READY').write_text(checksum,encoding='ascii')
        print(path,checksum)
    elif action=='release':
        lock.rename(folder/('.done-'+uuid4().hex))
        print('Звільнено',key)

def verify(path):
    body=(path/'packet.json').read_bytes()
    if hashlib.sha256(body).hexdigest()!=(path/'READY').read_text(encoding='ascii'):
        raise ValueError('Пакет змінився')
    packet=json.loads(body)
    print(packet['branch'],packet['owner'],packet['utc'],list(packet['files']))
