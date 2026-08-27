export type Lang = "ko" | "en";

const ko = {
  header: {
    finish: "마무리",
    finishDone: "세션 완료",
    finishConfirmLabel: "세션을 마무리할까요?",
    finishConfirmYes: "완료",
    finishConfirmCancel: "취소",
  },
  modeBadge: {
    diverge: "Diverge 모드",
    converge: "Converge 모드",
    baseline: "AI 채팅",
  },
  modeIntro: {
    featuresLabel: "자동 실행되는 AI 기능",
    diverge: {
      label: "Diverge — 탐색하는 단계",
      summary:
        "지금은 좋고 나쁨을 판단하지 않아도 돼요. 가능한 많은 방향을 탐색하며 생각을 넓혀가는 단계입니다.",
      tips: [
        "아이디어가 완성되지 않아도 괜찮아요 — 일단 꺼내보는 게 중요합니다",
        "캔버스에 노드를 추가하며 생각의 흐름을 시각화해보세요",
        "노드를 선택해 첨부하면 그 아이디어에 대해 더 깊이 이야기할 수 있어요",
      ],
      features: [
        { name: "SCAMPER", desc: "아이디어가 비슷해질 때 새로운 각도를 자동으로 제안해요" },
        { name: "Challenger", desc: "고착 위험이 감지되면 반론으로 생각의 방향을 흔들어드려요" },
        { name: "Blind Spot", desc: "자주 놓치는 관점이나 모순된 가정을 짚어드려요" },
      ],
    },
    converge: {
      label: "Converge — 좁혀가는 단계",
      summary:
        "지금까지 펼쳐놓은 아이디어를 정리하고, 가장 가능성 있는 방향을 함께 찾아갈 시간입니다.",
      tips: [
        "노드를 선택해 특정 아이디어를 중심으로 깊이 파고들어보세요",
        "지금 집중할 핵심 방향 하나를 선택해보는 게 목표입니다",
        "아이디어 간 연결선을 활용해 흐름을 정리해보세요",
      ],
      features: [
        { name: "Clustering", desc: "유사한 아이디어를 자동으로 묶고 그룹화해드려요" },
        { name: "Mode Suggestion", desc: "아이디어가 충분히 수렴되면 다음 단계를 제안해요" },
      ],
    },
  },
  chat: {
    placeholder: "메시지를 입력하세요...",
    placeholderWithNode: "첨부된 노드에 대해 질문하세요...",
    send: "전송",
    hint: "Enter로 전송 · Shift+Enter로 줄바꿈",
  },
  modeSwitch: {
    toConverge: "Converge로 전환",
    toDiverge: "Diverge로 전환",
    keepGoing: "계속 진행",
  },
  candidate: {
    add: "+ 캔버스에 추가",
    dismiss: "무시",
    added: "캔버스에 추가됨",
  },
  canvas: {
    emptyTitle: "캔버스가 비어 있어요",
    emptyDesc: "여기를 더블클릭하거나\n왼쪽 채팅에서 아이디어를 추가해보세요",
    hint: "더블클릭으로 노드 추가 · 핸들 드래그로 연결 · Delete 키로 삭제",
    newNode: "새 아이디어",
    editTitle: "더블클릭하여 편집",
    addChildTitle: "연결된 새 노드 추가",
  },
  autoAction: {
    scamper: "✦ SCAMPER",
    clustering: "◈ Clustering",
    blind_spot_check: "◉ Blind Spot",
    challenger: "⚡ Challenger",
    mode_switch_reflection: "→ Mode Reflection",
    modeSuggestion: "→ Mode Suggestion",
  },
  summary: {
    tag: "세션 완료",
    flow: "아이디에이션 흐름",
    openQuestions: "열린 질문",
    nextSteps: "다음 단계",
    download: "세션 로그 다운로드",
    downloadHint: "로그 파일이 자동으로 저장되었어요. 저장이 안 됐다면 아래 버튼을 눌러주세요.",
    close: "닫고 내용 보기",
    reopen: "요약 다시 보기",
    readonlyNote: "세션이 종료되어 읽기 전용이에요. 새 채팅이나 편집은 할 수 없어요.",
  },
};

const en: typeof ko = {
  header: {
    finish: "Finish",
    finishDone: "Session Done",
    finishConfirmLabel: "End this session?",
    finishConfirmYes: "Done",
    finishConfirmCancel: "Cancel",
  },
  modeBadge: {
    diverge: "Diverge Mode",
    converge: "Converge Mode",
    baseline: "AI Chat",
  },
  modeIntro: {
    featuresLabel: "Auto-activated AI Features",
    diverge: {
      label: "Diverge — Exploration Phase",
      summary:
        "No need to judge ideas yet. This phase is about exploring as many directions as possible and widening your thinking.",
      tips: [
        "Ideas don't need to be complete — just get them out",
        "Add nodes to the canvas to visualize your thinking",
        "Attach a node to chat to dive deeper into a specific idea",
      ],
      features: [
        { name: "SCAMPER", desc: "Suggests new angles when ideas start to feel repetitive" },
        { name: "Challenger", desc: "Challenges assumptions when fixation risk is detected" },
        { name: "Blind Spot", desc: "Flags overlooked perspectives and hidden assumptions" },
      ],
    },
    converge: {
      label: "Converge — Focus Phase",
      summary:
        "Time to organize what you've explored and find the most promising direction together.",
      tips: [
        "Attach a node to chat to dive deep into one idea",
        "Aim to choose one key direction to focus on",
        "Use edges on the canvas to organize your thinking",
      ],
      features: [
        { name: "Clustering", desc: "Automatically groups similar ideas together" },
        { name: "Mode Suggestion", desc: "Suggests the next phase when ideas converge enough" },
      ],
    },
  },
  chat: {
    placeholder: "Type a message...",
    placeholderWithNode: "Ask about the attached node...",
    send: "Send",
    hint: "Enter to send · Shift+Enter for new line",
  },
  modeSwitch: {
    toConverge: "Switch to Converge",
    toDiverge: "Switch to Diverge",
    keepGoing: "Keep going",
  },
  candidate: {
    add: "+ Add to canvas",
    dismiss: "Dismiss",
    added: "Added to canvas",
  },
  canvas: {
    emptyTitle: "Canvas is empty",
    emptyDesc: "Double-click here or\nadd ideas from the chat panel",
    hint: "Double-click to add · Drag handle to connect · Delete key to remove",
    newNode: "New idea",
    editTitle: "Double-click to edit",
    addChildTitle: "Add connected node",
  },
  autoAction: {
    scamper: "✦ SCAMPER",
    clustering: "◈ Clustering",
    blind_spot_check: "◉ Blind Spot",
    challenger: "⚡ Challenger",
    mode_switch_reflection: "→ Mode Reflection",
    modeSuggestion: "→ Mode Suggestion",
  },
  summary: {
    tag: "Session Complete",
    flow: "Ideation Flow",
    openQuestions: "Open Questions",
    nextSteps: "Next Steps",
    download: "Download session log",
    downloadHint:
      "Your log file was saved automatically. If it didn't download, use the button below.",
    close: "Close & review",
    reopen: "View summary",
    readonlyNote: "Session ended — read-only. New chat and editing are disabled.",
  },
};

export const translations: Record<Lang, typeof ko> = { ko, en };
export type T = typeof ko;
