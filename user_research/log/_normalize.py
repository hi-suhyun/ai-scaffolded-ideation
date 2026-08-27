#!/usr/bin/env python3
# Phase 0 — 12개 세션을 통합 턴 테이블로 정규화한다.
# 산출물: turns.csv, turns.json, sessions_meta.csv
import json, glob, os, csv, re

HERE = os.path.dirname(os.path.abspath(__file__))

# 참여자별 조건/포맷 정의 (TXT 2개는 별도 파서)
JSON_FILES = sorted(glob.glob(os.path.join(HERE, 'ideation-log_*.json')))
TXT_SOMI = os.path.join(HERE, 'ideation-log_소미건_일반.txt')
TXT_HWANG = os.path.join(HERE, 'ideation-log_황지웅_일반.txt')

COND_KO = {'experimental': '스캐폴딩', 'baseline': '일반'}

def parse_name_cond(fname):
    # ideation-log_김기환_스캐폴딩.json -> (김기환, 스캐폴딩)
    base = os.path.basename(fname)
    m = re.match(r'ideation-log_(.+?)_(스캐폴딩|일반)\.', base)
    return m.group(1), m.group(2)

rows = []        # 턴 테이블
meta = []        # 세션 메타

def add_turn(participant, cond_ko, turn_idx, role, text, fmt):
    text = (text or '').strip()
    rows.append({
        'participant': participant,
        'condition': cond_ko,
        'turn_index': turn_idx,
        'role': role,
        'char_len': len(text),
        'text': text,
        'source_format': fmt,
    })

# ---- 1) JSON 10개 ----
for f in JSON_FILES:
    name, cond_ko = parse_name_cond(f)
    d = json.load(open(f, encoding='utf-8'))
    ch = d.get('chat_history', [])
    nu = na = 0
    for i, m in enumerate(ch, 1):
        role = m.get('role')
        add_turn(name, cond_ko, i, role, m.get('text', ''), 'json')
        if role == 'user': nu += 1
        elif role == 'assistant': na += 1
    meta.append({'participant': name, 'condition': cond_ko, 'source_format': 'json',
                 'condition_raw': d.get('condition'),
                 'n_user': nu, 'n_assistant': na, 'n_total': len(ch),
                 'duration_sec': d.get('duration_seconds'),
                 'final_mode': d.get('final_mode')})

# ---- 2) 소미건 일반 TXT (유저: 라벨만, AI는 블록 본문) ----
def parse_somi(path, name='소미건', cond_ko='일반'):
    lines = open(path, encoding='utf-8').read().split('\n')
    turns = []  # (role, text)
    cur_role = None
    buf = []
    def flush():
        if cur_role is not None:
            t = '\n'.join(buf).strip()
            if t:
                turns.append((cur_role, t))
    for ln in lines:
        m = re.match(r'^유저\s*:\s*(.*)$', ln)
        if m:
            flush()
            cur_role = 'user'
            buf = [m.group(1)]
            # 유저 발화 한 줄로 끝 -> 다음 줄부터 assistant
            # flush user immediately, then start assistant accumulation
            turns.append(('user', m.group(1).strip()))
            cur_role = 'assistant'
            buf = []
        else:
            buf.append(ln)
    flush()
    # dedupe: user turn was appended directly; assistant buffer follows
    # 위 로직은 user를 즉시 append하고 cur_role을 assistant로 두므로 flush는 assistant만 처리
    return turns

# ---- 3) 황지웅 일반 TXT (유저:/AI: 라벨) ----
def parse_hwang(path, name='황지웅', cond_ko='일반'):
    lines = open(path, encoding='utf-8').read().split('\n')
    turns = []
    cur_role = None
    buf = []
    def flush():
        if cur_role is not None:
            t = '\n'.join(buf).strip()
            if t:
                turns.append((cur_role, t))
    for ln in lines:
        mu = re.match(r'^유저\s*:\s*(.*)$', ln)
        ma = re.match(r'^AI\s*:\s*(.*)$', ln)
        if mu:
            flush(); cur_role = 'user'; buf = [mu.group(1)]
        elif ma:
            flush(); cur_role = 'assistant'; buf = [ma.group(1)]
        else:
            buf.append(ln)
    flush()
    return turns

for parser, path, name in [(parse_somi, TXT_SOMI, '소미건'), (parse_hwang, TXT_HWANG, '황지웅')]:
    turns = parser(path)
    nu = na = 0
    for i, (role, text) in enumerate(turns, 1):
        add_turn(name, '일반', i, role, text, 'txt')
        if role == 'user': nu += 1
        else: na += 1
    meta.append({'participant': name, 'condition': '일반', 'source_format': 'txt',
                 'condition_raw': 'baseline(external?)',
                 'n_user': nu, 'n_assistant': na, 'n_total': len(turns),
                 'duration_sec': None, 'final_mode': None})

# ---- write outputs ----
turn_cols = ['participant', 'condition', 'turn_index', 'role', 'char_len', 'text', 'source_format']
with open(os.path.join(HERE, 'turns.csv'), 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.DictWriter(fp, fieldnames=turn_cols)
    w.writeheader(); w.writerows(rows)

with open(os.path.join(HERE, 'turns.json'), 'w', encoding='utf-8') as fp:
    json.dump(rows, fp, ensure_ascii=False, indent=1)

meta_cols = ['participant', 'condition', 'source_format', 'condition_raw',
             'n_user', 'n_assistant', 'n_total', 'duration_sec', 'final_mode']
with open(os.path.join(HERE, 'sessions_meta.csv'), 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.DictWriter(fp, fieldnames=meta_cols)
    w.writeheader(); w.writerows(meta)

# ---- console summary ----
print('총 세션:', len(meta), '| 총 턴:', len(rows))
print()
print(f"{'참여자':<8}{'조건':<10}{'fmt':<6}{'user':>5}{'asst':>5}{'tot':>5}")
for m in sorted(meta, key=lambda x: (x['participant'], x['condition'])):
    print(f"{m['participant']:<8}{m['condition']:<10}{m['source_format']:<6}"
          f"{m['n_user']:>5}{m['n_assistant']:>5}{m['n_total']:>5}")
