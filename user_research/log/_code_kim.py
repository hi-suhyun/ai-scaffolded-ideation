#!/usr/bin/env python3
# Phase 3 샘플 코딩 — 김기환 2조건. 코드북 v3 적용.
import json, csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
turns = json.load(open(os.path.join(HERE,'turns.json'), encoding='utf-8'))

# (condition, turn_index) -> dict(primary, codes_all, final_move, opt, memo)
C = {}
def add(cond, t, primary, codes, final, opt, memo):
    C[(cond,t)] = dict(primary=primary, codes=codes, final=final, opt=opt, memo=memo)

# ===== 일반 (baseline) =====
b='일반'
add(b,1,'U-PD','U-PD','', 'FALSE','팀플 눈치 문제로 세션 개시 — 문제 상황 진술')
add(b,2,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','해결책 4종 즉시 제시 후 "어느 순간?" 3택으로 종료')
add(b,3,'U-PD','U-PD','','TRUE','AI 3택 중 "일 분배"를 골라 문제를 역할분담으로 좁힘')
add(b,4,'AI-SOL','AI-SOL','AI-REF','','역할분담 해결책 제시, 팀정보 요청으로 종료')
add(b,5,'U-ID','U-ID','','FALSE','AI 질문 대신 자기 아이디어(슬랙 파이프라인 최적화) 제시')
add(b,6,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','슬랙 설계 제시, "슬랙 vs 카톡/디스코드" 2택 종료')
add(b,7,'U-ID','U-ID','','FALSE','자기 아이디어(AI 체크리스트 자동 역할추천) 제시')
add(b,8,'AI-SOL','AI-SOL','AI-REF','','체크리스트/추천로직 제시, 팀정보 요청 종료')
add(b,9,'U-SR','U-SR','','FALSE','기획안 위해 "추가 고려사항" 생성 요청 (IR 경계, 생성요청이라 SR)')
add(b,10,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','고려사항 8종 제시, "봇 형태" 2택 종료')
add(b,11,'U-ID','U-ID','','FALSE','자기 아이디어(주기적 체크인 관리) 제시')
add(b,12,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','체크인 설계 제시, "예민/거부감" 2택 종료')
add(b,13,'U-PD','U-AC;U-PD','','TRUE','AI질문에 답(예민X)하며 목표를 "속도"로 규정')
add(b,14,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','속도형 설계 제시, "빡센관리 vs 최소개입" 2택 종료')
add(b,15,'U-IR','U-IR','','FALSE','슬랙 플러그인 구현 가능성 질의')
add(b,16,'AI-ANS','AI-ANS;AI-REF','AI-REF','','구현방식 설명(Workflow/Bolt), 코딩능력/권한 확인 종료')
add(b,17,'U-PV','U-PV;U-ID','','FALSE','초점을 역할분담→갈등관리로 전환 + 개입 방식 제안 (두 행위 공존)')
add(b,18,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','탐지-권고-중재 제시, "공개채널 vs DM" 2택 종료')
add(b,19,'U-ID','U-ID','','FALSE','새 아이디어(맥락이탈 경고 기능) 제시')
add(b,20,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','전송전 제안 설계, "채널전체 vs 특정채널" 2택 종료')
add(b,21,'U-SR','U-SR','','FALSE','산출물(설문 문항) 생성 요청')
add(b,22,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','설문 문항 제시, "팀원용 vs 팀장용" 2택 종료')
add(b,23,'U-SR','U-SR','','FALSE','역할분담 주제 설문 요청')
add(b,24,'AI-SOL','AI-SOL','AI-REF','','역할분담 설문 제시, 팀규모/역할종류 요청 종료')
add(b,25,'U-PV','U-PV;U-ID','','FALSE','설문 방식 기각, 자유대화 기반 직무배정으로 전환')
add(b,26,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','자유대화→배정 흐름 제시, "백로그 유무" 2택 종료')
add(b,27,'U-IR','U-IR','','FALSE','전체 기능 통합 구현 가능성 질의')
add(b,28,'AI-ANS','AI-ANS;AI-DIV','AI-DIV','','통합 가능 설명+MVP, "1순위 기능" 4택 종료')
add(b,29,'U-PV','U-PV','','FALSE','플랫폼을 슬랙→디스코드로 전환')
add(b,30,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','디스코드 구성 제시, "내부관리 vs 외부연동" 2택 종료')
add(b,31,'U-SR','U-SR','','FALSE','대안 제시 요청')
add(b,32,'AI-SOL','AI-SOL;AI-DIV','AI-DIV','','3대안 제시, "사전차단/사후정리/구조예방" 3택 종료')

# ===== 스캐폴딩 (experimental) =====
s='스캐폴딩'
add(s,1,'U-SR','U-SR','','FALSE','해결책 요청으로 개시')
add(s,2,'AI-DIV','AI-REF;AI-DIV','AI-REF','','해결책 보류·프레임 흔들기, 접근 3방향(환경/SW/심리) 제시 후 상황묘사 요청')
add(s,3,'U-PD','U-PD','','FALSE','문제를 "시간대"로 규정 (개방형 요청에 응답)')
add(s,4,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"시간대"를 전환구간으로 재구성, 3택 종료')
add(s,5,'U-PD','U-PD','','FALSE','문제 경계 재설정(누워서 OK, 새벽3-4시가 문제)')
add(s,6,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"문제" 정의 흔들기(왜 문제인가 4분기), A/B 2택 종료')
add(s,7,'U-AC','U-AC','','FALSE','단순 동의("맞아"), A/B 선택지엔 미응답')
add(s,8,'AI-DIV','AI-DIV','AI-DIV','','길어짐 원인 4분기(콘텐츠/감정/회피/각성) 제시')
add(s,9,'U-AS','U-AS','','FALSE','자기 가정(도파민 충전) 제시 — 4분기 미선택')
add(s,10,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"도파민" 단일 가정 흔들기→욕구 4종 분해, 1택 종료')
add(s,11,'U-SR','U-SR','','FALSE','해결책 요청(분기 무시)')
add(s,12,'AI-DIV','AI-DIV','AI-DIV','','해결 유형 3분기(시간/상태/종료신호) 제시')
add(s,13,'U-CT','U-CT','','FALSE','반론 — 타이머/알림 설정해도 꺼버린다')
add(s,14,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','반론 수용·재구성(외부신호 무력화), 끄는 의미 4택 종료')
add(s,15,'U-AS','U-AC;U-AS','','FALSE','반론 수용 후 "불안" 기제를 새 가정으로 추가 (수용+가정 공존)')
add(s,16,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','합리화vs불안 엔진 분리(재구성), A/B/C 종료')
add(s,17,'U-SR','U-SR','','FALSE','다른 개입 형태 요청')
add(s,18,'AI-DIV','AI-DIV','AI-DIV','','개입 지점 4분기(시작전/직후/중/다음날) 제시')
add(s,19,'AI-CHL','AI-CHL','AI-CHL','','단독 Challenger — "신호 부재" 전제 역전(신호 과잉+예외승인 의식이 보상)')
add(s,20,'U-AS','U-AS','','FALSE','또 다른 원인 가정(지루함/무료함) 제시')
add(s,21,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"지루함"도 단일 아님 재구성, 4택 종료')
add(s,22,'U-AS','U-AS','','FALSE','또 다른 가정(잠 아까움=보상심리) 제시')
add(s,23,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"자는 게 아깝다"=다른 엔진 재구성, A/B/C 종료')
add(s,24,'U-SR','U-SR','','FALSE','해결책 요청')
add(s,25,'AI-DIV','AI-DIV','AI-DIV','','해결=보상구조 재설계로 틀고 보상 유형 3택 제시')
add(s,26,'AI-CHL','AI-CHL','AI-CHL','','단독 Challenger — 환경·타인·실패시나리오 누락, 개인심리 환원 비판')
add(s,27,'U-EQ','U-EQ','','FALSE','탐색적 질문(동등한 보상이 존재할까?)')
add(s,28,'AI-DIV','AI-ANS;AI-DIV','AI-DIV','','존재하나 다층이라 답한 뒤 보상 성분 5택 분해')
add(s,29,'U-EQ','U-AS;U-EQ','','FALSE','수면욕>보상심리 가설을 탐색 질문으로 제시 (가정+탐색)')
add(s,30,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','숨은 가정(수면욕 쌓이면 보상 진다) 흔들기, 경쟁모델 3택')
add(s,31,'AI-CHL','AI-CHL','AI-CHL','','단독 Challenger — 보상 프레임 전제 자체를 반증 대상으로(각성유지 대안)')
add(s,32,'U-EQ','U-EQ','','FALSE','탐색적 질문(왜 각성이 필요할까?) — 챌린저 개념 수용해 탐구')
add(s,33,'AI-CHG','AI-CHG;AI-DIV','AI-DIV','','"각성=목적/부작용" 재구성 3분기, 지키고싶은것vs피하고싶은것 종료')

# v3.2: 기능 코드로 통일. REF/DIV->PRB, CHL->CHG, CLU->NAR
MAP={'AI-REF':'AI-PRB','AI-DIV':'AI-PRB','AI-CHL':'AI-CHG','AI-CLU':'AI-NAR'}
def m1(code): return MAP.get(code, code)
def mlist(s):
    out=[]
    for c in s.split(';'):
        c=m1(c.strip())
        if c and c not in out: out.append(c)
    return ';'.join(out)

# ===== merge with turns text, write CSV =====
rows_out=[]
for r in turns:
    if r['participant']!='김기환': continue
    key=(r['condition'], r['turn_index'])
    c=C.get(key)
    if not c:
        print('MISSING', key); continue
    rows_out.append({
        'participant':'김기환','condition':r['condition'],'turn_index':r['turn_index'],
        'role':r['role'],'char_len':r['char_len'],
        'primary_code':m1(c['primary']),'codes_all':mlist(c['codes']),
        'final_move_code':m1(c['final']),'is_option_answer':c['opt'],
        'memo':c['memo'],'text':r['text'],
    })

cols=['participant','condition','turn_index','role','char_len','primary_code','codes_all',
      'final_move_code','is_option_answer','memo','text']
with open(os.path.join(HERE,'coded_sample_kim.csv'),'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.DictWriter(fp,fieldnames=cols); w.writeheader(); w.writerows(rows_out)

# readable print
for cond in ['일반','스캐폴딩']:
    print('\n'+'='*78); print('### 김기환 /',cond); print('='*78)
    for r in rows_out:
        if r['condition']!=cond: continue
        tag='U ' if r['role']=='user' else 'AI'
        extra=[]
        if r['final_move_code']: extra.append('→'+r['final_move_code'])
        if r['is_option_answer']=='TRUE': extra.append('[opt]')
        ex=(' '+' '.join(extra)) if extra else ''
        print(f"T{r['turn_index']:>2} {tag} | {r['primary_code']:<7} ({r['codes_all']}){ex}")
        print(f"      {r['memo']}")

print('\n총', len(rows_out), '턴 코딩 →', 'coded_sample_kim.csv')
