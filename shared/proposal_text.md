# An AI-Scaffolded Ideation System for Creative Problem-Solving

**Project Proposal · Human-AI Interaction**
`Diverge + Converge scaffolding` · `AI as Challenger`

**Team:** SuSo — Suhyun Kim · Hyoeun So

---

## 01 — Introduction

AI-assisted ideation tools have proliferated rapidly, yet they share a fundamental limitation: they function primarily as reactive assistants — generating ideas on demand, summarizing content, or organizing existing material. This reactive model fails to address the deeper cognitive challenges designers face during ideation.

- **Design Fixation** — Anchoring on initial framings and failing to explore beyond them
- **Premature Convergence** — Collapsing on familiar solutions before the space is explored
- **Loss of Agency** — Feeling that AI is driving the session rather than supporting it

This project proposes an AI-scaffolded ideation and brainstorming tool for complex creative problem-solving contexts. The system addresses three challenges: (1) lack of structure in AI-assisted creative sessions, (2) insufficient support during the convergence phase of ideation, and (3) the absence of productive creative friction in human-AI collaboration. By positioning AI not merely as an assistant but as an active *provocateur* — one that intentionally disrupts, challenges, and reframes — our system aims to augment the depth and breadth of ideation in ways that passive tools cannot.

---

## 02 — Related Work

- **[CHI 2024] Supermind Ideator** (Heyman et al.) — Structured scaffolding around LLM interactions produces significantly more innovative ideas than raw chat access.
- **[CHI 2025] AIdeation** — A three-phase cycle (brainstorming → reference search → refinement) improved creativity, efficiency, and satisfaction among professional designers (p<.01).
- **[CHI 2025] Tools for Thought Workshop** — Introduced AI as *provocateur / antagonist / coach*: roles designed to induce productive cognitive discomfort rather than smooth assistance.

Despite this body of work, three gaps remain:

1. **Convergence phase neglect** — A meta-analysis of 61 ideation studies identifies idea evaluation and selection as the most neglected stage in AI-assisted ideation.
2. **Provocation as a feature** — No existing tool treats AI-driven disruption as a deliberate first-class design feature rather than an incidental side effect.
3. **Preserving user agency** — The structural conditions under which AI scaffolding preserves rather than undermines the user's sense of agency remain underexplored.

---

## 03 — Final Targets

This project aims to develop a tool that addresses three recurring problems — design fixation, premature convergence, and loss of agency — through structured AI intervention. The system targets two outcomes:

- **Outcome 01 — Ideation quality:** Users should explore a broader range of directions and organize ideas effectively without premature convergence, compared to unscaffolded free-form AI chat.
- **Outcome 02 — Sense of agency:** At the end of a session, users should feel that the output was something they created *with* AI — not something AI created *for* them.

---

## 04 — Approach

The system is a **canvas-based web ideation environment** structured around two toggleable modes: **Diverge** and **Converge**. Rather than following a linear sequence, users can move freely between modes as needed. The interface is split into two areas: a **chat panel (left 1/3)** for interacting with the AI, and a **canvas panel (right 2/3)** where ideas exist as nodes that can be freely arranged, connected, and branched. The canvas updates in real time as the conversation progresses, and users can directly edit it at any point.

Users begin either by entering a text description of their ideation topic in the chat, or by throwing initial ideas directly onto the canvas. From there, ideation proceeds through LLM chat. The AI can also suggest mode switches — when internal divergence quality and perspective-coverage scores reach a threshold, or when an unexplored direction is detected — supporting an organic cycle of divergence and convergence. The final output is the organized ideation content on the canvas: idea nodes, cluster groupings, and a summary of selected directions, ideas on hold, and unexplored areas.

### Diverge Moves — Structured reframing during divergence

The AI intervenes *after* the user submits an idea, applying one of two techniques:
- **SCAMPER** — the AI selects the most contextually appropriate lens from seven options (substitute, combine, adapt, modify, put to other uses, eliminate, reverse)
- **Analogize** — the AI surfaces analogous cases from other industries or domains with an explanation of relevance

The AI only responds after user input, preserving autonomy throughout.

### Converge Moves — AI-assisted evaluation and organization

- **Clustering** semantically groups accumulated ideas and presents an overview that users can relabel or rearrange.
- **Blind Spot Check** (available after clustering) surfaces unexplored directions; if the user accepts, the system transitions back into Diverge mode.
- All suggestions are advisory — final judgment rests with the user.
- A session summary is auto-generated organizing selected directions, ideas on hold, and unexplored areas.

The transition from Diverge to Converge is not announced explicitly. Instead, the system internally scores the quality and perspective-coverage of accumulated ideas; once a threshold is reached, it asks the user a reflective question — e.g., *"Do you feel your ideas have covered sufficiently diverse directions? (1–5)"* — allowing users to judge readiness themselves and transition naturally when they feel divergence is complete.

### Challenger — Intentional resistance across both modes

An AI intervention layer that runs across Diverge and Converge. Its purpose is not to assist but to deliberately introduce resistance: surfacing hidden assumptions, presenting conflicting stakeholder perspectives, or introducing constraints that force reframing.

- Triggered **automatically by the system** — activated when divergence/convergence scores indicate design fixation — rather than being user-initiated, to prevent over-reliance and overuse.
- Intensity and manner of each challenge are internally calibrated to avoid users dismissing ideas without genuine evaluation.
- All interventions take the form of **questions or reframings, never direct suggestions**.
- An anti-bias prompt is embedded in the system to reduce the risk of the AI inadvertently steering users toward a particular direction through its framing.

### User Study Design

The study follows a **within-subjects** design. 6 university students will experience both conditions, counterbalanced to control for order effects. Both conditions use the same canvas environment, the same topic, and 20 minutes per condition. Total session time is approximately 1 hour, including a pre-session survey, two ideation conditions, and a post-session survey and semi-structured interview.

| | Condition A — Experimental | Condition B — Baseline |
|---|---|---|
| Interface | Same canvas | Same canvas |
| AI | Diverge Moves + Converge Moves + Challenger fully enabled | Free-form AI chat (no scaffold; users interact with AI directly) |

The sole variable being compared is the **presence or absence of AI scaffold structure**.

**Pre-session survey**
- Ideation experience and habits
- Familiarity with AI tools

**Qualitative measures**
- Think-aloud protocols during sessions
- Post-session semi-structured interviews
- Sense of agency and self-directedness
- Moments of friction or confusion
- Response to AI interventions (Challenger, mode switch prompts)
- How design fixation manifested (via think-aloud analysis)

> Given the two-person team scale, analysis prioritizes in-depth qualitative findings over statistical significance. Design fixation will be assessed qualitatively through think-aloud analysis rather than quantitative metrics.

---

## 05 — Milestones

| Phase | Deadline | Deliverables |
|---|---|---|
| Phase 1 — Service Planning | by May 1 | Finalized system architecture, interaction design, UI wireframes, core feature specification |
| Phase 2 — Development & Deployment | by May 15 | Working prototype deployed; all core components functional (Diverge Moves, Converge Moves, Challenger) + baseline condition configured |
| Phase 3 — User Research | by May 31 | User study completed; data collected (think-aloud recordings, session logs, surveys, interviews) |
| Phase 4 — Analysis & Outcomes | by June 16 | Data analysis complete; findings synthesized; final report and presentation prepared |

---

## 06 — Specialties and Roles

**Suhyun — Service Planning & UX/UI Design**

Leads end-to-end service design: user research synthesis, interaction design, and UI implementation. Responsibilities include translating the scaffolding model into concrete user flows and interface components; designing the nonlinear idea canvas and its interaction grammar; specifying the UX logic for mode-switching between diverge and converge phases; and crafting interaction patterns for the Challenger so its intentional friction is productive rather than alienating. Suhyun also leads user study protocol design and facilitates sessions during the research phase.

**Hyoeun — System Implementation**

Responsible for AI feature implementation and backend development. Responsibilities include designing and optimizing prompts so that the LLM can deliver appropriate interventions at each stage of ideation; implementing the AI intervention logic for both Diverge and Converge phases; integrating AI features with Suhyun's interface designs to build a functioning system; configuring both study conditions (experimental and baseline); and setting up data collection infrastructure for the user study.

---

## 07 — Expected Challenges

- **Achieving meaningful AI intervention through prompt engineering alone** — The system's core depends on the AI delivering contextually appropriate interventions consistently and at the right moment. How reliably this can be achieved through prompt engineering and in-context learning alone — without fine-tuning — remains uncertain, and will require iterative prompt design and testing.
- **Calibrating the Challenger's friction level** — If interventions are too mild, the Challenger becomes indistinguishable from a general assistant. If too forceful, users may experience frustration rather than creative stimulation. Finding the right level and making it adjustable will require careful pilot testing and iterative refinement.
- **Preventing over-reliance on AI** — Prior research consistently shows that excessive dependence on AI output leads to design fixation and reduced divergent thinking. The system requires users to contribute before the AI responds, but sustaining that balance across an entire session will demand careful interface design decisions.
- **Designing a UI that carries structure without feeling constraining** — The system must provide structured scaffolding without making users feel trapped by it. Designing a canvas interface that supports the free flow of ideation while remaining intuitive presents a non-trivial design challenge.
- **Measuring effectiveness in the user study** — Creativity and idea quality are inherently difficult to quantify. Metrics like idea count or diversity alone may not fully capture the system's practical value, and operationalizing constructs like sense of agency or session satisfaction will require careful consideration.

---

## 08 — Project Success Definition

- **Worst case** — The system is implemented, but scaffold-based interventions fail to produce an experience meaningfully distinct from free-form AI chat. Users perceive the scaffold as an unnecessary constraint rather than a helpful structure, and the core design intent cannot be validated.
- **Average case** — The system functions as intended, but the user study reveals no clear difference between conditions. Qualitative feedback nonetheless yields insight into why the effect was insufficient — particularly around the Challenger's timing or intensity — pointing toward concrete directions for improvement.
- **Best case** — The system is well implemented, and participants report higher sense of agency and greater satisfaction with ideation outcomes in the experimental condition compared to baseline. Qualitative data yields specific insight into which intervention patterns were effective and how the Challenger contributed to expanding the exploration space.

---

## 09 — LLM Usage

> This proposal was developed with the assistance of Claude (Anthropic). Claude was used during early ideation to explore and refine the system concept, and later to support proposal writing and revision, and translate Korean-drafted sections into English.
