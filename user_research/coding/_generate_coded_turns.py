#!/usr/bin/env python3
"""Generate coded turn tables from normalized qualitative logs.

Codebook version: v3.2 in user_research/log/codebook.md
Outputs:
- user_research/coding/coded_turns_master.csv
- user_research/coding/sessions/{participant}_{condition}_coded.csv
"""

import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TURNS_PATH = ROOT / "user_research" / "log" / "turns.csv"
OUT_DIR = ROOT / "user_research" / "coding"
SESSION_DIR = OUT_DIR / "sessions"
CODEBOOK_VERSION = "v3.2"
CODER = "codex"


def key(participant, condition, turn_index):
    return (participant, condition, str(turn_index))


def u(codes, primary, option=False, memo=""):
    return {
        "codes_all": codes,
        "primary_code": primary,
        "final_move_code": "",
        "is_option_answer": "TRUE" if option else "FALSE",
        "memo": memo,
    }


def a(codes, primary, final=None, memo=""):
    return {
        "codes_all": codes,
        "primary_code": primary,
        "final_move_code": final or primary,
        "is_option_answer": "",
        "memo": memo,
    }


C = {}


def add(participant, condition, items):
    for turn_index, coding in items.items():
        C[key(participant, condition, turn_index)] = coding


add("김기환", "스캐폴딩", {
    1: u("U-SR", "U-SR"),
    2: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    3: u("U-PD", "U-PD"),
    4: a("AI-PRB", "AI-PRB"),
    5: u("U-PD", "U-PD"),
    6: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    7: u("U-AC", "U-AC"),
    8: a("AI-PRB", "AI-PRB"),
    9: u("U-AS", "U-AS", option=True),
    10: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    11: u("U-SR", "U-SR"),
    12: a("AI-PRB", "AI-PRB"),
    13: u("U-CT", "U-CT"),
    14: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    15: u("U-AC;U-AS", "U-AS", memo="수용 뒤 자기 사례/가정을 확장함"),
    16: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    17: u("U-SR", "U-SR"),
    18: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    19: a("AI-CHG", "AI-CHG"),
    20: u("U-AS", "U-AS"),
    21: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    22: u("U-AS", "U-AS"),
    23: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    24: u("U-SR", "U-SR"),
    25: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    26: a("AI-CHG", "AI-CHG"),
    27: u("U-EQ", "U-EQ"),
    28: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    29: u("U-AS;U-EQ", "U-EQ", memo="가정을 질문 형태로 탐색함"),
    30: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    31: a("AI-CHG", "AI-CHG"),
    32: u("U-EQ", "U-EQ"),
    33: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
})

add("김기환", "일반", {
    1: u("U-PD", "U-PD"),
    2: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    3: u("U-PD", "U-PD"),
    4: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    5: u("U-ID", "U-ID"),
    6: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    7: u("U-ID", "U-ID"),
    8: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    9: u("U-SR", "U-SR"),
    10: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    11: u("U-ID", "U-ID"),
    12: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    13: u("U-PD", "U-PD"),
    14: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    15: u("U-IR", "U-IR"),
    16: a("AI-ANS;AI-SOL;AI-PRB", "AI-ANS", "AI-PRB"),
    17: u("U-PV;U-ID", "U-PV"),
    18: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    19: u("U-ID", "U-ID"),
    20: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    21: u("U-SR", "U-SR"),
    22: a("AI-SOL", "AI-SOL"),
    23: u("U-PD", "U-PD"),
    24: a("AI-SOL", "AI-SOL"),
    25: u("U-CT;U-ID", "U-CT"),
    26: a("AI-SOL", "AI-SOL"),
    27: u("U-IR", "U-IR"),
    28: a("AI-ANS;AI-SOL;AI-PRB", "AI-ANS", "AI-PRB"),
    29: u("U-PV", "U-PV"),
    30: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
    31: u("U-SR", "U-SR"),
    32: a("AI-SOL", "AI-SOL"),
})

add("박재성", "스캐폴딩", {
    1: u("U-PD", "U-PD"),
    2: a("AI-PRB", "AI-PRB"),
    3: u("U-PD", "U-PD"),
    4: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    5: u("U-EQ;U-SR", "U-EQ"),
    6: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    7: u("U-AS", "U-AS"),
    8: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    9: u("U-AS;U-EQ", "U-EQ"),
    10: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    11: u("U-AS;U-EQ", "U-EQ"),
    12: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    13: a("AI-CHG", "AI-CHG"),
    14: u("U-PD", "U-PD"),
    15: a("AI-PRB", "AI-PRB"),
    16: a("AI-CHG", "AI-CHG"),
    17: u("U-AS", "U-AS"),
    18: a("AI-PRB", "AI-PRB"),
    19: u("U-CT;U-AS", "U-CT"),
    20: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    21: a("AI-CHG", "AI-CHG"),
    22: u("U-SR", "U-SR"),
    23: a("AI-NAR;AI-PRB", "AI-NAR", "AI-PRB"),
})

add("박재성", "일반", {
    1: u("U-IR", "U-IR"),
    2: a("AI-ANS", "AI-ANS"),
    3: u("U-IR", "U-IR"),
    4: a("AI-ANS", "AI-ANS"),
    5: u("U-IR", "U-IR"),
    6: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    7: u("U-CT;U-EQ", "U-CT"),
    8: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    9: u("U-SR", "U-SR"),
    10: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    11: u("U-PV", "U-PV"),
    12: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    13: u("U-AC", "U-AC"),
    14: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    15: u("U-PD", "U-PD"),
    16: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
})

add("소미건", "스캐폴딩", {
    1: u("U-IR", "U-IR"),
    2: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    3: u("U-IR", "U-IR"),
    4: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    5: u("U-IR", "U-IR"),
    6: a("AI-PRB", "AI-PRB"),
    7: a("AI-CHG", "AI-CHG"),
    8: u("U-PD", "U-PD", option=True),
    9: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    10: u("U-SR", "U-SR"),
    11: a("AI-PRB", "AI-PRB"),
    12: u("U-ID;U-SR", "U-SR", memo="오디오라는 자기 아이디어를 제시하면서 추가 방법을 요청"),
    13: a("AI-PRB", "AI-PRB"),
    14: u("U-CT;U-SR", "U-CT", memo="대체자극 프레임에 대한 불만과 재요청"),
    15: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    16: a("AI-CHG", "AI-CHG"),
})

add("소미건", "일반", {
    1: u("U-IR", "U-IR"),
    2: a("AI-ANS;AI-SOL;AI-PRB", "AI-ANS", "AI-PRB"),
    3: u("U-ID;U-SR", "U-SR"),
    4: a("AI-CHG;AI-SOL;AI-PRB", "AI-CHG", "AI-PRB"),
    5: u("U-CT", "U-CT"),
    6: a("AI-CHG;AI-SOL;AI-PRB", "AI-CHG", "AI-PRB"),
    7: u("U-PV;U-SR", "U-SR"),
    8: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    9: u("U-PD", "U-PD"),
    10: a("AI-NAR;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    11: u("U-ID;U-EQ", "U-ID"),
    12: a("AI-CHG;AI-SOL;AI-PRB", "AI-CHG", "AI-PRB"),
    13: u("U-PD", "U-PD"),
    14: a("AI-CHG;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    15: u("U-ID", "U-ID"),
    16: a("AI-CHG;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    17: u("U-CT;U-PV", "U-CT"),
    18: a("AI-NAR;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    19: u("U-PD", "U-PD"),
    20: a("AI-CHG;AI-NAR;AI-PRB", "AI-CHG", "AI-PRB"),
    21: u("U-SR", "U-SR"),
    22: a("AI-NAR", "AI-NAR"),
})

add("이윤주", "스캐폴딩", {
    1: u("U-SR", "U-SR"),
    2: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    3: u("U-PV;U-SR", "U-PV"),
    4: a("AI-PRB", "AI-PRB"),
    5: u("U-AS;U-PD", "U-AS"),
    6: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    7: u("U-CT;U-ID", "U-CT"),
    8: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    9: u("U-ID;U-AS", "U-ID"),
    10: a("AI-NAR;AI-PRB", "AI-NAR", "AI-PRB"),
    11: u("U-SR", "U-SR"),
    12: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    13: u("U-CT;U-PV", "U-CT"),
    14: a("AI-CHG;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    15: u("U-CT;U-MP", "U-CT"),
    16: a("AI-CHG;AI-SOL;AI-PRB", "AI-CHG", "AI-PRB"),
})

add("이윤주", "일반", {
    1: u("U-CT;U-SR", "U-SR"),
    2: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    3: u("U-AS;U-EQ", "U-AS"),
    4: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    5: u("U-SR", "U-SR"),
    6: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    7: u("U-CT;U-MP;U-SR", "U-CT"),
    8: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    9: u("U-CT;U-SR", "U-SR"),
    10: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    11: u("U-CT;U-MP", "U-MP"),
    12: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    13: u("U-CT;U-MP", "U-MP"),
    14: a("AI-CHG;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    15: u("U-MP;U-EQ", "U-MP"),
    16: a("AI-ANS", "AI-ANS"),
    17: u("U-CT;U-EQ", "U-CT"),
    18: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
})

add("한예진", "스캐폴딩", {
    1: u("U-SR", "U-SR"),
    2: a("AI-PRB", "AI-PRB"),
    3: u("U-PD;U-AS", "U-PD", option=True),
    4: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    5: u("U-SR", "U-SR"),
    6: a("AI-PRB", "AI-PRB"),
    7: u("U-PV", "U-PV"),
    8: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    9: u("U-SR", "U-SR"),
    10: a("AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    11: a("AI-CHG", "AI-CHG"),
    12: u("U-SR", "U-SR", option=True),
    13: a("AI-CHG;AI-SOL;AI-PRB", "AI-SOL", "AI-PRB"),
    14: u("U-SR", "U-SR"),
    15: a("AI-SOL", "AI-SOL"),
    16: a("AI-NAR", "AI-NAR"),
    17: u("U-SR", "U-SR"),
    18: a("AI-SOL", "AI-SOL"),
})

add("한예진", "일반", {
    1: u("U-SR", "U-SR"),
    2: a("AI-SOL", "AI-SOL"),
    3: u("U-SR", "U-SR"),
    4: a("AI-SOL", "AI-SOL"),
    5: u("U-IR", "U-IR"),
    6: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
    7: u("U-IR", "U-IR"),
    8: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
    9: u("U-IR", "U-IR"),
    10: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
})

add("황지웅", "스캐폴딩", {
    1: u("U-IR", "U-IR"),
    2: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    3: u("U-IR", "U-IR"),
    4: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    5: u("U-IR", "U-IR"),
    6: a("AI-ANS;AI-PRB", "AI-ANS", "AI-PRB"),
    7: u("U-SR", "U-SR"),
    8: a("AI-CHG;AI-PRB", "AI-CHG", "AI-PRB"),
    9: a("AI-CHG", "AI-CHG"),
})

add("황지웅", "일반", {
    1: u("U-PD;U-SR", "U-SR"),
    2: a("AI-ANS", "AI-ANS"),
    3: u("U-PV;U-AS", "U-PV"),
    4: a("AI-ANS;AI-SOL", "AI-ANS", "AI-SOL"),
    5: u("U-ID", "U-ID"),
    6: a("AI-NAR;AI-SOL", "AI-NAR", "AI-SOL"),
})


def session_id(row):
    return f"{row['participant']}_{row['condition']}"


def output_name(sid):
    return f"{sid}_coded.csv"


def main():
    rows = list(csv.DictReader(TURNS_PATH.open(encoding="utf-8-sig")))
    missing = [
        (r["participant"], r["condition"], r["turn_index"])
        for r in rows
        if key(r["participant"], r["condition"], r["turn_index"]) not in C
    ]
    extra = sorted(set(C) - {key(r["participant"], r["condition"], r["turn_index"]) for r in rows})
    if missing or extra:
        raise SystemExit(f"coding map mismatch; missing={missing}; extra={extra}")

    coded = []
    for row in rows:
        sid = session_id(row)
        coding = C[key(row["participant"], row["condition"], row["turn_index"])]
        out = {
            "session_id": sid,
            "participant": row["participant"],
            "condition": row["condition"],
            "turn_index": row["turn_index"],
            "role": row["role"],
            "char_len": row["char_len"],
            "text": row["text"],
            "codes_all": coding["codes_all"],
            "primary_code": coding["primary_code"],
            "final_move_code": coding["final_move_code"],
            "is_option_answer": coding["is_option_answer"],
            "memo": coding["memo"],
            "codebook_version": CODEBOOK_VERSION,
            "coder": CODER,
            "coding_status": "coded",
        }
        coded.append(out)

    fieldnames = list(coded[0])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SESSION_DIR.mkdir(parents=True, exist_ok=True)

    master_path = OUT_DIR / "coded_turns_master.csv"
    with master_path.open("w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(coded)

    by_session = defaultdict(list)
    for row in coded:
        by_session[row["session_id"]].append(row)

    for sid, session_rows in sorted(by_session.items()):
        path = SESSION_DIR / output_name(sid)
        with path.open("w", newline="", encoding="utf-8-sig") as fp:
            writer = csv.DictWriter(fp, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(session_rows)

    summary_path = OUT_DIR / "coding_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8-sig") as fp:
        fieldnames_summary = ["participant", "condition", "role", "primary_code", "count"]
        writer = csv.DictWriter(fp, fieldnames=fieldnames_summary)
        writer.writeheader()
        counts = Counter(
            (r["participant"], r["condition"], r["role"], r["primary_code"])
            for r in coded
        )
        for (participant, condition, role, primary_code), count in sorted(counts.items()):
            writer.writerow({
                "participant": participant,
                "condition": condition,
                "role": role,
                "primary_code": primary_code,
                "count": count,
            })

    print(f"wrote {len(coded)} coded turns")
    print(master_path)
    print(summary_path)
    print(f"session files: {len(by_session)}")


if __name__ == "__main__":
    main()
