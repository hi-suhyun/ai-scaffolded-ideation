#!/usr/bin/env python3
"""Create summary tables for qualitative coding results."""

import csv
from collections import Counter, defaultdict
from pathlib import Path


def find_repo_root(start):
    for parent in [start, *start.parents]:
        if (parent / "user_research" / "coding" / "coded_turns_master.csv").exists():
            return parent
    raise RuntimeError("Could not locate repository root from script path")


ROOT = find_repo_root(Path(__file__).resolve())
IN_PATH = ROOT / "user_research" / "coding" / "coded_turns_master.csv"
OUT_DIR = ROOT / "user_research" / "analysis" / "coding"
REPORT_DIR = OUT_DIR
TABLE_DIR = OUT_DIR

CONDITIONS = ["일반", "스캐폴딩"]
ROLES = ["user", "assistant"]
WRITE_INTERMEDIATE_TABLES = False
WRITE_AUXILIARY_TABLES = False

CODE_LABELS = {
    "U-SR": "해결책 요청",
    "U-IR": "정보 요청",
    "U-AC": "수용·동의",
    "U-PD": "문제 정의·범위화",
    "U-AS": "가정 제시",
    "U-ID": "아이디어 제안",
    "U-CT": "반론·이의",
    "U-PV": "방향 전환",
    "U-EQ": "탐색적 질문",
    "U-MP": "메타·과정 지시",
    "AI-SOL": "해결책 제안",
    "AI-ANS": "답변·설명",
    "AI-PRB": "탐색 유도",
    "AI-CHG": "가정 흔들기·재구성",
    "AI-NAR": "정리·요약·수렴",
}

CODE_CATEGORY = {
    "U-SR": "요청·수용형",
    "U-IR": "요청·수용형",
    "U-AC": "요청·수용형",
    "U-PD": "생성형",
    "U-AS": "생성형",
    "U-ID": "생성형",
    "U-CT": "비판·성찰형",
    "U-PV": "비판·성찰형",
    "U-EQ": "비판·성찰형",
    "U-MP": "비판·성찰형",
    "AI-SOL": "지시·답변형",
    "AI-ANS": "지시·답변형",
    "AI-PRB": "발산·도전형",
    "AI-CHG": "발산·도전형",
    "AI-NAR": "정리·수렴형",
}

CATEGORY_ORDER = {
    "user": ["요청·수용형", "생성형", "비판·성찰형"],
    "assistant": ["지시·답변형", "발산·도전형", "정리·수렴형"],
}

CODE_ORDER = {
    "user": ["U-SR", "U-IR", "U-AC", "U-PD", "U-AS", "U-ID", "U-CT", "U-PV", "U-EQ", "U-MP"],
    "assistant": ["AI-SOL", "AI-ANS", "AI-PRB", "AI-CHG", "AI-NAR"],
}


def pct(n, d):
    return round((n / d * 100), 1) if d else 0.0


def read_rows():
    with IN_PATH.open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp))


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |"]
    out.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def code_list(value):
    return [c.strip() for c in value.split(";") if c.strip()]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    rows = read_rows()
    turns_by_condition_role = Counter((r["condition"], r["role"]) for r in rows)

    # 1. Primary code distribution by condition and role.
    primary_rows = []
    primary_counts = Counter((r["condition"], r["role"], r["primary_code"]) for r in rows)
    for role in ROLES:
        for condition in CONDITIONS:
            denom = turns_by_condition_role[(condition, role)]
            for code in CODE_ORDER[role]:
                count = primary_counts[(condition, role, code)]
                primary_rows.append({
                    "condition": condition,
                    "role": role,
                    "code": code,
                    "label": CODE_LABELS[code],
                    "category": CODE_CATEGORY[code],
                    "count": count,
                    "turns_in_group": denom,
                    "pct_within_condition_role": pct(count, denom),
                })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "primary_code_by_condition_role.csv",
            ["condition", "role", "code", "label", "category", "count", "turns_in_group", "pct_within_condition_role"],
            primary_rows,
        )

    # 2. Category rollup by condition and role.
    category_counts = Counter()
    for r in rows:
        category_counts[(r["condition"], r["role"], CODE_CATEGORY[r["primary_code"]])] += 1
    category_rows = []
    for role in ROLES:
        for condition in CONDITIONS:
            denom = turns_by_condition_role[(condition, role)]
            for category in CATEGORY_ORDER[role]:
                count = category_counts[(condition, role, category)]
                category_rows.append({
                    "condition": condition,
                    "role": role,
                    "category": category,
                    "count": count,
                    "turns_in_group": denom,
                    "pct_within_condition_role": pct(count, denom),
                })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "category_by_condition_role.csv",
            ["condition", "role", "category", "count", "turns_in_group", "pct_within_condition_role"],
            category_rows,
        )

    category_comparison_rows = []
    category_lookup = {
        (r["condition"], r["role"], r["category"]): r
        for r in category_rows
    }
    for role in ROLES:
        for category in CATEGORY_ORDER[role]:
            base = category_lookup[("일반", role, category)]
            scaffold = category_lookup[("스캐폴딩", role, category)]
            category_comparison_rows.append({
                "role": role,
                "category": category,
                "baseline_count": base["count"],
                "baseline_pct": base["pct_within_condition_role"],
                "scaffolding_count": scaffold["count"],
                "scaffolding_pct": scaffold["pct_within_condition_role"],
                "delta_scaffolding_minus_baseline_pp": round(scaffold["pct_within_condition_role"] - base["pct_within_condition_role"], 1),
            })
    write_csv(
        TABLE_DIR / "category_condition_comparison.csv",
        ["role", "category", "baseline_count", "baseline_pct", "scaffolding_count", "scaffolding_pct", "delta_scaffolding_minus_baseline_pp"],
        category_comparison_rows,
    )

    # 3. Codes_all distribution: count a code once per turn if present.
    all_code_counts = Counter()
    multi_turns = Counter()
    total_turns = Counter()
    for r in rows:
        cr = (r["condition"], r["role"])
        total_turns[cr] += 1
        codes = sorted(set(code_list(r["codes_all"])))
        if len(codes) > 1:
            multi_turns[cr] += 1
        for code in codes:
            all_code_counts[(r["condition"], r["role"], code)] += 1

    all_code_rows = []
    for role in ROLES:
        for condition in CONDITIONS:
            denom = total_turns[(condition, role)]
            for code in CODE_ORDER[role]:
                count = all_code_counts[(condition, role, code)]
                all_code_rows.append({
                    "condition": condition,
                    "role": role,
                    "code": code,
                    "label": CODE_LABELS[code],
                    "category": CODE_CATEGORY[code],
                    "turns_with_code": count,
                    "turns_in_group": denom,
                    "pct_of_turns_with_code": pct(count, denom),
                })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "codes_all_by_condition_role.csv",
            ["condition", "role", "code", "label", "category", "turns_with_code", "turns_in_group", "pct_of_turns_with_code"],
            all_code_rows,
        )

    primary_comparison_rows = []
    primary_lookup = {
        (r["condition"], r["role"], r["code"]): r
        for r in primary_rows
    }
    for role in ROLES:
        for code in CODE_ORDER[role]:
            base = primary_lookup[("일반", role, code)]
            scaffold = primary_lookup[("스캐폴딩", role, code)]
            primary_comparison_rows.append({
                "role": role,
                "code": code,
                "label": CODE_LABELS[code],
                "category": CODE_CATEGORY[code],
                "baseline_count": base["count"],
                "baseline_pct": base["pct_within_condition_role"],
                "scaffolding_count": scaffold["count"],
                "scaffolding_pct": scaffold["pct_within_condition_role"],
                "delta_scaffolding_minus_baseline_pp": round(scaffold["pct_within_condition_role"] - base["pct_within_condition_role"], 1),
            })
    write_csv(
        TABLE_DIR / "primary_code_condition_comparison.csv",
        ["role", "code", "label", "category", "baseline_count", "baseline_pct", "scaffolding_count", "scaffolding_pct", "delta_scaffolding_minus_baseline_pp"],
        primary_comparison_rows,
    )

    multi_rows = []
    for role in ROLES:
        for condition in CONDITIONS:
            denom = total_turns[(condition, role)]
            count = multi_turns[(condition, role)]
            multi_rows.append({
                "condition": condition,
                "role": role,
                "multi_label_turns": count,
                "turns_in_group": denom,
                "pct_multi_label_turns": pct(count, denom),
            })
    if WRITE_AUXILIARY_TABLES:
        write_csv(
            TABLE_DIR / "multi_label_summary.csv",
            ["condition", "role", "multi_label_turns", "turns_in_group", "pct_multi_label_turns"],
            multi_rows,
        )

    # 4. Participant-level category ratios for within-subject comparison.
    participants = sorted({r["participant"] for r in rows})
    participant_rows = []
    for participant in participants:
        for role in ROLES:
            for condition in CONDITIONS:
                subset = [r for r in rows if r["participant"] == participant and r["role"] == role and r["condition"] == condition]
                denom = len(subset)
                counts = Counter(CODE_CATEGORY[r["primary_code"]] for r in subset)
                for category in CATEGORY_ORDER[role]:
                    participant_rows.append({
                        "participant": participant,
                        "condition": condition,
                        "role": role,
                        "category": category,
                        "count": counts[category],
                        "turns_in_session_role": denom,
                        "pct_within_session_role": pct(counts[category], denom),
                    })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "category_by_participant_condition_role.csv",
            ["participant", "condition", "role", "category", "count", "turns_in_session_role", "pct_within_session_role"],
            participant_rows,
        )

    delta_rows = []
    by_pcrc = {
        (r["participant"], r["condition"], r["role"], r["category"]): r
        for r in participant_rows
    }
    for participant in participants:
        for role in ROLES:
            for category in CATEGORY_ORDER[role]:
                base = by_pcrc[(participant, "일반", role, category)]["pct_within_session_role"]
                scaffold = by_pcrc[(participant, "스캐폴딩", role, category)]["pct_within_session_role"]
                delta_rows.append({
                    "participant": participant,
                    "role": role,
                    "category": category,
                    "baseline_pct": base,
                    "scaffolding_pct": scaffold,
                    "delta_scaffolding_minus_baseline_pp": round(scaffold - base, 1),
                })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "within_subject_category_delta.csv",
            ["participant", "role", "category", "baseline_pct", "scaffolding_pct", "delta_scaffolding_minus_baseline_pp"],
            delta_rows,
        )

    # 4b. User-only participant comparison tables.
    user_category_participant_rows = []
    by_participant_condition_role = defaultdict(list)
    for r in rows:
        by_participant_condition_role[(r["participant"], r["condition"], r["role"])].append(r)

    for participant in participants:
        for category in CATEGORY_ORDER["user"]:
            base_subset = by_participant_condition_role[(participant, "일반", "user")]
            scaffold_subset = by_participant_condition_role[(participant, "스캐폴딩", "user")]
            base_count = sum(1 for r in base_subset if CODE_CATEGORY[r["primary_code"]] == category)
            scaffold_count = sum(1 for r in scaffold_subset if CODE_CATEGORY[r["primary_code"]] == category)
            base_pct = pct(base_count, len(base_subset))
            scaffold_pct = pct(scaffold_count, len(scaffold_subset))
            user_category_participant_rows.append({
                "participant": participant,
                "category": category,
                "baseline_count": base_count,
                "baseline_user_turns": len(base_subset),
                "baseline_pct": base_pct,
                "scaffolding_count": scaffold_count,
                "scaffolding_user_turns": len(scaffold_subset),
                "scaffolding_pct": scaffold_pct,
                "delta_scaffolding_minus_baseline_pp": round(scaffold_pct - base_pct, 1),
            })
    write_csv(
        TABLE_DIR / "user_category_by_participant_condition_comparison.csv",
        [
            "participant",
            "category",
            "baseline_count",
            "baseline_user_turns",
            "baseline_pct",
            "scaffolding_count",
            "scaffolding_user_turns",
            "scaffolding_pct",
            "delta_scaffolding_minus_baseline_pp",
        ],
        user_category_participant_rows,
    )

    user_primary_participant_rows = []
    for participant in participants:
        base_subset = by_participant_condition_role[(participant, "일반", "user")]
        scaffold_subset = by_participant_condition_role[(participant, "스캐폴딩", "user")]
        base_counts = Counter(r["primary_code"] for r in base_subset)
        scaffold_counts = Counter(r["primary_code"] for r in scaffold_subset)
        for code in CODE_ORDER["user"]:
            base_count = base_counts[code]
            scaffold_count = scaffold_counts[code]
            if base_count == 0 and scaffold_count == 0:
                continue
            base_pct = pct(base_count, len(base_subset))
            scaffold_pct = pct(scaffold_count, len(scaffold_subset))
            user_primary_participant_rows.append({
                "participant": participant,
                "code": code,
                "label": CODE_LABELS[code],
                "category": CODE_CATEGORY[code],
                "baseline_count": base_count,
                "baseline_user_turns": len(base_subset),
                "baseline_pct": base_pct,
                "scaffolding_count": scaffold_count,
                "scaffolding_user_turns": len(scaffold_subset),
                "scaffolding_pct": scaffold_pct,
                "delta_scaffolding_minus_baseline_pp": round(scaffold_pct - base_pct, 1),
            })
    write_csv(
        TABLE_DIR / "user_primary_code_by_participant_condition_comparison.csv",
        [
            "participant",
            "code",
            "label",
            "category",
            "baseline_count",
            "baseline_user_turns",
            "baseline_pct",
            "scaffolding_count",
            "scaffolding_user_turns",
            "scaffolding_pct",
            "delta_scaffolding_minus_baseline_pp",
        ],
        user_primary_participant_rows,
    )

    # 5. AI final move distribution.
    final_rows = []
    assistant_rows = [r for r in rows if r["role"] == "assistant"]
    final_counts = Counter((r["condition"], r["final_move_code"]) for r in assistant_rows)
    final_denoms = Counter(r["condition"] for r in assistant_rows)
    for condition in CONDITIONS:
        denom = final_denoms[condition]
        for code in CODE_ORDER["assistant"]:
            count = final_counts[(condition, code)]
            final_rows.append({
                "condition": condition,
                "final_move_code": code,
                "label": CODE_LABELS[code],
                "category": CODE_CATEGORY[code],
                "count": count,
                "assistant_turns": denom,
                "pct_within_condition": pct(count, denom),
            })
    if WRITE_INTERMEDIATE_TABLES:
        write_csv(
            TABLE_DIR / "ai_final_move_by_condition.csv",
            ["condition", "final_move_code", "label", "category", "count", "assistant_turns", "pct_within_condition"],
            final_rows,
        )

    final_comparison_rows = []
    final_lookup = {
        (r["condition"], r["final_move_code"]): r
        for r in final_rows
    }
    for code in CODE_ORDER["assistant"]:
        base = final_lookup[("일반", code)]
        scaffold = final_lookup[("스캐폴딩", code)]
        final_comparison_rows.append({
            "final_move_code": code,
            "label": CODE_LABELS[code],
            "category": CODE_CATEGORY[code],
            "baseline_count": base["count"],
            "baseline_pct": base["pct_within_condition"],
            "scaffolding_count": scaffold["count"],
            "scaffolding_pct": scaffold["pct_within_condition"],
            "delta_scaffolding_minus_baseline_pp": round(scaffold["pct_within_condition"] - base["pct_within_condition"], 1),
        })
    if WRITE_AUXILIARY_TABLES:
        write_csv(
            TABLE_DIR / "ai_final_move_condition_comparison.csv",
            ["final_move_code", "label", "category", "baseline_count", "baseline_pct", "scaffolding_count", "scaffolding_pct", "delta_scaffolding_minus_baseline_pp"],
            final_comparison_rows,
        )

    # 6. Option answer summary for user turns.
    option_rows = []
    for condition in CONDITIONS:
        subset = [r for r in rows if r["role"] == "user" and r["condition"] == condition]
        denom = len(subset)
        count = sum(1 for r in subset if r["is_option_answer"].strip().upper() == "TRUE")
        option_rows.append({
            "condition": condition,
            "option_answer_turns": count,
            "user_turns": denom,
            "pct_option_answer_turns": pct(count, denom),
        })
    if WRITE_AUXILIARY_TABLES:
        write_csv(
            TABLE_DIR / "option_answer_summary.csv",
            ["condition", "option_answer_turns", "user_turns", "pct_option_answer_turns"],
            option_rows,
        )

    # Markdown report.
    def cat_rows_for(role):
        return [
            [
                r["category"],
                r["baseline_count"],
                f"{r['baseline_pct']}%",
                r["scaffolding_count"],
                f"{r['scaffolding_pct']}%",
                f"{r['delta_scaffolding_minus_baseline_pp']}%p",
            ]
            for r in category_comparison_rows
            if r["role"] == role
        ]

    def code_rows_for(role):
        return [
            [
                r["code"],
                r["label"],
                r["baseline_count"],
                f"{r['baseline_pct']}%",
                r["scaffolding_count"],
                f"{r['scaffolding_pct']}%",
                f"{r['delta_scaffolding_minus_baseline_pp']}%p",
            ]
            for r in primary_comparison_rows
            if r["role"] == role and (r["baseline_count"] > 0 or r["scaffolding_count"] > 0)
        ]

    def final_move_md_rows():
        return [
            [
                r["final_move_code"],
                r["label"],
                r["baseline_count"],
                f"{r['baseline_pct']}%",
                r["scaffolding_count"],
                f"{r['scaffolding_pct']}%",
                f"{r['delta_scaffolding_minus_baseline_pp']}%p",
            ]
            for r in final_comparison_rows
            if r["baseline_count"] > 0 or r["scaffolding_count"] > 0
        ]

    def multi_md_rows():
        return [
            [
                r["condition"],
                r["role"],
                r["multi_label_turns"],
                r["turns_in_group"],
                f"{r['pct_multi_label_turns']}%",
            ]
            for r in multi_rows
        ]

    def option_md_rows():
        return [
            [
                r["condition"],
                r["option_answer_turns"],
                r["user_turns"],
                f"{r['pct_option_answer_turns']}%",
            ]
            for r in option_rows
        ]

    def trend_sentence(name, baseline, scaffolding):
        delta = round(scaffolding - baseline, 1)
        if delta > 0:
            return f"{name}은 일반 {baseline}%에서 스캐폴딩 {scaffolding}%로 {delta}%p 증가했습니다."
        if delta < 0:
            return f"{name}은 일반 {baseline}%에서 스캐폴딩 {scaffolding}%로 {abs(delta)}%p 감소했습니다."
        return f"{name}은 일반과 스캐폴딩 모두 {baseline}%로 같았습니다."

    def participant_category_rows(participant):
        return [
            [
                r["category"],
                r["baseline_count"],
                f"{r['baseline_pct']}%",
                r["scaffolding_count"],
                f"{r['scaffolding_pct']}%",
                f"{r['delta_scaffolding_minus_baseline_pp']}%p",
            ]
            for r in user_category_participant_rows
            if r["participant"] == participant
        ]

    def participant_primary_rows(participant):
        return [
            [
                r["code"],
                r["label"],
                r["baseline_count"],
                f"{r['baseline_pct']}%",
                r["scaffolding_count"],
                f"{r['scaffolding_pct']}%",
                f"{r['delta_scaffolding_minus_baseline_pp']}%p",
            ]
            for r in user_primary_participant_rows
            if r["participant"] == participant
        ]

    def user_interpretation(participant):
        cat_rows = [r for r in user_category_participant_rows if r["participant"] == participant]
        top = max(cat_rows, key=lambda r: abs(r["delta_scaffolding_minus_baseline_pp"]))
        primary_rows_for_p = [r for r in user_primary_participant_rows if r["participant"] == participant]
        positives = sorted(primary_rows_for_p, key=lambda r: r["delta_scaffolding_minus_baseline_pp"], reverse=True)[:2]
        negatives = sorted(primary_rows_for_p, key=lambda r: r["delta_scaffolding_minus_baseline_pp"])[:2]
        parts = [
            f"가장 큰 변화는 `{top['category']}` ({top['delta_scaffolding_minus_baseline_pp']}%p)입니다."
        ]
        pos_text = ", ".join(f"{r['code']} {r['delta_scaffolding_minus_baseline_pp']}%p" for r in positives if r["delta_scaffolding_minus_baseline_pp"] > 0)
        neg_text = ", ".join(f"{r['code']} {r['delta_scaffolding_minus_baseline_pp']}%p" for r in negatives if r["delta_scaffolding_minus_baseline_pp"] < 0)
        if pos_text:
            parts.append(f"증가 코드: {pos_text}.")
        if neg_text:
            parts.append(f"감소 코드: {neg_text}.")
        return " ".join(parts)

    user_cat = {r["condition"]: {rr["category"]: rr for rr in category_rows if rr["role"] == "user" and rr["condition"] == r["condition"]} for r in category_rows}
    ai_cat = {r["condition"]: {rr["category"]: rr for rr in category_rows if rr["role"] == "assistant" and rr["condition"] == r["condition"]} for r in category_rows}

    lines = [
        "# 발화 코딩 결과 요약",
        "",
        "기준 파일: `user_research/coding/coded_turns_master.csv`  ",
        "코딩 기준: `codebook.md` v3.2  ",
        f"전체 턴: {len(rows)}개 (유저 {turns_by_condition_role[('일반', 'user')] + turns_by_condition_role[('스캐폴딩', 'user')]}개, AI {turns_by_condition_role[('일반', 'assistant')] + turns_by_condition_role[('스캐폴딩', 'assistant')]}개)",
        "",
        "## 1. 핵심 읽기",
        "",
        "- " + trend_sentence(
            "유저 요청·수용형",
            user_cat["일반"]["요청·수용형"]["pct_within_condition_role"],
            user_cat["스캐폴딩"]["요청·수용형"]["pct_within_condition_role"],
        ),
        "- " + trend_sentence(
            "유저 생성형",
            user_cat["일반"]["생성형"]["pct_within_condition_role"],
            user_cat["스캐폴딩"]["생성형"]["pct_within_condition_role"],
        ),
        "- " + trend_sentence(
            "유저 비판·성찰형",
            user_cat["일반"]["비판·성찰형"]["pct_within_condition_role"],
            user_cat["스캐폴딩"]["비판·성찰형"]["pct_within_condition_role"],
        ) + " 단, 개인차를 함께 봐야 합니다.",
        f"- AI 발화는 일반 조건에서 지시·답변형이 {ai_cat['일반']['지시·답변형']['pct_within_condition_role']}%, 스캐폴딩 조건에서 발산·도전형이 {ai_cat['스캐폴딩']['발산·도전형']['pct_within_condition_role']}%입니다.",
        "- 유저 반응은 전체 평균보다 참여자 내 조건 차이로 보는 편이 적절합니다. 별도 보고서: `유저반응_개인별분석.md`.",
        "",
        "## 2. 유저 발화 카테고리 비율",
        "",
        md_table(["카테고리", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"], cat_rows_for("user")),
        "",
        "## 3. AI 발화 카테고리 비율",
        "",
        md_table(["카테고리", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"], cat_rows_for("assistant")),
        "",
        "## 4. 유저 세부 코드 비율(primary_code)",
        "",
        md_table(["코드", "이름", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"], code_rows_for("user")),
        "",
        "## 5. AI 세부 코드 비율(primary_code)",
        "",
        md_table(["코드", "이름", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"], code_rows_for("assistant")),
        "",
        "## 6. 같이 생성된 CSV",
        "",
        "- `primary_code_condition_comparison.csv`: 일반/스캐폴딩 세부 코드 비교 표",
        "- `category_condition_comparison.csv`: 일반/스캐폴딩 카테고리 비교 표",
        "- `user_category_by_participant_condition_comparison.csv`: 유저 반응 카테고리의 참여자별 조건 비교",
        "- `user_primary_code_by_participant_condition_comparison.csv`: 유저 세부 코드의 참여자별 조건 비교",
        "- `유저반응_개인별분석.md`: 유저 반응 개인별 해석 보고서",
        "",
        "주의: 세부 코드 비율은 `primary_code` 기준입니다.",
        "",
    ]

    (REPORT_DIR / "발화코딩_결과요약.md").write_text("\n".join(lines), encoding="utf-8")

    individual_lines = [
        "# 유저 반응 개인별 분석",
        "",
        "기준 파일: `user_research/coding/coded_turns_master.csv`  ",
        "대상: 유저 발화 `primary_code` 기준  ",
        "해석 단위: 참여자 내 일반 조건 대비 스캐폴딩 조건 변화",
        "",
        "## 왜 개인별로 보는가",
        "",
        "전체 평균에서는 유저 카테고리 비율이 거의 상쇄됩니다. 참여자별로 보면 어떤 사람은 스캐폴딩에서 생성형/성찰형이 크게 늘고, 다른 사람은 오히려 요청형으로 수렴합니다. 따라서 유저 반응은 조건 전체 평균보다 `참여자 × 조건`의 within-subject 변화로 해석하는 편이 적절합니다.",
        "",
        "## 참여자별 요약",
        "",
    ]

    for participant in participants:
        individual_lines.extend([
            f"### {participant}",
            "",
            user_interpretation(participant),
            "",
            md_table(
                ["카테고리", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"],
                participant_category_rows(participant),
            ),
            "",
            md_table(
                ["코드", "이름", "일반 n", "일반 %", "스캐폴딩 n", "스캐폴딩 %", "차이"],
                participant_primary_rows(participant),
            ),
            "",
        ])

    individual_lines.extend([
        "## 같이 볼 CSV",
        "",
        "- `user_category_by_participant_condition_comparison.csv`",
        "- `user_primary_code_by_participant_condition_comparison.csv`",
        "",
        "주의: 각 참여자의 조건별 유저 턴 수가 작기 때문에 퍼센트 차이는 방향을 보는 용도로 쓰고, 해석에는 원문/메모를 함께 확인해야 합니다.",
        "",
    ])

    (REPORT_DIR / "유저반응_개인별분석.md").write_text("\n".join(individual_lines), encoding="utf-8")
    print(f"wrote analysis reports to {REPORT_DIR}")
    print(f"wrote analysis tables to {TABLE_DIR}")


if __name__ == "__main__":
    main()
