import { useState } from "react";
import { useLanguage } from "../../context/LanguageContext";
import type { Lang } from "../../i18n/translations";
import type { SessionCondition } from "../../types/api";

type SetupScreenProps = {
  onStart: (condition: SessionCondition) => void;
  onDemo: () => void;
};

const copy: Record<
  Lang,
  {
    eyebrow: string;
    title: string;
    description: string;
    languageLabel: string;
    conditionLabel: string;
    conditions: Record<SessionCondition, { name: string; hint: string }>;
    start: string;
    demo: string;
    demoHint: string;
  }
> = {
  ko: {
    eyebrow: "IDEATION SETUP",
    title: "아이데이션을 시작할 준비",
    description: "진행 언어와 세션 방식을 선택하면 세션이 시작됩니다.",
    languageLabel: "언어 선택",
    conditionLabel: "세션 방식",
    conditions: {
      experimental: {
        name: "스캐폴딩",
        hint: "캔버스 + SCAMPER·Challenger 등 AI 개입이 함께하는 워크스페이스",
      },
      baseline: {
        name: "일반 채팅",
        hint: "캔버스 + 일반 AI 채팅 (SCAMPER 등 AI 개입 없음)",
      },
    },
    start: "시작하기",
    demo: "▶ 데모 자동 재생 보기",
    demoHint: "실제 유저테스트 세션 하나를 자동으로 재생합니다.",
  },
  en: {
    eyebrow: "IDEATION SETUP",
    title: "Ready to start ideation",
    description: "Choose the session language and mode, then begin.",
    languageLabel: "Language",
    conditionLabel: "Session mode",
    conditions: {
      experimental: {
        name: "Scaffolded",
        hint: "Canvas + AI interventions (SCAMPER, Challenger, …)",
      },
      baseline: {
        name: "General chat",
        hint: "Canvas + plain AI chat (no AI interventions)",
      },
    },
    start: "Start",
    demo: "▶ Watch demo autoplay",
    demoHint: "Automatically replays one real user-test session.",
  },
};

const CONDITION_ORDER: SessionCondition[] = ["experimental", "baseline"];

export function SetupScreen({ onStart, onDemo }: SetupScreenProps) {
  const { lang, setLang } = useLanguage();
  const [condition, setCondition] = useState<SessionCondition>("experimental");
  const text = copy[lang];

  return (
    <main className="setup-screen">
      <section className="setup-panel" aria-labelledby="setup-title">
        <div className="setup-panel__eyebrow">{text.eyebrow}</div>
        <h1 id="setup-title" className="setup-panel__title">
          {text.title}
        </h1>
        <p className="setup-panel__description">{text.description}</p>

        <div className="setup-panel__controls">
          <div className="setup-panel__field">
            <span className="setup-panel__label">{text.languageLabel}</span>
            <div className="setup-lang-toggle" role="group" aria-label={text.languageLabel}>
              <button
                type="button"
                className={`setup-lang-toggle__btn ${
                  lang === "ko" ? "setup-lang-toggle__btn--active" : ""
                }`}
                onClick={() => setLang("ko")}
              >
                한국어
              </button>
              <button
                type="button"
                className={`setup-lang-toggle__btn ${
                  lang === "en" ? "setup-lang-toggle__btn--active" : ""
                }`}
                onClick={() => setLang("en")}
              >
                English
              </button>
            </div>
          </div>

          <div className="setup-panel__field">
            <span className="setup-panel__label">{text.conditionLabel}</span>
            <div className="setup-lang-toggle" role="group" aria-label={text.conditionLabel}>
              {CONDITION_ORDER.map((value) => (
                <button
                  key={value}
                  type="button"
                  className={`setup-lang-toggle__btn ${
                    condition === value ? "setup-lang-toggle__btn--active" : ""
                  }`}
                  onClick={() => setCondition(value)}
                >
                  {text.conditions[value].name}
                </button>
              ))}
            </div>
            <span className="setup-panel__hint">{text.conditions[condition].hint}</span>
          </div>

          <button
            type="button"
            className="setup-panel__start"
            onClick={() => onStart(condition)}
          >
            {text.start}
          </button>

          <div className="setup-panel__demo">
            <button type="button" className="setup-panel__demo-btn" onClick={onDemo}>
              {text.demo}
            </button>
            <span className="setup-panel__hint">{text.demoHint}</span>
          </div>
        </div>
      </section>
    </main>
  );
}
