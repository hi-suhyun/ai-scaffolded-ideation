#!/usr/bin/env python3
# 검토 패치: is_option_answer 전수 재판정 + 세션파일·요약 재생성
# (codes_all과 final_move_code는 직교 — codes_all은 그 턴의 모든 move를 보존, dedup 안 함)
import csv, os
from collections import Counter, defaultdict
HERE=os.path.dirname(os.path.abspath(__file__))
MASTER=os.path.join(HERE,'coded_turns_master.csv')
SESS=os.path.join(HERE,'sessions')

# --- is_option_answer = TRUE 집합 (직전 AI 명시 선택지를 유저가 취한 턴) ---
TRUE_SET={
 ('김기환','스캐폴딩','15'),
 ('박재성','스캐폴딩','3'),('박재성','스캐폴딩','7'),('박재성','스캐폴딩','9'),
 ('이윤주','스캐폴딩','3'),('이윤주','스캐폴딩','5'),('이윤주','스캐폴딩','7'),
 ('이윤주','스캐폴딩','9'),('이윤주','스캐폴딩','11'),
 ('한예진','스캐폴딩','3'),('한예진','스캐폴딩','12'),
 ('황지웅','스캐폴딩','5'),
 ('김기환','일반','3'),('김기환','일반','13'),
 ('박재성','일반','11'),
 ('소미건','일반','13'),
 ('이윤주','일반','5'),('이윤주','일반','15'),
}

def split_codes(s):
    return [c.strip() for c in (s or '').replace(',',';').split(';') if c.strip()]

rows=list(csv.DictReader(open(MASTER,encoding='utf-8-sig')))
cols=list(rows[0].keys())

n_io=0
for r in rows:
    k=(r['participant'],r['condition'],str(r['turn_index']))
    if r['role']=='user':
        new='TRUE' if k in TRUE_SET else 'FALSE'
        if (r.get('is_option_answer') or '').strip().upper()!=new: n_io+=1
        r['is_option_answer']=new
        r['final_move_code']=''  # 유저는 비움
    else:  # assistant
        r['is_option_answer']=''
        # codes_all은 그대로 보존 (final_move와 직교). primary 포함만 보장.
        codes=split_codes(r['codes_all'])
        pri=(r.get('primary_code') or '').strip()
        if pri and pri not in codes: codes.insert(0,pri)
        r['codes_all']=';'.join(codes)
    # 코더 표기 (is_option 재판정분)
    if 'claude-review' not in (r.get('coder') or ''):
        r['coder']=(r.get('coder') or 'codex')+'+claude-review'

# write master
with open(MASTER,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.DictWriter(fp,fieldnames=cols); w.writeheader(); w.writerows(rows)

# regenerate session files
os.makedirs(SESS,exist_ok=True)
bysess=defaultdict(list)
for r in rows: bysess[(r['participant'],r['condition'])].append(r)
for (p,c),rs in bysess.items():
    rs.sort(key=lambda r:int(r['turn_index']))
    with open(os.path.join(SESS,f'{p}_{c}_coded.csv'),'w',newline='',encoding='utf-8-sig') as fp:
        w=csv.DictWriter(fp,fieldnames=cols); w.writeheader(); w.writerows(rs)

# regenerate summary
summ=Counter((r['participant'],r['condition'],r['role'],r['primary_code']) for r in rows)
with open(os.path.join(HERE,'coding_summary.csv'),'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['participant','condition','role','primary_code','count'])
    for (p,c,ro,pc),n in sorted(summ.items()): w.writerow([p,c,ro,pc,n])

n_true=sum(1 for r in rows if r.get('is_option_answer')=='TRUE')
print(f'is_option_answer 변경: {n_io}건 (최종 TRUE={n_true})')
print('codes_all 보존(dedup 없음). master/세션/요약 재생성 완료')
