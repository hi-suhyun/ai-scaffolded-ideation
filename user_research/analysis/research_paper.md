# IdeaFlow: Designing an AI-Scaffolded Ideation System through Diverge–Converge Support

**Suhyun Kim · Hyoeun So**  
Yonsei University · CAS4127 Human–AI Interaction

---

## Abstract

AI-based ideation tools have rapidly proliferated, but many remain chat-style assistants that generate ideas in response to user requests. This report presents the development process and user study results of **IdeaFlow**, an AI-scaffolded ideation system that combines *Diverge* and _Converge_ modes with a _Challenger_ intervention that questions assumptions and directions. The system combines a structured AI chat panel with a canvas where ideas are managed as connected nodes. We conducted comparative sessions with six university students, each using both the scaffolding condition and a free-form general-chat baseline, and analyzed logs, utterance coding, and post-study interviews together. The user study suggests that scaffolding may shift the focus of dialogue from solution generation to problem-space restructuring rather than uniformly increasing the number of ideas. At the same time, two opposing failure patterns were observed: *early convergence*, in which users became tied to a specific direction too soon, and *directional drift*, in which users followed the AI's question flow without enough critical judgment and lost their direction. Perceived agency also appeared as a temporally changing experience rather than a single evaluation of the whole session, and session summaries could blur authorship when they did not distinguish AI contributions from user contributions. Based on these observations, we present design recommendations for scaffolded AI ideation tools.

**Keywords:** ideation, creativity support tools, AI scaffolding, diverge–converge, design fixation, human–AI collaboration, agency

---

## 1. Introduction

Ideation—the generative phase of creative problem solving—is one of the cognitively demanding activities performed by designers and knowledge workers. It requires users to keep a problem in mind while exploring a broad and ill-defined solution space, evaluating partial ideas, and resisting the tendency to fall back on familiar frames [1]. Recent advances in large language models (LLMs) have led to a rapid spread of AI tools that position themselves as ideation partners [2, 3].

However, chat-based interaction alone has difficulty addressing the structural challenges of ideation sessions. _Design fixation_, in which early examples anchor subsequent thinking and narrow the exploration space [4], _early convergence_, in which users settle on plausible solutions before sufficiently exploring the space, and questions of _authorship and agency_, in which it becomes unclear who drove the final output as AI contributions increase, pose design challenges that are different from simply generating more ideas.

To address these structural difficulties, we designed and implemented **IdeaFlow**, an AI-scaffolded ideation system. The system introduces three components that distinguish it from free-form AI chat: (1) a _Diverge mode_ that applies SCAMPER [12] to keep the exploration space open; (2) a _Converge mode_ that provides AI-assisted clustering, blind-spot detection, and structured summaries; and (3) a resistant intervention layer, the _Challenger_, that automatically presents hidden assumptions, conflicting perspectives, and reframings when the system detects fixation. The system combines an AI chat panel with a node canvas where ideas accumulate as connectable and editable nodes, providing structural memory across the session.

To examine whether the implemented system achieved its intended effects and what should be improved, we conducted a within-subject counterbalanced user study with six university students comparing the scaffolding condition with a free-form chat baseline. The evaluation focused on whether the system achieved the design goals described in Section 3.1 through the three components above. The specific evaluation goals are presented in Section 4.

Our analysis identifies two design tensions. First, structured scaffolding can trap users in a narrow direction, but it can also make users too readily follow the AI's question flow and lose their sense of direction. Second, agency appeared not as a stable attribute evaluated once after the session, but as an experience that varied with the phase of the session and with how system outputs were presented.

---

## 2. Background and Design Rationale

### 2.1 AI-Assisted Ideation

Creativity support tools (CSTs) have a long history in HCI, ranging from mind-mapping software to structured brainstorming platforms [5]. The integration of LLMs has dramatically expanded what CSTs can provide. Heyman et al. [2] showed that structured prompts and specialized UI in the Supermind Ideator system could lead to more innovative idea outputs than ChatGPT or solo work. AIdeation [3] proposed a system that supports brainstorming, reference image exploration, and recombination for concept designers' early ideation, and reported improvements in creativity, efficiency, and satisfaction in a study with professional designers. These results show that the _interaction structure_ itself, not only the capability of an LLM, can affect ideation experiences and outputs, and they motivate the scaffolding approach in this project.

### 2.2 The Diverge–Converge Model

Rooted in Wallas's stage theory of creative cognition [6] and research on divergent thinking [7], and operationalized in design thinking practice [8, 9], the diverge–converge model treats ideation as two qualitatively different phases: a generative phase that maximizes the breadth and diversity of exploratory concepts, and a convergent phase that organizes, evaluates, and selects among them. Research on design fixation [4] and the tension between consolidation and flexibility in collaborative information seeking [10] shows that balancing exploration and organization is an important design concern.

### 2.3 Design Fixation and SCAMPER

Design fixation refers to the tendency of designers to anchor on an initial solution concept and explore variations of it rather than substantially new directions [4, 11]. SCAMPER [12]—an acronym for seven creative transformations: Substitute, Combine, Adapt, Modify, Put to other uses, Eliminate, and Reverse—has been used as an educational intervention that provides an explicit cognitive vocabulary for breaking fixation. We implement SCAMPER as an AI reframing move within Diverge mode.

### 2.4 AI as Provocateur and Challenger

Recent discussions represented by the CHI 2025 Tools for Thought Workshop [13] propose positioning AI not as a helper but as a _provocateur_ or *antagonist*: a partner that induces productive cognitive discomfort. This framing responds to the known risk of overreliance on generative AI [14]. The Challenger component in this project implements this provocateur role as a first-class system feature triggered automatically, rather than only on user request.

### 2.5 Agency in Human–AI Collaboration

In human–AI creative sessions, the question of who drives and evaluates the output has been treated as an important dimension in evaluating co-creative experiences [15]. Because generative AI can quickly propose outputs, it becomes important to design interactions so that users can recognize where they exercised their own judgment and contribution. This project focuses less on a single post-session satisfaction or preference score and more on how the sense of agency shifts within the session.

---

## 3. System Design

### 3.1 Design Goals

The design of IdeaFlow focuses less on listing features and more on how the system addresses specific difficulties observed in ideation. We implemented the system around three design goals. First, keep the exploration space broad so that users do not fixate on early solutions. Second, externalize ideas not as a simple list but as structural memory that retains questions, assumptions, and constraints together. Third, design the form of AI intervention around questions, options, and reframing so that AI acts as scaffolding that challenges and supports user judgment rather than as a tool that generates ideas on the user's behalf. The interface and mode structure below are the concrete mechanisms for implementing these goals.

### 3.2 Interface

IdeaFlow is a browser-based web application with a split-panel interface. The left third of the screen is an AI **chat panel** where the user interacts with the LLM, and the right two-thirds is an ideation **canvas**: a node-based visual workspace where substantive ideas, questions, assumptions, and directions are represented as labeled nodes. Node types are _Idea_, _Question_, _Assumption_, _Constraint_, and *Cluster*. As the conversation progresses, the AI automatically suggests nodes to add to the canvas, and users can accept, reject, or edit them. Nodes persist throughout the session and can be expanded through connections, clustering, and sub-conversations. This structure was designed from a scaffolding perspective [16], helping users extend the thinking activity they can currently perform by one step. The canvas functions as *structural memory*. At the end of each session, the system automatically generates a structured summary consisting of the session title, flow, key nodes, unresolved questions, and next steps.

<figure class="figure figure-wide">
  <img src="interface.png" alt="IdeaFlow interface">
  <figcaption>Figure 1. IdeaFlow interface: the AI chat panel on the left (diverge/converge mode badges, auto-intervention indicators, and message input) and the node canvas on the right (connectable idea nodes and minimap).</figcaption>
</figure>

### 3.3 AI Intervention Modes

AI intervention consists of Diverge and Converge modes, plus a Challenger layer that operates across both modes.

**Diverge mode.** In this mode, the AI is instructed to maximize exploration breadth. For each user contribution, it responds with reframings and questions that open hidden assumptions, alternative users, analogies, and unexplored directions. In addition, when a **SCAMPER** intervention is automatically triggered, the system selects the most contextually appropriate lens among the seven lenses (Substitute, Combine, Adapt, Modify, Put to other uses, Eliminate, Reverse) and applies it to the most recent one or two nodes. All suggestions are framed as questions or reframings rather than direct solutions, preserving the user's evaluative role.

**Converge mode.** In this mode, the AI shifts from expansion to organization. **Clustering** groups accumulated canvas nodes into semantic clusters, labels each cluster, and presents an overview that the user can relabel or rearrange. Meanwhile, **Blind Spot Check** identifies underexplored perspectives such as non-mainstream users, failure states, constraints, and dependencies, and prompts renewed divergence; it is triggered in Diverge mode. Diverge–Converge mode switching is not forced but mediated through reflective prompts. When the auto-intervention judge evaluates the canvas and recent dialogue and determines that the current phase has progressed sufficiently, the system asks an open question that lets the user assess their own state, such as "Do the directions explored so far feel sufficiently diverse?" The user decides whether to switch.

**Challenger.** This is a third intervention layer that operates across both modes. Unlike Diverge and Converge moves, the Challenger is triggered _proactively_ without user request. When the auto-intervention judge determines that the canvas is fixated on one dominant assumption or a single direction, under conditions such as at least five nodes and two user messages, it proposes a Challenger intervention. Its purpose is not support but intentional disturbance: to reveal hidden assumptions, present conflicting stakeholder perspectives, or reframe the problem in a substantially different way. All Challenger interventions take the form of questions rather than direct suggestions, and bias-prevention instructions embedded in the system prompt prevent the AI from steering users toward a particular direction.

### 3.4 System Operation and Implementation

For each turn, the system uses the user input, current mode, canvas state, and conversation history together. In the scaffolding condition, AI response generation and auto-intervention judgment are separated. The response generation module creates the chat reply and candidate nodes to add to the canvas, while the auto-intervention judge determines whether one of SCAMPER, Blind Spot Check, Challenger, Clustering, or a mode-switch suggestion is needed based on the recent dialogue and canvas state. A proposed intervention is shown to the user only if it passes gates for the current mode, minimum interaction amount, and cooldown. Users can accept, edit, or reject node candidates and interventions, and the result is reflected back into the canvas and the next dialogue context.

<figure class="figure figure-wide">
  <img src="diagrams/02_message_pipeline.svg" alt="IdeaFlow scaffolding pipeline">
  <figcaption>Figure 2. IdeaFlow scaffolding pipeline. For each turn, the system uses user input, current mode, canvas state, and dialogue history together to generate AI responses and candidate nodes. A separate auto-intervention judge proposes interventions when needed, but they are displayed only after passing mode, interaction-count, and cooldown gates. Users can accept, edit, or reject nodes and interventions, and all interactions are stored as session logs.</figcaption>
</figure>

In the baseline condition, the auto-intervention judge, mode-switch suggestions, and AI-driven node suggestions were disabled, leaving only free-form AI chat. The implementation consists of a React client and a FastAPI server, and runtime LLM calls use the OpenAI GPT API. Chat turns, node candidate acceptance and rejection, mode switches, and auto-intervention events were stored as session logs and used in the user study analysis.

---

## 4. User Study

This user study focused on whether the system achieved the three design goals described in Section 3.1 in actual use. It was organized around the following three evaluation goals:

**Evaluation Goal 1 (Exploration breadth and depth / Design Goal 1).** To examine whether the goal of keeping the exploration space broad worked, we investigate how scaffolding changes perceived ideation diversity and depth compared with free-form AI chat.

**Evaluation Goal 2 (Agency / Design Goals 2 and 3).** To examine whether the goal of supporting user judgment rather than generating ideas on the user's behalf worked, we investigate how scaffolding affects users' perceived agency over the output.

**Evaluation Goal 3 (Intervention patterns / Design Goal 3).** To examine whether interventions designed as questions, options, and reframings worked as intended, we investigate which AI intervention patterns were experienced as effective or counterproductive.

### 4.1 Participants

Six university students aged 19–25 were recruited through convenience sampling within a single university. All participants had experience using AI tools, with ChatGPT and Gemini mentioned most frequently. No participant had used a structured ideation system similar to the system in this project. Participants received written study information before giving consent and were informed that they could withdraw at any time.

### 4.2 Study Design

We used a **within-subject counterbalanced design** in which each participant experienced both the scaffolding condition (SC) and the free-form chat baseline condition (BL).

**Table 1. Counterbalanced study design.**

| Group | Participants (n=3 each) | Session 1 | Session 2 |
| ---- | --------------- | --------------------- | --------------------- |
| A | P1, P2, P3 | SC / Team project conflict | BL / Smartphone use before sleep |
| B | P4, P5, P6 | BL / Team project conflict | SC / Smartphone use before sleep |

All sessions were conducted under the same experimental environment and procedure. In the baseline condition, scaffolding features such as Diverge/Converge modes, Challenger, and AI-driven node suggestions were disabled.

### 4.3 Materials and Procedure

**Ideation tasks.** We presented two open-ended problem situations and asked participants to *conceptualize a service* that addresses each problem, rather than simply list solutions:

_Topic A — Team project conflict:_ "University students often experience stress in team projects due to uneven role distribution, scheduling difficulties, and free-riding. Let us conceptualize a service that addresses this problem."

_Topic B — Smartphone use before sleep:_ "University students often use smartphones excessively before going to bed, which lowers sleep quality. Let us conceptualize a service that addresses this problem."

**Procedure.** Each session followed a standardized protocol: (1) pre-study briefing [17] (3–5 minutes); (2) pre-survey; (3) Session 1 ideation; (4) brief post-survey for Session 1; (5) break; (6) Session 2 ideation; (7) brief post-survey for Session 2; and (8) semi-structured post-study interview. Sessions were screen-recorded, and post-study interviews were audio-recorded.

### 4.4 Data Collection and Analysis

Data sources included session logs, audio transcripts, post-survey responses, and semi-structured interview transcripts. Given the small sample size (N = 6) and the qualitative nature of the evaluation, the analysis focused on usage patterns and design improvements rather than statistical inference. We repeatedly reviewed interview transcripts and session logs and organized recurring experience patterns and exceptions according to the three evaluation goals.

To complement the qualitative analysis, we also conducted a quantitative pattern analysis by classifying available dialogue turns with an utterance coding scheme. User utterances were divided into three top-level categories—_request/acceptance_, _generative_, and _critical/reflective_—and detailed codes such as U-ID (idea proposal), U-AS (assumption statement), and U-EQ (exploratory question). AI utterances were coded as AI-SOL (solution proposal), AI-ANS (answer/explanation), AI-PRB (exploration prompt), AI-CHG (assumption challenge/reframing), and related codes. AI utterance coding was used not as a separate evaluation to prove effects, but as a supplementary analysis to confirm what kind of AI response structure participants actually interacted with in each condition. Each turn also recorded whether it was a direct answer to an option (`is_option_answer`), the immediately preceding AI move, and whether an auto action occurred. A total of 219 turns were coded: 104 user turns and 115 AI turns. Because the sample is small, we interpreted the data through recurring dialogue structures, within-participant changes, and responses immediately after interventions rather than through tests of statistical significance.

---

## 5. Results

### 5.1 Quantitative Patterns from Utterance Coding

Before presenting qualitative findings, we report structural patterns repeatedly observed in the quantitative coding of dialogue turns across the two conditions. There are two main conclusions. First, as intended, the scaffolding condition produced a response structure centered more on questions and reframing than on solution proposals. Second, in this condition, users shifted toward restructuring the problem space through assumption statements and exploratory questions rather than directly proposing more ideas.

**AI utterance coding confirms the difference in response structure between the two conditions.** The scaffolding condition was designed to guide user thinking through questions, options, assumption challenges, and reframing rather than directly proposing solutions. The AI utterance coding below provides contextual information about what response structure participants actually interacted with in the two conditions. At the category level, the AI in the baseline condition was dominated by *directive/answer-type* moves (86.5%), while this dropped to 23.8% in the scaffolding condition. *Divergent/challenging* moves increased from 9.6% to 71.4%, while *organizing/convergent* moves remained low in both conditions (3.8% and 4.8%).

**Table 2. AI utterance structure by condition.**

| AI code | Meaning | Baseline | Scaffolding | Difference |
| ------- | ------------------ | ----: | -------: | ------: |
| AI-SOL | Solution proposal | 57.7% | 12.7% | −45.0%p |
| AI-ANS | Answer/explanation | 28.8% | 11.1% | −17.7%p |
| AI-PRB | Exploration prompt | 0.0% | 19.0% | +19.0%p |
| AI-CHG | Assumption challenge/reframing | 9.6% | 52.4% | +42.8%p |

A notable point is that questions were also frequent in the baseline condition. Based on the final move of each AI turn, 34 of 52 baseline turns ended with AI-PRB. The condition difference is clearer not in whether questions appeared, but in what the AI did before asking them. The baseline condition tended to provide solutions or explanations first and attach a follow-up question at the end, whereas the scaffolding condition made questions, options, and assumption challenges the substance of the response. Similarly, AI-CHG was not exclusive to scaffolding; the difference lay in frequency and systematicity (primary-code baseline 9.6% vs. scaffolding 52.4%). Table 2 therefore serves as a condition check for interpreting later user responses.

**Top-level categories stay similar, while detailed codes are redistributed.** Within this difference in response structure, top-level category proportions of user utterances differed little across conditions (request/acceptance 44.2% → 44.2%, generative 30.8% → 28.8%, critical/reflective 25.0% → 26.9%). At the detailed-code level, however, the character of the dialogue clearly changed.

**Table 3. User utterance detailed-code proportions by condition.**

| Code | Meaning | Baseline | Scaffolding | Difference |
| ---- | ------------- | ----: | -------: | ------: |
| U-ID | Idea proposal | 13.5% | 1.9% | −11.6%p |
| U-AS | Assumption statement | 1.9% | 13.5% | +11.6%p |
| U-EQ | Exploratory question | 0.0% | 11.5% | +11.5%p |

Within-participant changes support the same conclusion. In the top-level categories, all three categories split evenly with three increases and three decreases. At the detailed-code level, however, the direction was consistent: U-AS increased for three participants and decreased for none (mean +8.0%p), U-EQ increased for two and decreased for none (mean +8.3%p), and U-ID increased for one and decreased for three (mean −10.7%p). This pattern shows that in the scaffolding condition, user utterances shifted toward assumption statements and exploratory questions rather than toward more direct idea proposals.

**Individual differences strongly mask condition effects.** Effects that canceled out in the overall average diverged when viewed as within-subject changes (Table 4). P3 showed the largest shift: request/acceptance decreased from 62.5% to 10.0%, while generative utterances increased from 12.5% to 50.0%. P4 also shifted direct idea proposals into assumption statements and exploratory questions. In contrast, P1 was a meta-oriented user whose baseline condition already had 55.6% critical/reflective utterances, so the condition difference was small. Request/acceptance especially increased for P2, P5, and P6 but decreased for P1 and P3, canceling out in the overall average. In this distribution, it is difficult to explain the condition effect through averages alone; within-participant changes and post-intervention responses must be considered together. Participant-level detailed-code changes are included in Appendix A.

**Table 4. Participant-level utterance category proportions (baseline → scaffolding, %).**

| Participant | Request/acceptance | Generative | Critical/reflective |
| ------ | -----------: | ----------: | ----------: |
| P1 | 33.3 → 25.0 | 11.1 → 25.0 | 55.6 → 50.0 |
| P2 | 33.3 → 100.0 | 33.3 → 0.0 | 33.3 → 0.0 |
| P3 | 62.5 → 10.0 | 12.5 → 50.0 | 25.0 → 40.0 |
| P4 | 31.2 → 33.3 | 50.0 → 40.0 | 18.8 → 26.7 |
| P5 | 36.4 → 71.4 | 45.5 → 14.3 | 18.2 → 14.3 |
| P6 | 100.0 → 75.0 | 0.0 → 12.5 | 0.0 → 12.5 |

Direct option answers, local responses immediately after interventions, and the convergence of quantitative and qualitative patterns for P2 and P5 are discussed with the qualitative findings in Sections 5.3–5.4, which address Evaluation Goals 3 and 2.

### 5.2 Perceived Ideation Diversity: Possible Effects of Order and Topic

Participants showed different response patterns between the two groups when asked which condition produced more diverse ideas. All three participants in Group A, who experienced scaffolding first, said that the baseline general chat condition produced more diverse ideas. In Group B, by contrast, P5 and P6 evaluated the scaffolding condition as more diverse. The exception in Group B, P4, preferred general chat in terms of breadth but clearly articulated a complementary relationship between the two conditions:

> "The session that produced more ideas was general chat, and the second session went deeper. It would be good if the two were combined somewhere in the middle."  
> — P4 (Group B)

This difference may mix the effects of exposure order and topic. Because condition and topic were crossed together, this user study cannot separate the two effects. Still, as P4's statement suggests, some participants associated general chat with the *breadth* of ideas and scaffolding with the *depth* of thinking.

Another reason the difference in perceived diversity cannot be attributed only to condition is the user's prompting strategy. In the baseline chat session, P1 gave a meta-instruction to "suggest again using unexpected references and combinations, not simple one-to-one matching," and evaluated that session as more diverse. In utterance coding, P1's meta/process instruction (U-MP) appeared as 33.3% in the baseline condition and 0% in the scaffolding condition. Thus, the baseline's high diversity evaluation reflected not only the condition, but also an active prompting strategy that induced divergence.

Across both groups, all participants preferred the baseline condition for *ease of use*:

> "Because I had to think with diverge and converge separated like pamphlets, it felt a bit different from how I usually use AI, so it was awkward and hard to use."  
> — P1 (Group A)

Post-survey responses also support this ambivalent evaluation. The system condition was similar to the baseline in perceived AI helpfulness (4.17 vs. 4.00), but lower in overall satisfaction (4.00 vs. 4.33), diverse exploration (3.67 vs. 4.00), and willingness to reuse (3.67 vs. 4.33). In other words, even if scaffolding provided functional help, its structure did not immediately translate into a more diverse or satisfying experience. Items about exploration control and fixation are discussed in Section 5.3, and agency-related items in Section 5.4.

### 5.3 AI Intervention Patterns: Local Effects and Two Failure Types

Evaluation Goal 3 examines which intervention patterns were experienced as effective or counterproductive. In this user study, both directions were observed. First, there were signs that scaffolding's structural interventions worked _locally_. At the same time, two ways in which the structure failed appeared: *early convergence* and _directional drift_.

**Auto-intervention logs support the interpretation of intervention patterns.** Because we did not conduct a separate pre-check under an independent evaluation condition, the auto-intervention analysis is a supplementary post hoc reading of the six scaffolding-session logs recorded during the user study. Across the six sessions, auto interventions were triggered 11 times in total: SCAMPER 5, Challenger 3, Blind Spot Check 2, and Clustering 1. In post hoc labeling, 8 of the 11 triggers were appropriate, and 10 responses were contextually appropriate. Problems appeared more often in timing than in whether the intervention should exist at all.

These logs should be read in the context of the short user study sessions. IdeaFlow was originally designed for longer ideation processes and includes multiple auto-intervention functions, but the study sessions were compressed to roughly 10–20 minutes. During testing, auto-intervention conditions and cooldowns were set relatively tightly so participants could experience the key features. As a result, SCAMPER fired very early in some sessions, such as P5's seventh turn and another session's ninth turn, introducing reframing before the canvas and problem understanding had sufficiently accumulated. This may partially explain the early convergence experiences described below. Conversely, even under these compressed conditions, Challenger fired in only three of the six sessions (P3, P4, and P5), once per session and in the latter half. This observation explains the interview result that Challenger experience was limited (Section 5.5).

**The scaffolding effect is clearer in local responses immediately after interventions.** Effects that canceled out in whole-session averages pushed users toward problem definition, assumption statements, and exploratory questions immediately after specific interventions. In the scaffolding condition, 6 of 8 user responses immediately after AI-CHG were generative (4) or critical/reflective (2), and the same was true for 6 of 9 responses immediately after auto actions. After SCAMPER specifically, 3 of 4 responses were generative.

**Option-based scaffolding can produce structured responses rather than passive reactions.** Direct option answers roughly doubled under scaffolding (baseline 11.5% → scaffolding 23.1%). However, among 12 scaffolding responses that answered options, 9 were not simple requests but generative (6) or critical/reflective (3). Thus, option answers did not simply mean shallow menu selection. When users accepted a frame proposed by AI, they sometimes explained their reasons or added their own judgment within that frame. Because this is only a supplementary pattern observed in a small sample, we use it as supporting evidence for qualitative interpretation rather than presenting it as a separate table.

Despite these local effects, two ways in which structured AI guidance failed were observed together.

**Early convergence** was observed in P2 and P1, both in Group A. In both cases, the system's persistent question pattern created an anchoring effect. The following quotes are from P2.

> "I wanted to get out of that direction, but I felt kept trapped by the system."  
> — P2 (Group A)

> "It felt too much like it had already set a direction and was trying to pull me along."  
> — P2 (Group A)

**Directional drift** was observed only in P5 (Group B), and it had a different character from early convergence. This was not a case in which the user strongly felt constrained; rather, the user reported losing the original direction by following the AI's sequence of questions without sufficiently evaluating it. Because this is a single case, generalization requires caution, but the quantitative pattern points in the same direction.

> "Because I followed the questions without thinking about why they were being asked, it felt like I was going off track. I overtrusted the AI's questions, and when I came to my senses, the direction had shifted, so I had to correct it again."  
> — P5 (Group B)

The two patterns have different experiential characteristics. Early convergence appeared as an immediate experience of constraint and frustration, while directional drift appeared as a delayed realization, after the session had progressed, that the direction had gone off track.

**The two failure types converge with quantitative patterns as well.** In scaffolding, P2's request/acceptance utterances jumped from 33.3% to 100.0%, converging around information requests (U-IR +75.0%p), which matches the reported experience of _early convergence_. P5's request/acceptance utterances also increased from 36.4% to 71.4% while generative utterances decreased from 45.5% to 14.3% (U-IR +33.8%p, U-ID −18.2%p), aligning with the report of _directional drift_.

Participant background also helps interpret this difference. P2 and P5, for whom scaffolding's side effects appeared most strongly, reported in the pre-survey that they "do not often" do ideation and do it "about twice a semester," respectively (Appendix B). Users with less planning or ideation experience may be more vulnerable to evaluating or interrupting the AI's question flow. However, because P1, who had experience, also reported early convergence, lack of experience alone cannot explain the two failure types.

The post-survey showed signals in the same direction even in the average across six participants. The system condition was higher than the baseline for "It was difficult to get away from a specific idea or direction in the middle" (3.33 vs. 2.33), which aligns with _early convergence_. In addition, "I had difficulty leading the conversation in the direction I wanted" (3.33 vs. 2.00) and the decrease in "I felt that I was deciding which direction to explore" (3.17 vs. 3.83) indicate weakened perceived control in the system condition, which connects to _directional drift_. However, averages easily mask individual differences. Cases such as P2 and P5, where request/acceptance utterances increased sharply, become much clearer when participant-level interviews and utterance coding are read together.

### 5.4 Agency as a Temporally Structured Experience

When asked whether the output of the scaffolding session felt like something they created or something the AI created, no participant gave a stable and simple answer. Participants consistently distinguished *phases* within a session that had different agency profiles. P5's description was the most explicit:

> "In the first half, I followed what the AI suggested, and in the second half, I felt like I conceptualized the service based on that brainstorming."  
> — P5 (Group B)

This temporal structure also connects to utterance coding. P5's sharp increase in request/acceptance and decrease in generative utterances (Section 5.3) suggests that the first half, in which the user "followed the AI," may have pulled the utterance composition of the whole session toward information requests. In this case, agency did not remain constant throughout the session but was formed through temporal alternation between AI-led and user-led phases.

Post-survey responses indirectly support this interpretation. "The AI led the ideation and I felt like I was following" was identical across the two conditions (2.50 vs. 2.50), while "The ideas felt like something I created" was slightly higher in the system condition (3.33 vs. 3.17). Thus, agency barely differed as a single average between conditions, consistent with this section's interpretation that agency is a phase-dependent experience that is hard to capture with a single post-session scale.

P6 also mentioned a similar temporal structure, but attributed the sense of agency to prior domain knowledge:

> "I had done a project related to this before, so I did try to lead it in that direction, but I am not sure what it would be like in other cases."  
> — P6 (Group B)

A particularly notable finding concerns the **session summary**. P5 pointed out that a structured summary can blur authorship: because the summary presents all results together without attribution, AI contributions and user contributions are not distinguished.

> "Because it is not clear which parts the AI did and which parts I did, it feels that way. It would be better if they were distinguished."  
> — P5 (Group B)

### 5.5 The Challenger: Limited Behavioral Data and Conceptual Acceptability

Although Challenger is one of the three components, it was not sufficiently verified in this user study. In the session logs, Challenger auto interventions were recorded once each in the scaffolding sessions of P3, P4, and P5. However, in the post-study interviews, P5 was the main participant who explicitly recognized it and described it as a concrete experience. The findings below are closer to an *acceptability interview* based on limited logs and concept explanation than to sufficient behavioral evidence of Challenger's *actual effect*. P5 responded positively to the Challenger that appeared near the end of the session:

> "If it had appeared earlier, it would have helped divergence, and it would have been good if it had appeared once more in the middle."  
> — P5 (Group B)

When the purpose of Challenger was explained, all participants responded positively to the concept. P3 clearly expressed an agency-preserving attitude:

> "If it challenges me, choosing what to use is up to the individual's ability, so I can pick and use it if needed."  
> — P3 (Group A)

The post-survey also reveals this gap between concept and experience. "I felt Challenger interventions disrupted the ideation flow" was low at 1.83 out of 5, indicating little experienced disruption, while "Functions such as SCAMPER and Challenger helped me think of new directions" was high at 4.00. At the same time, "The AI's intervention style was predictable to some extent" was only 2.83, suggesting that actual operational experience was not sufficiently visible compared with conceptual expectations for the feature.

### 5.6 Other Interaction and Usability Observations

Although these observations do not directly answer the three evaluation goals, they are necessary for redesign. The following items lead into the design recommendations in Section 6.5 (Table 5).

**Too many questions.** P4 reported cognitive burden because the AI often asked two or three questions in a single turn:

> "It was burdensome because two questions came out and they were long. It would be better if questions came one at a time, or ended briefly within one or two sentences."  
> — P4 (Group B)

**Lack of Korean interface consistency.** P3 explicitly pointed out that node type labels such as `Idea`, `Question`, `Assumption`, and `Constraint` were displayed in English even though the rest of the interface was in Korean.

**Mode-switching friction.** Across the two groups, four participants reported confusion about when to switch between Diverge and Converge modes. This was not simply a usability issue, but a question of how the scaffolding structure aligns with the user's exploration rhythm. P1 felt that having to consciously think in separate Diverge/Converge modes differed from their usual way of using AI. P3 continued using Diverge mode when they should have moved to convergence and experienced the AI intervention as disruptive. P4 explained that as the conversation continued, it became difficult to remember mode switching and suggested that the AI should proactively suggest switching modes:

> "Because I kept chatting like endlessly scrolling through shorts, I did not naturally think of moving on. It would be better if the AI suggested or handled the switch on its own."  
> — P4 (Group B)

Conversely, P6 actually recognized the difference between divergent and convergent questions and reported receiving help from convergent questions. The issue was less the distinction between modes itself and more the lack of signals and prompts that help users know when to switch. In the post-survey, "The transition from divergence to convergence felt natural" was only 3.67 out of 5 in the system condition, and the evaluation of "The timing of AI interventions was appropriate" was lower than the baseline (3.33 vs. 3.83). This shows that timing and guidance of transitions mattered more than the mere existence of a transition feature.

**Canvas UX and structural memory.** The canvas was evaluated more meaningfully from the perspective of whether users could review and re-engage with the ideation flow in a way different from linear chat, rather than in terms of the number of output nodes or node-type diversity. Group B participants, who experienced the GPT-style baseline first, mentioned as a strength that the canvas left the dialogue flow visible at a glance:

> "GPT is only in paragraphs, and if I want to look back at what was said before, I have to scroll up, which is inconvenient. But here I can see the flow."  
> — P5 (Group B)

> "When I used other AI, it was inconvenient because I had to record myself what ideas came out in what flow. It was good that this process was omitted and could happen automatically."  
> — P6 (Group B)

At the same time, the canvas was evaluated as practically unfinished. Concrete issues mentioned by three or more participants included node spacing and alignment, lack of autosave, lack of a function to disconnect linked nodes, shrinking text size as nodes increased, and the chat panel being too narrow compared with the canvas.

---

## 6. Discussion

### 6.1 The Dual Pathology of Scaffolded Ideation

The central observation of this user study is that structured AI guidance can fail in two different ways: early convergence and directional drift. Early convergence occurs when scaffolding ties the user to a particular direction, while directional drift occurs when the user follows the AI's question flow without sufficiently checking it and loses direction. Although the study sample is small, the two patterns are important because they require different design prescriptions.

Directional drift is not caused by AI being too restrictive. Rather, it can occur when AI continuously provides coherent next questions. Users can naturally follow those questions without stepping back to evaluate whether the current direction is appropriate.

The compressed evaluation condition of this user study also affected the two failure patterns. IdeaFlow was originally designed for longer ideation processes, but in the user study, auto-intervention conditions and cooldowns were set tightly so that participants could experience key features within 10–20 minutes. This setting helped increase feature exposure, but some interventions may have appeared before sufficient problem understanding or canvas accumulation, reinforcing early convergence. Future design should address not only the types of interventions but also intervention density and timing according to session phase.

One design direction is to make the AI's *exploration-state tracking* visible and readable to the user. If users can see where they are in the conceptual space—what directions have been explored, how much time they have spent there, and what alternatives remain—they can exercise metacognitive judgment without the AI making that decision for them.

### 6.2 Reconceptualizing Agency in AI-Assisted Ideation

The user study results suggest that asking about "sense of agency" only as a single post-session judgment may be insufficient. Participants described a distinction between the first half of exploration led by AI and the second half of concept-building led by the user.

If the session summary presents all results without attribution, users may have difficulty distinguishing directions proposed by AI from directions they developed themselves. Therefore, visually distinguishing AI contributions from user contributions in the session summary can be more than a record-keeping function; it can be a design element that supports users' judgment of agency.

### 6.3 Canvas as Structural Memory, Not a Drawing Tool

The value of the canvas can be summarized by three functions that are difficult in linear chat: (1) _trajectory visibility_, seeing the flow of conversation at a glance; (2) _nonlinear re-engagement_, returning to an earlier node and branching from it; and (3) _automatic externalization_, where the system handles the work of recording ideas.

These three functions suggest that the canvas is most valuable not as a visual representation tool but as a *structural memory layer* that reduces the cognitive burden of tracking ideation history. Priority should be placed on making canvas content _accessible and navigable_ rather than on visual expressiveness.

### 6.4 Design Considerations from a Human–AI Interaction Perspective

IdeaFlow was designed from the beginning with several principles of human–AI interaction in mind. First is **mixed initiative**. By limiting all interventions to questions, options, and reframings rather than direct solution proposals, the system leaves final judgment and evaluation authority to the user. The utterance coding result that the scaffolding condition reduced AI solution proposals (AI-SOL 57.7% → 12.7%) and shifted toward exploration prompts and assumption challenges is an intended result of this principle. Second is **overreliance mitigation**. Rather than only responding to user requests, the system makes Challenger a first-class auto-triggered feature so that the system can challenge assumptions when users settle into one direction, responding to the risk of generative-AI overreliance [14]. Third is **process externalization and support for re-engagement**. The canvas and session summary were designed as devices that structure and preserve the ideation process so users can revisit or continue earlier flows.

However, the user study showed that these principles are double-edged. The same auto intervention broke fixation for some users but caused directional drift for others (Section 6.1), and unattributed summaries blurred authorship perception (Section 6.2). Thus, the key to human–AI interaction design is not simply whether interventions exist, but the *visibility of control* that lets users read their exploration state and selectively take up interventions.

### 6.5 Design Recommendations

Based on the discussion above, Table 5 summarizes the core design recommendations. The table includes only items directly connected to system direction, while implementation-level improvements are grouped below the table.

**Table 5. Core design recommendations.**

| Category | Design recommendation | Main evidence |
| ----------- | ---------------------------------------------------- | ------------------------------------- |
| Intervention timing | Adjust auto-intervention density and cooldowns by session phase | Early SCAMPER, early convergence |
| Exploration control | Visualize direction state and unexplored spaces | Directional drift, lower sense of control |
| Mode switching | Suggest Diverge–Converge transitions contextually | Mode-switching confusion, intervention timing ratings |
| Canvas | Improve canvas UX around reviewing flows and re-engagement | Positive canvas evaluations from P5/P6, usability issues |
| Authorship | Distinguish AI/user contributions in session summaries | P5 interview, agency issues |
| Challenger | Make it visible in the middle of sessions as well | Limited experience, conceptual acceptability |

**Direction-state visualization** responds most directly to the finding of the two failure types. Visual indicators such as "You have spent X turns in this cluster and Y areas remain unexplored" would provide raw material for users to make metacognitive judgments without the AI judging on their behalf.

**Contextual mode-switch guidance** directly responds to the mode-switching friction in Section 5.6. When modes remain only as settings directly manipulated by users, they are easily forgotten or misused. When the system detects that the user has explored the same direction for some time or that the canvas has accumulated sufficiently, it can present transition options grounded in the current exploration state, such as "Should we broaden further now, or group and organize?" Such transitions should be provided as short signals that users can judge, rather than being forced automatically, to better preserve agency.

**AI/user attribution in summaries** follows directly from the agency finding in Section 5.4. Summaries need to visually distinguish three contribution types: ideas proposed by the user, directions introduced by AI, and ideas that emerged jointly through AI reframing of user input.

Other implementation-level improvements include Korean localization of UI labels, presenting questions one at a time and more briefly, improving node alignment and spacing, adding autosave, allowing users to disconnect nodes, and adjusting the chat panel width.

---

## 7. Limitations and Future Improvements

The most important limitation is the small sample size (N = 6), which limits statistical inference. Group-level findings about perceived diversity are suggestive rather than conclusive, and additional user studies with more participants are needed. In addition, because both ideation topics were open-ended design problems, different patterns may appear with more technically constrained topics or topics less familiar to participants.

The single-session design makes it difficult to examine learning effects. A longitudinal study over several weeks would be needed to know whether users become more effective with the scaffolding system and whether the failure types decrease through practice. IdeaFlow also originally included multiple auto-intervention functions for longer ideation processes, but this user study compressed them into short sessions of roughly 10–20 minutes. The tight intervention conditions and cooldowns set so that participants could experience the functions may have caused some interventions to appear too early, while other functions such as Challenger were still not experienced sufficiently.

Challenger auto interventions were recorded once each in the scaffolding sessions of P3, P4, and P5, but cases in which participants explicitly recognized and evaluated them in detail were limited. Future improvements should ensure that Challenger fires reliably in every session and that users can clearly recognize it, followed by additional user studies varying its timing and intensity.

The auto-intervention log analysis also has limitations. The supplementary observations in Section 5.3 are based on a post hoc analysis of the same six session logs used in the user study, not on an independent pre-evaluation with a separate dataset before deployment, and therefore share the same sample limitations. During development, only informal iterative testing was conducted; no systematic pre-check was performed. In addition, the labeling of trigger appropriateness and response-context appropriateness for auto interventions was a small-sample post hoc judgment by the authors and has not yet reached independent agreement between multiple coders. Future work should use independent input sets for pre-checking and agreement-based labeling across multiple evaluators.

The cognitive mechanisms of the two failure types are also not yet sufficiently characterized. Eye tracking and more precise interaction-log analysis could provide stronger evidence. A redesigned system including direction-state visualization and contribution attribution in session summaries should be evaluated in a follow-up user study.

---

## 8. Conclusion

This report presented the development process and within-subject counterbalanced user study (N = 6) of IdeaFlow, an AI-scaffolded ideation system with Diverge–Converge modes and a Challenger intervention layer. Utterance coding showed that the scaffolding condition restructured the conversation around assumption statements and exploratory questions rather than increasing direct idea proposals. The key observation is that such structured AI guidance can fail in two different ways: _early convergence_, where scaffolding traps users in a premature direction, and _directional drift_, where the system's consistent participation leads users to follow the AI's questions.

We also showed that agency in AI-assisted ideation appeared as a temporally changing experience, and that session summaries can blur authorship perception when they do not distinguish AI and user contributions. These results suggest that scaffolded AI ideation tools should not simply provide more interventions, but should jointly design intervention timing, direction-state visualization, structural memory, and contribution attribution so that users can read their own exploration state and selectively take up interventions.

---

## Acknowledgements

LLMs were used as supporting tools in the preparation of this report. Specifically, Claude (Anthropic) was used to organize system concepts and draft and revise the report. All content was reviewed and revised by the authors, who take final responsibility for the report. The runtime LLM used by IdeaFlow is OpenAI GPT (`gpt-4.2`), which is separate from the writing-assistance use described above.

---

## References

[1] Amabile, T.M. (1983). _The Social Psychology of Creativity._ Springer-Verlag.

[2] Heyman, J.L., Rick, S.R., Giacomelli, G., Wen, H., Laubacher, R.J., Taubenslag, N., Knicker, M.S., Jeddi, Y., Ragupathy, P., Curhan, J., & Malone, T.W. (2024). Supermind Ideator: How scaffolding human-AI collaboration can increase creativity. _Collective Intelligence,_ 3(4). https://doi.org/10.1177/26339137241305117

[3] Wang, W.-F., Lu, C.-T., Ponsa i Campanyà, N., Chen, B.-Y., & Chen, M.Y. (2025). AIdeation: Designing a human-AI collaborative ideation system for concept designers. In _Proceedings of the 2025 CHI Conference on Human Factors in Computing Systems._ ACM. https://doi.org/10.1145/3706598.3714148

[4] Jansson, D.G., & Smith, S.M. (1991). Design fixation. _Design Studies,_ 12(1), 3–11.

[5] Shneiderman, B. (2007). Creativity support tools: Accelerating discovery and innovation. _Communications of the ACM,_ 50(12), 20–32.

[6] Wallas, G. (1926). _The Art of Thought._ Harcourt Brace.

[7] Guilford, J.P. (1967). _The Nature of Human Intelligence._ McGraw-Hill.

[8] Brown, T. (2008). Design thinking. _Harvard Business Review,_ 86(6), 84–92.

[9] Cross, N. (2011). _Design Thinking: Understanding How Designers Think and Work._ Berg Publishers.

[10] Zhu, Q., & Bhavnani, S.K. (2011). Balancing the tensions between consolidation and flexibility in collaborative information seeking. In _Proceedings of CSCW 2011._ ACM.

[11] Ward, T.B. (1994). Structured imagination: The role of category structure in exemplar generation. _Cognitive Psychology,_ 27(1), 1–40.

[12] Eberle, R.F. (1971). _SCAMPER: Games for Imagination Development._ DOK Publishers.

[13] Tankelevitch, L., Glassman, E.L., He, J., Kittur, A., Subramonyam, H., & CHI 2025 Tools for Thought Workshop Organizers. (2025). Understanding, protecting and augmenting human cognition with generative AI: A synthesis of the CHI 2025 Tools for Thought Workshop. arXiv:2508.21036.

[14] Buçinca, Z., Malaya, M.B., & Gajos, K.Z. (2021). To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. _Proceedings of the ACM on Human-Computer Interaction,_ 5(CSCW1), Article 188.

[15] Kantosalo, A., & Riihiaho, S. (2019). Experience evaluations for human-computer co-creative processes: Planning and conducting an evaluation in practice. _Connection Science,_ 31(1), 60–81.

[16] Vygotsky, L.S. (1978). _Mind in Society: The Development of Higher Psychological Processes._ Harvard University Press.

[17] Ericsson, K.A., & Simon, H.A. (1993). _Protocol Analysis: Verbal Reports as Data_ (rev. ed.). MIT Press.

---

## Appendix A. Participant-Level Utterance Coding Details

Table A1 summarizes changes in each participant's detailed user-utterance code proportions (scaffolding − baseline, %p). Blank cells indicate no change or that the code did not appear. This table decomposes the category table in Section 5.1 (Table 4) to the detailed-code level and shows that even within the same category, participants shifted toward different detailed actions. For example, P3 and P4 moved toward assumption statements and exploratory questions, while P2 and P5 converged around information requests.

**Table A1. Participant-level detailed user-utterance code changes (scaffolding − baseline, %p).**

| Participant | U-SR | U-IR | U-AC | U-PD | U-AS | U-ID | U-CT | U-PV | U-EQ | U-MP |
| ------ | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| P1 | −8.3 | | | | +1.4 | +12.5 | +15.3 | +12.5 | | −33.3 |
| P2 | −8.3 | +75.0 | | | | −33.3 | | −33.3 | | |
| P3 | −2.5 | −37.5 | −12.5 | +17.5 | +20.0 | | −2.5 | −12.5 | +30.0 | |
| P4 | +7.9 | −12.5 | +6.7 | −11.7 | +26.7 | −25.0 | +0.5 | −12.5 | +20.0 | |
| P5 | +1.3 | +33.8 | | −13.0 | | −18.2 | −3.9 | | | |
| P6 | +35.0 | −60.0 | | +12.5 | | | | +12.5 | | |

_Codes: U-SR solution request; U-IR information request; U-AC acceptance/agreement; U-PD problem definition/scoping; U-AS assumption statement; U-ID idea proposal; U-CT counterargument/objection; U-PV direction pivot; U-EQ exploratory question; U-MP meta/process instruction._

---

## Appendix B. Participant Background Information

Table B1 summarizes anonymized participant background information collected in the pre-survey. Majors were compressed only to the level needed for analysis, and potentially identifying information such as job or status was excluded.

**Table B1. Participant background information.**

| Participant | Major | Ideation/planning experience | Main ideation method | AI tool use experience | Expected AI helpfulness |
| ------ | ---------- | ------------------------------ | ---------------------------------------- | ----------------- | -----------: |
| P1 | Integrated Design | Internal project planning experience | Team brainstorming, digital tools | Frequent use | 5 |
| P2 | Mathematics | Not frequent | Thinking alone | Occasional use | 5 |
| P3 | Economics | Frequent in clubs and coursework | Thinking alone, team brainstorming | Frequent use | 5 |
| P4 | Business | Whenever an idea comes up | Thinking alone, mind maps, Post-its, digital tools | Frequent use | 4 |
| P5 | Undeclared/Open major | About twice per semester | Mind maps, digital tools | Frequent use | 5 |
| P6 | Psychology | Several project-planner experiences | Team brainstorming | Occasional use | 2 |

_Expected AI helpfulness is the response on a five-point scale to "Do you think AI will be helpful for ideation?"_

---

## Appendix C. Utterance Coding Scheme

Utterance coding was conducted by dividing each dialogue log turn into user utterances and AI utterances. The basic analysis unit was a single `primary_code`; multilabel coding in `codes_all` was allowed only when two or more distinguishable actions appeared equally within one turn.

**Table C1. User utterance codes.**

| Top-level category | Code | Name | Definition |
| ----------- | ---- | ---------------- | ----------------------------------------------------------- |
| Request/acceptance | U-SR | Solution request | Requests AI to produce a solution, idea, function, or output |
| Request/acceptance | U-IR | Information request | Requests facts, explanations, comparisons, existing cases, etc. |
| Request/acceptance | U-AC | Acceptance/agreement | Simply accepts or agrees with an AI response |
| Generative | U-PD | Problem definition/scoping | Defines what the problem is or sets its scope/focus |
| Generative | U-AS | Assumption statement | Explicitly states a cause, premise, or hypothesis |
| Generative | U-ID | Idea proposal | The user independently generates a concrete solution or direction |
| Critical/reflective | U-CT | Counterargument/objection | Raises disagreement or dissatisfaction with the AI frame, previous flow, or the user's own idea |
| Critical/reflective | U-PV | Direction pivot | The user independently shifts the exploration direction or frame |
| Critical/reflective | U-EQ | Exploratory question | Asks an open question that opens further inquiry rather than requesting a correct answer |
| Critical/reflective | U-MP | Meta/process instruction | Evaluates or directs the ideation method, quality, or direction rather than content |

**Table C2. AI utterance codes.**

| Top-level category | Code | Name | Definition |
| ----------- | ------ | ------------------ | ------------------------------------------------- |
| Directive/answer | AI-SOL | Solution proposal | Directly proposes a solution, feature, or design plan |
| Directive/answer | AI-ANS | Answer/explanation | Explains facts, principles, comparisons, etc. in response to a user question |
| Divergent/challenging | AI-PRB | Exploration prompt | Guides the user's thinking or exploration through questions or options |
| Divergent/challenging | AI-CHG | Assumption challenge/reframing | Questions user assumptions or reframes the problem |
| Organizing/convergent | AI-NAR | Organization/summary/convergence | Organizes, structures, clusters, or summarizes the discussion |

**Coding auxiliary attributes.** `final_move_code` records the final move that ends an AI turn and was used for sequential analysis with the next user response. `is_option_answer` was marked true only when the previous AI explicitly presented options and the user responded by taking up one or more of them. Auto-intervention techniques such as SCAMPER, Blind Spot Check, Challenger, and Clustering were not coded directly as utterance codes but analyzed separately through the event log in `auto_actions.csv`.

---

## Appendix D. Auto-Intervention and Log Analysis Criteria

The auto-intervention analysis was conducted using `auto_actions.csv` extracted from the scaffolding-condition session logs. This file records only the moments when auto interventions were actually displayed, and how users interpreted those interventions was judged by reading utterance coding results together with post-study interviews. Therefore, the criteria in Appendix D are not an evaluation framework for independently validating auto-intervention performance; rather, they specify the units and rules used in the log-based supplementary analysis in Section 5.3.

**Table D1. Auto-intervention event-log fields.**

| Field | Meaning | Use in analysis |
| ---- | ---- | --------- |
| `participant` | Participant identifier | Compare intervention experience by participant |
| `condition` | Experimental condition | Use only scaffolding-condition logs for analysis |
| `turn_index` | Dialogue-turn position where the intervention was recorded | Link to the immediately following user utterance |
| `auto_function` | Auto-intervention type | Distinguish SCAMPER, Blind Spot Check, Challenger, and Clustering |
| `elapsed_seconds` | Time elapsed since session start | Check whether the intervention occurred in the early, middle, or late session |

**Table D2. Auto-intervention types and interpretation criteria.**

| `auto_function` | Display name | Operational meaning | Use in main analysis |
| --------------- | ------ | --------- | -------------------- |
| `scamper` | SCAMPER | Presents a question or reframing that transforms a recent idea or assumption through a SCAMPER lens | Interpreting divergence support and possible early convergence |
| `blind_spot_check` | Blind Spot Check | Asks about missing perspectives such as stakeholders, constraints, or failure scenarios | Interpreted as an intervention that opens unexplored space |
| `challenger` | Challenger | Presents an objection or alternative frame against the user's dominant assumption or direction | Interpreting acceptability and underexposure of challenging scaffolding |
| `clustering` | Clustering | Groups canvas nodes and proposes higher-level topics or structure | Interpreted as a convergence/organization intervention |

Post-intervention response was defined as the first user utterance after each auto intervention. We connected that utterance's `primary_code` and top-level category to determine whether the user moved toward problem definition, assumption statement, exploratory question, or instead remained in information request or simple acceptance. Cases that occurred immediately before the end of the session and had no subsequent user utterance or no analyzable response were excluded from post-intervention response counts.

Auto-intervention appropriateness was reviewed with two auxiliary criteria. `Trigger appropriateness` examined whether the intervention occurred at a moment where it was needed given the preceding dialogue and canvas state. `Response-context appropriateness` examined whether the actual output reflected the immediately preceding user utterance and canvas context. This judgment is post hoc labeling used to support the interpretation in Section 5.3. Because the sample is small, the labels were used less for the ratios themselves and more to understand which interventions appeared too early or too rarely.
