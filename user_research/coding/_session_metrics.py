#!/usr/bin/env python3
# Phase 4 — 세션별 행동 정량 지표. turns(전 12세션) + JSON 이벤트/그래프(10세션).
import json, glob, os, csv, re, statistics as st
from collections import Counter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # user_research
LOG=os.path.join(ROOT,'log'); HERE=os.path.dirname(os.path.abspath(__file__))

turns=json.load(open(os.path.join(LOG,'turns.json'),encoding='utf-8'))
# index turns by (participant, condition)
from collections import defaultdict
T=defaultdict(list)
for r in turns: T[(r['participant'],r['condition'])].append(r)

# JSON logs by (participant, condition)
J={}
for f in glob.glob(os.path.join(LOG,'ideation-log_*.json')):
    d=json.load(open(f,encoding='utf-8'))
    base=os.path.basename(f)
    m=re.match(r'ideation-log_(.+?)_(스캐폴딩|일반)\.',base)
    J[(m.group(1),m.group(2))]=d

def mode_switches(events):
    seq=[e.get('mode') for e in events if e.get('mode')]
    return sum(1 for a,b in zip(seq,seq[1:]) if a!=b)

rows=[]
for key in sorted(T.keys()):
    p,c=key
    tr=T[key]
    u=[t for t in tr if t['role']=='user']
    a=[t for t in tr if t['role']=='assistant']
    fmt=tr[0]['source_format']
    row={'participant':p,'condition':c,'source_format':fmt,
         'n_total':len(tr),'n_user':len(u),'n_ai':len(a),
         'user_len_mean':round(st.mean([t['char_len'] for t in u]),1) if u else '',
         'user_len_med':int(st.median([t['char_len'] for t in u])) if u else '',
         'ai_len_mean':round(st.mean([t['char_len'] for t in a]),1) if a else '',
         'ai_q_share':round(sum(1 for t in a if '?' in t['text'])/len(a),2) if a else ''}
    d=J.get(key)
    if d:
        ev=d['events']; g=d.get('graph',{})
        nt=Counter(n.get('type') for n in g.get('nodes',[]))
        evc=Counter(e['event_type'] for e in ev)
        acc=evc.get('node_candidate_accepted',0); dis=evc.get('node_candidate_dismissed',0)
        auto=[e['payload'].get('function') for e in ev if e['event_type']=='auto_action_triggered']
        autoc=Counter(auto)
        dur=d.get('duration_seconds')
        row.update({
            'duration_sec':dur,
            'sec_per_turn':round(dur/len(tr),1) if dur and tr else '',
            'final_mode':d.get('final_mode'),
            'n_mode_switches':mode_switches(ev),
            'n_nodes':len(g.get('nodes',[])),'n_edges':len(g.get('edges',[])),
            'node_idea':nt.get('idea',0),'node_question':nt.get('question',0),
            'node_assumption':nt.get('assumption',0),'node_constraint':nt.get('constraint',0),
            'node_cluster':nt.get('cluster',0),
            'cand_accept':acc,'cand_dismiss':dis,
            'cand_accept_rate':round(acc/(acc+dis),2) if (acc+dis) else '',
            'auto_total':len(auto),
            'auto_scamper':autoc.get('scamper',0),'auto_blind_spot':autoc.get('blind_spot_check',0),
            'auto_challenger':autoc.get('challenger',0),'auto_clustering':autoc.get('clustering',0),
        })
    else:  # txt — 이벤트/그래프 없음
        for k in ['duration_sec','sec_per_turn','final_mode','n_mode_switches','n_nodes','n_edges',
                  'node_idea','node_question','node_assumption','node_constraint','node_cluster',
                  'cand_accept','cand_dismiss','cand_accept_rate','auto_total',
                  'auto_scamper','auto_blind_spot','auto_challenger','auto_clustering']:
            row[k]='NA'
    rows.append(row)

cols=['participant','condition','source_format','duration_sec','sec_per_turn',
      'n_total','n_user','n_ai','user_len_mean','user_len_med','ai_len_mean','ai_q_share',
      'final_mode','n_mode_switches','n_nodes','n_edges',
      'node_idea','node_question','node_assumption','node_constraint','node_cluster',
      'cand_accept','cand_dismiss','cand_accept_rate',
      'auto_total','auto_scamper','auto_blind_spot','auto_challenger','auto_clustering']
with open(os.path.join(HERE,'session_metrics.csv'),'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.DictWriter(fp,fieldnames=cols); w.writeheader(); w.writerows(rows)
print('session_metrics.csv 생성:', len(rows),'세션')
