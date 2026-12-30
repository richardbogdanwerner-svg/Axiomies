# AXIOMIES — Student Validation Plan

**Status:** Phase 0 plan for owner review — **not started; no interviews or validation findings yet**  
**Date:** 2026-12-30  
**Related:** [MVP_SCOPE.md](MVP_SCOPE.md) (assumptions AS-01 to AS-06), [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md), [USER_WORKFLOWS.md](USER_WORKFLOWS.md), [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md)

## 1. Purpose and honesty rule

AXIOMIES rests on assumptions about Indonesian students: that they have text-based study materials, will bring those materials into a study tool, want a connected exam-preparation loop, and find AI explanations in Bahasa Indonesia good enough to use. None of these assumptions has been tested.

This plan defines practical steps to test them before we build too far or open a beta. It contains **plans, not results**. Do not write or say that students want this product, have a specific habit, or reported a specific frustration until an interview or test has actually run. Report what was observed, including negative and unclear results.

## 2. Questions to answer

| Question | Related assumption | Decision it informs |
| --- | --- | --- |
| What do students do today to prepare for an exam with their own materials? | AS-03, AS-04 | Whether the connected workflow solves a real problem or adds another tool. |
| What AI tools do they already use for study, how often, and why? | AS-04, AS-06 | How AXIOMIES must differ from generic chat; what value users would pay for. |
| Which document formats do they actually have on their devices? | AS-01, AS-02 | Whether PDF/TXT/Markdown support is enough or OCR must move earlier. |
| What frustrates them about current tools and study routines? | AS-03, AS-04 | Which steps of the workflow matter most. |
| Do they understand and want an integrated workflow from materials to brief, practice, plan, and progress? | AS-02, AS-03, AS-04 | Whether to build, narrow, or change the signature workflow. |
| Is AI output in Bahasa Indonesia clear and trustworthy enough for exam study? | AS-05 | Model choice, prompt design, and review gates before beta. |
| Would some students pay, and for what? | AS-06 | Subscription packaging after beta; not a beta purchase flow. |

## 3. Target student profiles

### 3.1 Proposed discovery sample

**Goal:** 10 completed semi-structured discovery interviews, run in two rounds of 5, plus a material-format probe. The sample size is fixed in advance. This is a practical sample for learning, not a statistically representative survey. Record the real sample; do not describe it as representative of all Indonesian students.

Proposed mix (fixed target, 10 participants):

| Segment | Proposed count | Why included |
| --- | --- | --- |
| High school students preparing for school exams or UTBK/SNBT | 4 | Large exam-preparation need; heavy use of PDFs, question banks, and notes. |
| University students preparing for midterm or final exams | 4 | Own lecture notes, slides, and textbooks; likely to combine several tools. |
| Vocational, certificate, or other exam takers (for example CPNS or language tests) | 2 | Tests whether the workflow fits exam preparation outside school and campus. |

If round 1 reveals a problem with a segment or question, round 2 may adjust recruitment within these three segments. The total target stays 10 completed interviews, and the thresholds do not change.

**Recruitment diversity monitoring (practical, not statistical):** Record de-identified counts for these dimensions in the recruitment log. This is descriptive monitoring, not a quota, and it does not make the sample representative.

| Dimension | Categories to record | Monitoring rule |
| --- | --- | --- |
| Location | Urban / non-urban | After round 1 and at close, report counts and gaps. If a category is missing or one category has 8 or more of the 10 participants, record the gap and adjust outreach for round 2 where possible. Do not change the sample size or thresholds. |
| Institution type | Public / private / other | Same monitoring rule. |
| Primary device | Low-end / mid-range / higher-end Android; phone-only / phone plus laptop | Same monitoring rule. Ask about the device used for study, not its price. |
| AI study use | Regular / occasional / none | Same monitoring rule. |
| Connectivity and data cost | Constrained / not constrained (self-described) | Same monitoring rule. Record the participant's own description only. |
| Study language | Mostly Bahasa Indonesia / mixed or mostly English | Same monitoring rule. |

Report the observed counts and any gaps in the validation note. State that the sample is purposive and not statistically representative. If a gap limits interpretation, record it as a limitation; do not recruit extra participants to fill a category unless the owner approves a new round under section 7.1.

**Age:** recruit adults aged 18+ first. Do not include minors until OPEN-04 (legal basis and parental consent) is approved. If under-18 students are later included, require guardian consent and a documented process approved by the owner.

**Screening questions (planned):**

1. Do you have a specific exam in the next 2 to 12 weeks?
2. Do you already have study materials for it on a phone or laptop?
3. Do you usually make your own study plan or decide what to study next?
4. Are you 18 or older?
5. What phone do you use, and do you usually study on the phone, a laptop, or both?

**Recruitment channels:** owner-approved student communities, campus contacts, or personal network. Paid ads are not planned for discovery. Any payment or incentive to participants is a cost and needs owner approval before use.

## 4. Method, consent, and data handling

- **Format:** 30 to 40 minutes per interview, in Bahasa Indonesia or English according to the participant's preference. Remote or in person. One interviewer, one note-taker where possible.
- **Consent:** read a short consent script before any questions. Explain purpose, voluntary participation, right to skip questions or stop, and how notes will be used. Ask separately for permission to record audio. No recording without consent.
- **Anonymity:** label participants P01, P02, and so on. Do not store names, email addresses, phone numbers, campus names, or other identifiers in the repo. Raw notes and recordings stay in a private owner-approved location, not in the public GitHub repository. Delete raw recordings after the agreed synthesis date. A later findings summary contains only aggregate results and de-identified observations.
- **Materials:** ask participants to describe their materials and, with permission, show the file list or format. Do not ask them to send us copyrighted books or private files. Do not upload real student files to any AI provider during discovery.
- **Interviewing style:** ask about the last real exam they prepared for, not abstract opinions. Ask "show me what you did", not "would you use this?". Do not pitch the product before learning about current behavior. Do not read options aloud when the question is open-ended.
- **Owner inputs needed before V0 starts:** recruitment channel, incentive budget (if any), private location for raw notes, and permission to contact participants. Legal check under OPEN-04 applies before any external beta user.

## 5. Interview guide

Ask the core questions in Bahasa Indonesia unless the participant prefers English. These questions are a guide, not a rigid script; follow up with "why", "show me", and "what happened last time?".

### 5.1 Opening and warm-up

1. "Ceritakan sedikit tentang ujian terakhir yang sedang atau baru saja kamu persiapkan." *(Tell me about the last exam you prepared for.)*
2. "Kapan ujiannya, dan mata pelajaran atau materi apa saja yang harus kamu pelajari?" *(When is it, and what subjects or materials must you study?)*

### 5.2 Current study habits

3. "Sejak kapan kamu mulai belajar untuk ujian itu, dan bagaimana kamu membagi waktunya?" *(When did you start, and how did you divide your time?)*
4. "Bagaimana kamu memutuskan apa yang harus dipelajari lebih dulu?" *(How did you decide what to study first?)*
5. "Bagaimana kamu mencatat atau melacak apa yang sudah selesai dan belum?" *(How did you track what was done and what was left?)*
6. "Alat atau aplikasi apa saja yang kamu pakai untuk belajar? Boleh tunjukkan contohnya." *(What tools or apps do you use? Can you show an example?)*
7. "Bagian mana dari cara belajar itu yang paling membantu, dan bagian mana yang paling mengganggu?" *(Which part helps most, and which part is most frustrating?)*

### 5.3 Existing AI tool usage

8. "Apakah kamu pernah memakai AI untuk belajar? Aplikasi apa, dan seberapa sering?" *(Have you used AI for study? Which app, and how often?)*
9. "Biasanya kamu bertanya apa ke AI? Beri contoh pertanyaan terakhir." *(What do you usually ask AI? Give the last example.)*
10. "Apakah kamu memakai versi gratis atau berbayar? Kalau berbayar, untuk apa kamu membayar?" *(Do you use a free or paid version? If paid, what do you pay for?)*
11. "Bagaimana kamu memeriksa apakah jawaban AI benar atau salah?" *(How do you check whether an AI answer is right or wrong?)*
12. "Apa yang membuat kamu tidak nyaman memakai AI untuk materi pelajaranmu?" *(What makes you uncomfortable using AI with your study materials?)*
13. "Apakah AI biasanya menjelaskan dengan bahasa dan cara yang cocok untukmu? Beri contoh yang bagus dan yang buruk." *(Does AI explain in language and style that fits you? Give a good and a bad example.)*

### 5.4 Document formats students actually have

14. "Materi belajarmu biasanya didapat dari mana dan dalam bentuk apa? Misalnya PDF dari guru, foto papan tulis, slide, buku, atau catatan tulisan tangan." *(Where do your materials come from and in what form? For example teacher PDFs, board photos, slides, books, or handwritten notes.)*
15. "Boleh kamu buka file materinya di HP atau laptop dan tunjukkan jenis file yang ada? Kamu tidak perlu mengirimkan filenya." *(Can you open your materials on the phone or laptop and show the file types? You do not need to send the files.)*
16. "Kalau ada PDF, apakah teksnya bisa dipilih atau disalin, atau hanya gambar hasil scan/foto?" *(If there is a PDF, can the text be selected or copied, or is it only a scan/photo image?)*
17. "Apakah materi itu lebih sering kamu baca di HP atau laptop? Apa kendalanya?" *(Do you read materials more on the phone or laptop? What gets in the way?)*

### 5.5 Frustrations with existing solutions

18. "Ceritakan kejadian terakhir ketika kamu kesulitan belajar atau kehilangan waktu karena pindah-pindah aplikasi." *(Tell me about the last time you struggled or wasted time switching between apps.)*
19. "Apa yang paling membuat kamu kesal ketika mencari penjelasan, membuat latihan soal, atau menyusun jadwal belajar?" *(What frustrates you most when finding explanations, making practice questions, or planning study time?)*
20. "Kalau AI memberi jawaban yang salah atau terlalu panjang, apa yang biasa kamu lakukan?" *(If AI gives a wrong or too-long answer, what do you usually do?)*

### 5.6 Willingness to use an integrated study workflow

Show or describe a short, plain-language concept of the workflow: bring own materials, get a study brief, practice with self-check, make a plan before the exam, mark progress, and ask follow-up questions with the same materials. Do not claim it exists today.

21. "Dengan gambaran tadi, bagian mana yang paling kamu mengerti dan paling berguna untuk ujianmu? Kenapa?" *(With that description, which part is clearest and most useful for your exam? Why?)*
22. "Bagian mana yang terasa tidak perlu, membingungkan, atau tidak cocok dengan cara belajarmu?" *(Which part feels unnecessary, confusing, or wrong for how you study?)*
23. "Kalau alat ini tersedia sebelum ujianmu, apakah kamu akan memakainya? Apa yang membuatmu ragu?" *(If this tool were available before your exam, would you use it? What would make you hesitate?)*
24. "Alat atau langkah mana yang akan kamu gantikan dengan alur ini?" *(Which tool or step would you replace with this workflow?)*
25. "Apa yang harus benar-benar berjalan baik agar kamu mau memakainya beberapa kali dalam seminggu?" *(What must work well for you to use it several times a week?)*
26. "Apakah kamu akan mempertimbangkan membayar untuk alat seperti ini? Kalau ya, untuk fitur apa?" *(Would you consider paying for a tool like this? If yes, for which features?)*
27. "Ada hal lain tentang cara belajarmu yang belum saya tanyakan?" *(Is there anything else about how you study that I did not ask?)*

Optional follow-up: ask for permission to contact them again for a prototype test (V2). Do not collect extra personal data before a follow-up is planned.

## 6. Additional validation steps

### V1 — Material format probe (with the 10 discovery participants)

With consent, help each of the 10 completed V0 participants classify materials from their recent exam into:

- PDF with selectable/copyable text
- PDF that is a scan or photo only
- Photos of notes, board, or book pages
- Presentation slides
- Handwritten notes on paper or tablet
- Plain text or Markdown notes

Record only anonymized counts and notes for all 10 participants. Do not collect the files themselves. V1 supplies the data for the Document feasibility criterion in section 7. A participant without usable V1 probe data is handled under section 7.1. This tests AS-01 and measures the scan-only rate that OCR would need to solve.

### V2 — Concept and usability test (after Phase 2 mock screens exist)

Use a fixed sample of **5 completed participants**, including at least 2 who did not take part in V0. Do not count a session as complete unless the core tasks were attempted and the notes are usable. Replace withdrawals or incomplete sessions as described in section 7.1. Use static or clickable mock screens; do not imply the AI is live or that data is stored. Give realistic tasks:

- Create a study set and add a sample material.
- Find where to generate a study brief and explain what will be sent to AI.
- Select or remove a document as context.
- Mark a practice answer "got it" or "review".
- Find progress on a study plan.

**Task-level pass/fail (fixed before testing).** A task passes only when the participant completes it without help. Help means any facilitator instruction about the next step after the task starts; a neutral repeat of the task text is allowed. A completed session means the participant attempted all five tasks and the notes are usable. A passed session means all five tasks pass and the participant correctly explains that selected materials are sent to AI only when they choose them.

| Task | Pass condition |
| --- | --- |
| 1. Create a study set and add sample material | Creates a study set, adds the sample material, and saves it without help. |
| 2. Find study-brief generation | Finds where to generate the study brief without help. |
| 3. Select or remove a document as context | Adds a document as context and removes it, with the selected context visible, without help. |
| 4. Mark a practice answer | Reveals an answer and marks it "got it" or "review" without help. |
| 5. Find plan progress | Finds progress on the study plan and reads it correctly without help. |

The V2 criterion in section 7 passes when at least 4 of the 5 completed sessions are passed sessions. A session that completes the tasks with help, or fails the context explanation, is a completed session but not a passed session.

Measure task completion without help, points of confusion, whether participants understand user-controlled context, and whether the connected loop feels useful. This tests AS-02, AS-03, and AS-04 before build and beta.

### V3 — Closed beta (Phase 8)

Recruit 20 to 50 students aged 18+ through Google Play closed testing after all beta gates pass. Instrument, with consent and privacy review:

- Upload success and scan-only rejection rate.
- Study set creation, brief generation, practice completion, plan completion, and return use before exam date.
- In-app helpfulness feedback on AI outputs.
- AI cost per active user against the cap from OPEN-03/OPEN-06.
- Failure states and support contacts.

Invite 5 beta users to a follow-up interview after two weeks. Final beta success targets are set with the owner before Phase 8, using the discovery findings; they are not fixed commitments in Phase 0.

## 7. Success criteria for the signature experience

These are **proposed provisional thresholds** for judging discovery and prototype results. They are not findings and not yet approved beta commitments. Discovery criteria use the fixed V0 sample of 10 completed interviews. V2 criteria use the fixed sample of 5 completed participants. Review thresholds with the owner before testing; record any change.

| Area | Proposed criterion (fixed sample) | If it fails |
| --- | --- | --- |
| Real exam job | At least 6 of 10 completed V0 participants describe a current study problem that the workflow addresses and name a concrete step they would use for their next exam. | Revisit target segment or workflow before building further. |
| Advantage over current tools | At least 5 of 10 completed V0 participants say the integrated workflow would replace at least one tool or workaround they use now. | Narrow the promise or question whether the product has a reason to exist (AS-04). |
| Document feasibility (V1 probe) | All 10 completed V0 participants must complete the V1 material-format probe with usable data; if fewer than 10 have usable data, section 7.1 applies and the criterion is inconclusive. At least 7 of 10 completed V0 participants with usable V1 probe data report at least one text-based PDF, TXT, or Markdown file among their recent materials. If 4 or more of 10 participants have only scan/photo materials (more than 30%), review OCR priority. | Reconsider PD-06 or target a segment with text-based materials. |
| Understanding and control (V2) | At least 4 of 5 completed V2 participants are passed sessions under the task-level rules in section 6: all five mock tasks completed without help and correct explanation that selected materials are sent to AI only when they choose them. | Simplify the workflow and context controls before beta. |
| AI output quality | Before beta, a reviewed sample of study briefs, questions, and plans in Bahasa Indonesia and English meets the review checklist: accurate, clear, natural language, and faithful to the source material. No critical factual error passes unreviewed. | Fix prompts, model choice, or source handling; do not ship a known-bad output. |
| Return use in beta | A meaningful share of beta users return to a study set before their exam date, and complete at least one practice session and one plan task. Final numeric targets are set with the owner before Phase 8. | Investigate whether the workflow is useful once or only a demo. |
| Willingness to pay | At least 3 of 10 completed V0 participants say they would consider paying for a clearly useful part of the workflow, and they name what they would pay for. | Revisit plan packaging and value before Phase 6; do not add payments in beta. |

### 7.1 Incomplete or inconclusive samples

- **Replace incomplete sessions.** A withdrawal, no-show, unusable recording or notes, or incomplete interview does not count toward the fixed target. Replace it to reach 10 completed V0 interviews or 5 completed V2 sessions. Record every replacement and the reason in the validation note.
- **Missing answers.** If a participant skips a question needed for a criterion, exclude that participant from that criterion's denominator and report both the denominator and the count. This applies to V1 probe data in the same way: a V0 participant with no usable V1 answer is excluded from the Document feasibility criterion's denominator, and fewer than 10 makes that criterion inconclusive. If the denominator is below 10 for V0 or below 5 for V2, that criterion is inconclusive and cannot pass.
- **Too few completed sessions.** If fewer than 10 completed V0 interviews or fewer than 5 completed V2 sessions exist when a decision is needed, mark the affected criteria incomplete or inconclusive. Do not scale a partial result up to the fixed sample and do not treat it as a pass. Present the gap and ask the owner whether to recruit replacements before continuing.
- **Mixed or contradictory results.** Report all counts, negative cases, and missing data. A criterion that meets its threshold while another fails does not count as overall success; follow the decision rule below.
- **Extra rounds.** If the fixed sample gives an inconclusive result, do not simply add more participants until a threshold passes. Any additional sample must be agreed with the owner before more interviews are run, and its results are reported separately.
- **No threshold changes.** Thresholds in the table are fixed before data collection. Do not lower a threshold after seeing results. Any change requires owner approval before further data collection and must be recorded here.

Decision rule: review all results, including negative cases. If all criteria are met on the fixed samples, continue. If results are mixed, revise the workflow, copy, segment, or scope and test again with a new fixed sample agreed with the owner. If the core value criteria fail, or the sample is incomplete or inconclusive, pause and present the evidence to the owner before spending on later phases.

## 8. Reporting and schedule

| Step | When | Output |
| --- | --- | --- |
| V0 discovery interviews and V1 format probe | After owner approves this plan; can run during Phase 1 | Short validation note with sample description, aggregate findings, quotes only after consent and de-identification, and limitations. |
| V2 concept test | Phase 2, once mock screens exist | Usability findings and workflow changes. |
| V3 closed beta | Phase 8, after beta gates | Beta metrics and follow-up interview summary. |

Reports go to the owner first. Only aggregate, de-identified summaries belong in the public repository; raw notes and recordings stay private. Every report states the real sample size, any missing data or replacement, and what was not tested.

**Current state:** no interviews have been scheduled or conducted, no participants have been recruited, and no validation findings exist. The assumptions in [MVP_SCOPE.md](MVP_SCOPE.md) remain unproven.
