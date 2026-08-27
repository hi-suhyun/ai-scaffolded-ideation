from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[3]
SURVEY_DIR = ROOT / "user_research" / "survey"
OUTPUT_DIR = ROOT / "user_research" / "analysis" / "survey"
OUTPUT_HTML = OUTPUT_DIR / "설문결과_분석보고서.html"

PRE_SURVEY = SURVEY_DIR / "아이데이션 및 AI 도구 경험 사전 설문(응답).xlsx"
SESSION_SURVEY = SURVEY_DIR / "세션설문 응답.xlsx"


COMMON_QUESTIONS = [
    ("satisfaction", "전반적 만족도", 3, "positive"),
    ("ai_helpfulness", "AI 도움감", 4, "positive"),
    ("ownership", "아이디어 소유감", 5, "positive"),
    ("diverse_exploration", "다양한 탐색", 6, "positive"),
    ("steering_difficulty", "방향 조정 어려움", 7, "negative"),
    ("fixation", "방향 전환 어려움", 8, "negative"),
    ("direction_agency", "탐색 방향 결정감", 9, "positive"),
    ("ai_led", "AI 주도/사용자 추종감", 10, "negative"),
    ("timing", "개입 타이밍 적절성", 11, "positive"),
    ("novel_perspectives", "새 관점 제공", 12, "positive"),
    ("discomfort", "질문/개입 불편감", 13, "negative"),
    ("reuse", "재사용 의향", 14, "positive"),
]

SYSTEM_QUESTIONS = [
    ("predictability", "시스템 동작 예측 가능성", 15, "positive"),
    ("challenger_disruption", "Challenger 흐름 방해", 16, "negative"),
    ("transition_natural", "발산-수렴 전환 자연스러움", 17, "positive"),
    ("scamper_challenger_help", "SCAMPER/Challenger 도움감", 18, "positive"),
]

COMPOSITES = [
    ("만족/재사용", ["satisfaction", "ai_helpfulness", "reuse"]),
    ("주도감/통제감", ["ownership", "direction_agency", "steering_difficulty_r", "ai_led_r"]),
    ("탐색/새로움", ["diverse_exploration", "novel_perspectives", "fixation_r"]),
    ("개입 편안함", ["discomfort_r"]),
]

PARTICIPANT_ORDER = ["소미건", "황지웅", "박재성", "김기환", "이윤주", "한예진"]


@dataclass
class SessionResponse:
    participant: str
    condition: str
    values: dict[str, float]
    system_values: dict[str, float]


def read_rows(path: Path) -> list[list[object]]:
    workbook = load_workbook(path, data_only=True)
    sheet = workbook.active
    return [list(row) for row in sheet.iter_rows(values_only=True)]


def numeric(value: object) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_condition(raw: str) -> tuple[str, str]:
    if "-" not in raw:
        return raw.strip(), ""
    label, participant = raw.rsplit("-", 1)
    condition = "일반 채팅" if label.strip().startswith("A") else "AI 아이데이션 시스템"
    return condition, participant.strip()


def load_session_responses() -> list[SessionResponse]:
    rows = read_rows(SESSION_SURVEY)[1:]
    responses = []
    for row in rows:
        condition, participant = parse_condition(str(row[1]))
        values = {}
        system_values = {}
        for key, _, col, direction in COMMON_QUESTIONS:
            value = numeric(row[col - 1])
            if value is None:
                continue
            values[key] = value
            if direction == "negative":
                values[f"{key}_r"] = 6 - value
        for key, _, col, direction in SYSTEM_QUESTIONS:
            value = numeric(row[col - 1])
            if value is None:
                continue
            system_values[key] = value
            if direction == "negative":
                system_values[f"{key}_r"] = 6 - value
        responses.append(SessionResponse(participant, condition, values, system_values))
    return responses


def load_pre_survey() -> list[dict[str, object]]:
    rows = read_rows(PRE_SURVEY)
    headers = [str(cell) for cell in rows[0]]
    records = []
    for row in rows[1:]:
        record = dict(zip(headers, row))
        name_cell = str(row[1])
        record["_participant"] = name_cell.split()[-1].strip()
        records.append(record)
    return records


def avg(values: list[float]) -> float:
    return round(mean(values), 2) if values else 0.0


def by_condition(responses: list[SessionResponse], key: str) -> dict[str, float]:
    grouped = defaultdict(list)
    for response in responses:
        if key in response.values:
            grouped[response.condition].append(response.values[key])
    return {condition: avg(values) for condition, values in grouped.items()}


def condition_rows(responses: list[SessionResponse]) -> list[dict[str, object]]:
    rows = []
    for key, label, _, direction in COMMON_QUESTIONS:
        grouped = by_condition(responses, key)
        general = grouped.get("일반 채팅", 0)
        system = grouped.get("AI 아이데이션 시스템", 0)
        rows.append(
            {
                "key": key,
                "label": label,
                "direction": direction,
                "general": general,
                "system": system,
                "delta": round(system - general, 2),
            }
        )
    return rows


def composite_rows(responses: list[SessionResponse]) -> list[dict[str, object]]:
    result = []
    grouped = {condition: [] for condition in ["일반 채팅", "AI 아이데이션 시스템"]}
    for response in responses:
        grouped[response.condition].append(response)
    for label, keys in COMPOSITES:
        row = {"label": label}
        for condition, condition_responses in grouped.items():
            scores = []
            for response in condition_responses:
                available = [response.values[key] for key in keys if key in response.values]
                if available:
                    scores.append(mean(available))
            row[condition] = avg(scores)
        row["delta"] = round(row["AI 아이데이션 시스템"] - row["일반 채팅"], 2)
        result.append(row)
    return result


def participant_rows(responses: list[SessionResponse]) -> list[dict[str, object]]:
    grouped: dict[str, dict[str, SessionResponse]] = defaultdict(dict)
    for response in responses:
        grouped[response.participant][response.condition] = response
    rows = []
    for participant in PARTICIPANT_ORDER:
        pair = grouped[participant]
        general = pair.get("일반 채팅")
        system = pair.get("AI 아이데이션 시스템")
        if not general or not system:
            continue
        general_core = mean([general.values["satisfaction"], general.values["reuse"], general.values["direction_agency"]])
        system_core = mean([system.values["satisfaction"], system.values["reuse"], system.values["direction_agency"]])
        rows.append(
            {
                "participant": participant,
                "satisfaction_a": general.values["satisfaction"],
                "satisfaction_b": system.values["satisfaction"],
                "reuse_a": general.values["reuse"],
                "reuse_b": system.values["reuse"],
                "agency_a": general.values["direction_agency"],
                "agency_b": system.values["direction_agency"],
                "core_delta": round(system_core - general_core, 2),
            }
        )
    return rows


def system_only_rows(responses: list[SessionResponse]) -> list[dict[str, object]]:
    rows = []
    system_responses = [response for response in responses if response.condition == "AI 아이데이션 시스템"]
    for key, label, _, direction in SYSTEM_QUESTIONS:
        values = [response.system_values[key] for response in system_responses if key in response.system_values]
        rows.append({"key": key, "label": label, "direction": direction, "mean": avg(values)})
    return rows


def pre_summary(records: list[dict[str, object]]) -> dict[str, object]:
    ai_use = Counter()
    methods = Counter()
    expected = []
    difficulties = []
    for record in records:
        values = list(record.values())
        methods_text = str(values[4])
        for method in [part.strip() for part in methods_text.split(",")]:
            if method:
                methods[method] += 1
        difficulty = str(values[5]).strip()
        if difficulty and difficulty != "None":
            difficulties.append(difficulty)
        ai_use[str(values[6]).strip()] += 1
        score = numeric(values[7])
        if score is not None:
            expected.append(score)
    return {
        "n": len(records),
        "ai_use": ai_use,
        "methods": methods,
        "expected_ai_helpfulness": avg(expected),
        "difficulties": difficulties,
    }


def pct(score: float, max_score: float = 5.0) -> float:
    return max(0.0, min(100.0, score / max_score * 100))


def bar(width: float, color: str) -> str:
    return f'<span class="bar"><span style="width:{width:.1f}%;background:{color}"></span></span>'


def delta_class(delta: float, direction: str = "positive") -> str:
    if direction == "negative":
        delta = -delta
    if delta > 0.15:
        return "good"
    if delta < -0.15:
        return "bad"
    return "neutral"


def delta_text(delta: float) -> str:
    sign = "+" if delta > 0 else ""
    return f"{sign}{delta:.2f}"


def condition_chart(rows: list[dict[str, object]]) -> str:
    width = 920
    row_h = 42
    top = 34
    label_w = 210
    chart_w = 640
    height = top + row_h * len(rows) + 24
    pieces = [
        f'<svg viewBox="0 0 {width} {height}" class="chart" role="img" aria-label="조건별 문항 평균 비교">',
        f'<line x1="{label_w}" y1="16" x2="{label_w + chart_w}" y2="16" class="axis"/>',
    ]
    for tick in range(1, 6):
        x = label_w + (tick / 5) * chart_w
        pieces.append(f'<line x1="{x:.1f}" y1="20" x2="{x:.1f}" y2="{height - 14}" class="grid"/>')
        pieces.append(f'<text x="{x:.1f}" y="14" class="tick">{tick}</text>')
    for idx, row in enumerate(rows):
        y = top + idx * row_h
        general_w = pct(float(row["general"])) / 100 * chart_w
        system_w = pct(float(row["system"])) / 100 * chart_w
        pieces.append(f'<text x="0" y="{y + 21}" class="label">{escape(str(row["label"]))}</text>')
        pieces.append(f'<rect x="{label_w}" y="{y + 4}" width="{general_w:.1f}" height="12" rx="3" class="general"/>')
        pieces.append(f'<rect x="{label_w}" y="{y + 21}" width="{system_w:.1f}" height="12" rx="3" class="system"/>')
        pieces.append(f'<text x="{label_w + general_w + 8:.1f}" y="{y + 14}" class="value">{float(row["general"]):.2f}</text>')
        pieces.append(f'<text x="{label_w + system_w + 8:.1f}" y="{y + 31}" class="value">{float(row["system"]):.2f}</text>')
    pieces.append("</svg>")
    return "".join(pieces)


def participant_chart(rows: list[dict[str, object]]) -> str:
    width = 780
    row_h = 48
    height = 48 + len(rows) * row_h
    x_a = 230
    x_b = 610
    pieces = [
        f'<svg viewBox="0 0 {width} {height}" class="chart participant-chart" role="img" aria-label="개인별 만족도 변화">',
        f'<text x="{x_a}" y="18" class="tick strong">일반 채팅</text>',
        f'<text x="{x_b}" y="18" class="tick strong">AI 아이데이션 시스템</text>',
    ]
    for idx, row in enumerate(rows):
        y = 44 + idx * row_h
        sat_a = float(row["satisfaction_a"])
        sat_b = float(row["satisfaction_b"])
        y_a = y + (5 - sat_a) * 6
        y_b = y + (5 - sat_b) * 6
        klass = "slope-up" if sat_b > sat_a else "slope-down" if sat_b < sat_a else "slope-flat"
        pieces.append(f'<text x="0" y="{y + 18}" class="label">{escape(str(row["participant"]))}</text>')
        pieces.append(f'<line x1="{x_a}" y1="{y_a:.1f}" x2="{x_b}" y2="{y_b:.1f}" class="{klass}"/>')
        pieces.append(f'<circle cx="{x_a}" cy="{y_a:.1f}" r="5" class="general-point"/>')
        pieces.append(f'<circle cx="{x_b}" cy="{y_b:.1f}" r="5" class="system-point"/>')
        pieces.append(f'<text x="{x_a - 28}" y="{y_a + 4:.1f}" class="value">{sat_a:.0f}</text>')
        pieces.append(f'<text x="{x_b + 14}" y="{y_b + 4:.1f}" class="value">{sat_b:.0f}</text>')
        pieces.append(
            f'<text x="690" y="{y + 18}" class="delta {delta_class(float(row["core_delta"]))}">'
            f'{delta_text(float(row["core_delta"]))}</text>'
        )
    pieces.append("</svg>")
    return "".join(pieces)


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{escape(header)}</th>" for header in headers)
    body = "".join("<tr>" + "".join(cell for cell in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def render_report() -> str:
    responses = load_session_responses()
    pre_records = load_pre_survey()
    condition = condition_rows(responses)
    composites = composite_rows(responses)
    participants = participant_rows(responses)
    system_only = system_only_rows(responses)
    pre = pre_summary(pre_records)

    positive_deltas = [row for row in condition if row["direction"] == "positive" and row["delta"] > 0]
    negative_worse = [row for row in condition if row["direction"] == "negative" and row["delta"] > 0]
    general_preferred = [row for row in condition if row["direction"] == "positive" and row["delta"] < 0]

    composite_table = table(
        ["묶음 지표", "일반 채팅", "AI 시스템", "차이(B-A)"],
        [
            [
                f"<td>{escape(str(row['label']))}</td>",
                f"<td>{float(row['일반 채팅']):.2f}</td>",
                f"<td>{float(row['AI 아이데이션 시스템']):.2f}</td>",
                f"<td class='{delta_class(float(row['delta']))}'>{delta_text(float(row['delta']))}</td>",
            ]
            for row in composites
        ],
    )

    condition_table = table(
        ["문항", "방향", "일반 채팅", "AI 시스템", "차이(B-A)"],
        [
            [
                f"<td>{escape(str(row['label']))}</td>",
                f"<td>{'높을수록 좋음' if row['direction'] == 'positive' else '낮을수록 좋음'}</td>",
                f"<td>{float(row['general']):.2f}</td>",
                f"<td>{float(row['system']):.2f}</td>",
                f"<td class='{delta_class(float(row['delta']), str(row['direction']))}'>{delta_text(float(row['delta']))}</td>",
            ]
            for row in condition
        ],
    )

    participant_table = table(
        ["참여자", "만족도 A→B", "재사용 A→B", "방향 결정감 A→B", "핵심 변화"],
        [
            [
                f"<td>{escape(str(row['participant']))}</td>",
                f"<td>{float(row['satisfaction_a']):.0f} → {float(row['satisfaction_b']):.0f}</td>",
                f"<td>{float(row['reuse_a']):.0f} → {float(row['reuse_b']):.0f}</td>",
                f"<td>{float(row['agency_a']):.0f} → {float(row['agency_b']):.0f}</td>",
                f"<td class='{delta_class(float(row['core_delta']))}'>{delta_text(float(row['core_delta']))}</td>",
            ]
            for row in participants
        ],
    )

    system_table = table(
        ["시스템 전용 문항", "평균", "해석 방향", "분포"],
        [
            [
                f"<td>{escape(str(row['label']))}</td>",
                f"<td>{float(row['mean']):.2f}</td>",
                f"<td>{'높을수록 좋음' if row['direction'] == 'positive' else '낮을수록 좋음'}</td>",
                f"<td>{bar(pct(float(row['mean'])), '#2f7d66' if row['direction'] == 'positive' else '#9a5b4f')}</td>",
            ]
            for row in system_only
        ],
    )

    method_rows = "".join(
        f"<li><b>{escape(method)}</b> <span>{count}명</span></li>"
        for method, count in pre["methods"].most_common()
    )
    ai_use_rows = "".join(
        f"<li><b>{escape(label)}</b> <span>{count}명</span></li>"
        for label, count in pre["ai_use"].most_common()
    )
    difficulty_rows = "".join(f"<li>{escape(item)}</li>" for item in pre["difficulties"])

    top_positive = ", ".join(f"{row['label']} {delta_text(row['delta'])}" for row in positive_deltas) or "뚜렷한 우위 없음"
    top_friction = ", ".join(f"{row['label']} {delta_text(row['delta'])}" for row in negative_worse) or "뚜렷한 증가 없음"
    top_general = ", ".join(f"{row['label']} {delta_text(row['delta'])}" for row in general_preferred[:4]) or "뚜렷한 우위 없음"

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>설문결과 분석보고서</title>
  <style>
    :root {{
      --ink: #1f2933;
      --muted: #6b7280;
      --line: #d8dee6;
      --bg: #f6f8fb;
      --panel: #ffffff;
      --general: #577590;
      --system: #2a9d8f;
      --good: #177245;
      --bad: #b34334;
      --warn: #a06000;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--bg);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.58;
    }}
    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 48px 28px 72px;
    }}
    header {{
      margin-bottom: 28px;
    }}
    .eyebrow {{
      color: var(--system);
      font-size: 13px;
      font-weight: 700;
      letter-spacing: .08em;
      text-transform: uppercase;
    }}
    h1 {{
      margin: 6px 0 10px;
      font-size: 34px;
      line-height: 1.2;
      letter-spacing: 0;
    }}
    h2 {{
      margin: 0 0 16px;
      font-size: 22px;
      letter-spacing: 0;
    }}
    h3 {{
      margin: 8px 0 10px;
      font-size: 17px;
      letter-spacing: 0;
    }}
    p {{
      margin: 0 0 12px;
    }}
    section {{
      margin-top: 24px;
      padding: 24px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: 0 12px 30px rgba(31, 41, 51, 0.05);
    }}
    .note {{
      color: var(--muted);
      font-size: 14px;
    }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-top: 20px;
    }}
    .kpi {{
      padding: 16px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fbfcfe;
    }}
    .kpi .num {{
      display: block;
      font-size: 28px;
      font-weight: 800;
      line-height: 1.1;
    }}
    .kpi .label {{
      margin-top: 6px;
      color: var(--muted);
      font-size: 13px;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      gap: 18px;
    }}
    .callouts {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-top: 16px;
    }}
    .callout {{
      border-left: 4px solid var(--line);
      padding: 12px 14px;
      background: #fbfcfe;
      border-radius: 0 8px 8px 0;
    }}
    .callout.goodish {{ border-color: var(--good); }}
    .callout.badish {{ border-color: var(--bad); }}
    .callout.warnish {{ border-color: var(--warn); }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 10px 10px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: middle;
    }}
    th {{
      color: #374151;
      background: #f0f4f8;
      font-size: 13px;
    }}
    .legend {{
      display: flex;
      gap: 16px;
      align-items: center;
      margin: 8px 0 14px;
      color: var(--muted);
      font-size: 13px;
    }}
    .dot {{
      display: inline-block;
      width: 10px;
      height: 10px;
      margin-right: 6px;
      border-radius: 50%;
      vertical-align: middle;
    }}
    .dot.general {{ background: var(--general); }}
    .dot.system {{ background: var(--system); }}
    .chart {{
      width: 100%;
      height: auto;
      display: block;
      overflow: visible;
    }}
    .axis, .grid {{
      stroke: #d5dbe3;
      stroke-width: 1;
    }}
    .grid {{
      opacity: .7;
    }}
    .label {{
      fill: #24313f;
      font-size: 14px;
      font-weight: 650;
    }}
    .value, .tick {{
      fill: #64748b;
      font-size: 12px;
    }}
    .tick.strong {{
      fill: #374151;
      font-weight: 700;
    }}
    .general {{ fill: var(--general); }}
    .system {{ fill: var(--system); }}
    .general-point {{ fill: var(--general); }}
    .system-point {{ fill: var(--system); }}
    .slope-up, .slope-down, .slope-flat {{
      stroke-width: 2.5;
      fill: none;
    }}
    .slope-up {{ stroke: var(--good); }}
    .slope-down {{ stroke: var(--bad); }}
    .slope-flat {{ stroke: #7b8794; }}
    .delta {{
      font-size: 13px;
      font-weight: 800;
    }}
    .good {{ color: var(--good); fill: var(--good); font-weight: 800; }}
    .bad {{ color: var(--bad); fill: var(--bad); font-weight: 800; }}
    .neutral {{ color: #6b7280; fill: #6b7280; font-weight: 800; }}
    .bar {{
      display: block;
      width: 100%;
      height: 10px;
      background: #e5e9ef;
      border-radius: 999px;
      overflow: hidden;
    }}
    .bar span {{
      display: block;
      height: 100%;
      border-radius: 999px;
    }}
    ul.compact {{
      margin: 0;
      padding-left: 18px;
    }}
    ul.compact li {{
      margin: 6px 0;
    }}
    ul.compact span {{
      color: var(--muted);
    }}
    .footer {{
      margin-top: 22px;
      color: var(--muted);
      font-size: 13px;
    }}
    @media (max-width: 820px) {{
      main {{ padding: 28px 16px 48px; }}
      .kpis, .grid-2, .callouts {{ grid-template-columns: 1fr; }}
      section {{ padding: 18px; }}
      h1 {{ font-size: 28px; }}
      table {{ font-size: 13px; }}
      th, td {{ padding: 8px; }}
    }}
  </style>
</head>
<body>
<main>
  <header>
    <div class="eyebrow">User Research Survey</div>
    <h1>설문결과 분석보고서</h1>
    <p class="note">사전 설문 6명, 세션 설문 12건(참여자별 일반 채팅 1회 + AI 아이데이션 시스템 1회)을 5점 척도 기준으로 요약했습니다. 표본이 작으므로 통계적 검정보다는 방향성 파악용 기술 분석으로 읽는 것이 적절합니다.</p>
    <div class="kpis">
      <div class="kpi"><span class="num">{len(pre_records)}명</span><div class="label">참여자 수</div></div>
      <div class="kpi"><span class="num">{len(responses)}건</span><div class="label">세션 설문 응답</div></div>
      <div class="kpi"><span class="num">{pre['expected_ai_helpfulness']:.2f}</span><div class="label">사전 AI 도움 기대 평균</div></div>
      <div class="kpi"><span class="num">n=6</span><div class="label">조건별 대응 비교</div></div>
    </div>
  </header>

  <section>
    <h2>핵심 요약</h2>
    <div class="callouts">
      <div class="callout goodish">
        <h3>AI 시스템의 강점</h3>
        <p>{escape(top_positive)}. 특히 사전 기대가 높았던 AI 도움감은 시스템 조건에서 근소하게 높았습니다.</p>
      </div>
      <div class="callout badish">
        <h3>주요 마찰</h3>
        <p>{escape(top_friction)}. 시스템이 탐색을 구조화하는 대신 방향 조정 부담과 불편감을 일부 키운 것으로 보입니다.</p>
      </div>
      <div class="callout warnish">
        <h3>일반 채팅 우위</h3>
        <p>{escape(top_general)}. 만족도와 재사용 의향은 전체 평균에서 일반 채팅이 더 높았습니다.</p>
      </div>
    </div>
  </section>

  <section>
    <h2>조건별 문항 평균</h2>
    <p class="note">파란색은 일반 채팅, 초록색은 AI 아이데이션 시스템입니다. 부정 문항은 점수가 낮을수록 긍정적으로 해석됩니다.</p>
    <div class="legend"><span><span class="dot general"></span>일반 채팅</span><span><span class="dot system"></span>AI 아이데이션 시스템</span></div>
    {condition_chart(condition)}
    {condition_table}
  </section>

  <section>
    <h2>묶음 지표 비교</h2>
    <p class="note">부정 문항은 역코딩해 같은 방향으로 묶었습니다. 따라서 이 표에서는 모든 지표가 높을수록 긍정적입니다.</p>
    {composite_table}
  </section>

  <section>
    <h2>개인별 반응 차이</h2>
    <p class="note">선 그래프는 만족도 변화이며, 오른쪽 핵심 변화는 만족도·재사용 의향·탐색 방향 결정감의 평균 차이(B-A)입니다.</p>
    {participant_chart(participants)}
    {participant_table}
  </section>

  <section>
    <h2>AI 시스템 전용 문항</h2>
    <p class="note">시스템 조건에서만 응답한 문항입니다. Challenger 흐름 방해는 낮을수록 좋고, 나머지는 높을수록 좋습니다.</p>
    {system_table}
    <p class="note">SCAMPER/Challenger 도움감 평균은 4.00으로 높지만, 시스템 동작 예측 가능성은 2.83으로 낮아 기능 가치는 있으나 작동 방식의 투명성이 보완 포인트로 보입니다.</p>
  </section>

  <section>
    <h2>사전 설문 배경</h2>
    <div class="grid-2">
      <div>
        <h3>AI 챗봇 사용 빈도</h3>
        <ul class="compact">{ai_use_rows}</ul>
      </div>
      <div>
        <h3>아이데이션 방법</h3>
        <ul class="compact">{method_rows}</ul>
      </div>
    </div>
    <h3>아이데이션에서 어렵다고 응답한 지점</h3>
    <ul class="compact">{difficulty_rows}</ul>
  </section>

  <section>
    <h2>해석 메모</h2>
    <p>이번 설문만 보면 AI 아이데이션 시스템은 “기능적 도움”은 확인되지만, 전체 경험 만족도에서는 일반 채팅을 넘어서지 못했습니다. 특히 방향 조정 어려움, 방향 전환 어려움, 불편감이 시스템 조건에서 증가해 구조화된 개입이 일부 참여자에게는 인지적 부담으로 작동했을 가능성이 큽니다.</p>
    <p>다만 개인별 차이가 커서 평균만으로 결론내리기 어렵습니다. 소미건·한예진처럼 시스템에서 만족도가 오른 참여자가 있는 반면, 황지웅은 일반 채팅 선호가 매우 강했습니다. 따라서 후속 분석에서는 코딩 결과와 사후 인터뷰를 개인 단위로 붙여 “어떤 사용자에게 스캐폴딩이 도움/부담이 되는가”를 보는 것이 더 설득력 있어 보입니다.</p>
  </section>

  <p class="footer">생성 기준: {escape(PRE_SURVEY.name)}, {escape(SESSION_SURVEY.name)} / 점수 범위 1-5</p>
</main>
</body>
</html>
"""


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(render_report(), encoding="utf-8")
    print(OUTPUT_HTML)


if __name__ == "__main__":
    main()
