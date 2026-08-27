#!/usr/bin/env python3
# auto-action 기법 별도 트랙 — 이벤트 로그에서 turn 매핑해 auto_actions.csv 생성
import json, glob, os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
def norm(s): return ''.join((s or '').split())[:80]

rows=[]
for f in sorted(glob.glob(os.path.join(HERE,'ideation-log_*스캐폴딩.json'))):
    d=json.load(open(f,encoding='utf-8'))
    name=os.path.basename(f).split('_')[1]
    ch=d['chat_history']
    tmap={norm(m['text']):i for i,m in enumerate(ch,1) if m['role']=='assistant'}
    for e in d['events']:
        if e['event_type']!='auto_action_triggered': continue
        p=e.get('payload',{})
        ti=tmap.get(norm(p.get('text','')))
        rows.append({'participant':name,'condition':'스캐폴딩','turn_index':ti,
                     'auto_function':p.get('function'),
                     'elapsed_seconds':e.get('elapsed_seconds')})

rows.sort(key=lambda r:(r['participant'], r['turn_index'] or 0))
with open(os.path.join(HERE,'auto_actions.csv'),'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.DictWriter(fp,fieldnames=['participant','condition','turn_index','auto_function','elapsed_seconds'])
    w.writeheader(); w.writerows(rows)

from collections import Counter
print('총 auto-action:', len(rows))
print('기법별:', dict(Counter(r['auto_function'] for r in rows)))
print('참가자별:', dict(Counter(r['participant'] for r in rows)))
print('→ auto_actions.csv')
