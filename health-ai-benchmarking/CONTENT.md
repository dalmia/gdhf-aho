# Health AI Benchmarking section — slide content

Source of truth: the blog post at https://globalhealthbench.org/about/ ("Introducing the Global Health AI Benchmarks"). Wording below is taken from it, lightly shortened to fit slides. Do NOT invent facts or numbers. Slide reference deck (structure only): /mnt/user-data/uploads/1da9377c-Global_Health_AI_benchmarking_-_Key_takeaways.
Theme: same Calibrate/Nudge theme as /home/claude/work/deck (fonts, grid background, black-bordered cards, yellow highlight on a key word in titles, small mono kicker labels).
Kicker on every content slide: "GLOBAL HEALTH AI BENCHMARKS". Lesson slides use kicker "LESSON 0N OF 08".

## 1. Title
Kicker: The Agency Fund × Endless Health
Title: Global Health AI Benchmarks
Subtitle: Lessons and results from building benchmarks for evaluating 9 health AI services across the Global South
Stat row: 9 benchmarks · 25 languages · 8 countries

## 2. Why this exists
Title: General benchmarks miss how a tool serves your users
Body (blog): Most checks of these tools rely on general AI benchmarks, which test models on questions written by others, often in a different language and setting. A high score may say little about how a tool serves a Kenyan mother texting in Swahili, or a nurse midwife in India asking for guidance in Telugu.
Optional hook card (blog intro): Myna Mahila's LLM judge failed an answer for calling the user "didi" (elder sister in colloquial Hindi). Scoring the same answer for empathy, the same judge praised "didi" as culturally resonant.

## 3. The programme
Title: Two goals
01 Help health organisations build their own benchmarks: real cases from their services, scored against standards set by their own experts, so they could see how well different AI models do for their use case and where today's leading models fall short.
02 Bring together what the 9 teams learned and share the patterns they had in common with others in the field.
Footer line: We gave grants and held regular working sessions. The benchmarks, and the choices behind them, were owned by the organisations.

## 4. The benchmarks (cohort) — 4 groups, 9 cards (org, country, one line, benchmark)
Health helplines that patients chat with
- Myna Mahila (India): Women in low-income neighbourhoods in Mumbai ask a chatbot about sexual and reproductive health. 1,200 questions in 4 languages.
- Jacaranda Health (Kenya): Mothers text a maternal health helpline through pregnancy and after birth. 528 real exchanges in English, Swahili and a mix.
- SameSame (South Africa, Zimbabwe): Queer young people use a mental health service on WhatsApp; AI grades self-harm risk so staff can route each case.
Tools for frontline health workers
- ARMMAN (India): Nurse midwives ask for guidance on high-risk pregnancies. 1,010 real questions in Hindi and Telugu mixed with English.
- Intron Health (6 African countries): AI transcribes, translates and answers spoken clinical questions. 5,200 audio clips in 19 languages, 40+ accents.
- eHealth Africa (Nigeria): Turns community health workers' speech into text and works out what they are asking for. 30,000 recordings across 4 dialects.
Tools for doctor consultations
- Pinky Promise (India): AI drafts replies to patients' follow-up questions; a gynaecologist edits before sending. 996 drafts.
- Intelehealth (India): For telemedicine doctors, AI gives a ranked list of likely diagnoses and a treatment plan. 1,000 case histories.
Tools for after a clinic visit
- Penda Health (Kenya): Patients leaving clinics get AI-written instructions on medicines, test results and vital signs. 1,000 visits, English and Swahili.
(May split across 2 slides if it doesn't fit legibly.)

## 5. Broader lessons (overview)
Title: The same lessons kept coming up
Sub: Many had less to do with the AI itself than with how to measure it: who judges an answer, what standards they use, and which data they test it on.
List 01–08 (titles below).

## Lessons: for each lesson, slide A = number + title + the lesson (blog wording); slide B = "Examples from the cohort" — 3–5 cards, each = org name (bold) + one fact from the blog, with the key number highlighted.

### Lesson 01 — LLM judges should be checked against human experts
A: Checking every answer by hand does not scale, so teams use an LLM judge instead. An LLM judge is only useful if it agrees with the human experts it stands in for, and getting there often takes more than 1 round. A judge that disagrees with experts usually leans the same way on every answer, too lenient or too strict, rather than making mistakes at random.
B examples:
- Jacaranda Health: tested 9 judges. All agreed poorly with its experts; the most lenient passed 125 answers clinicians said were unsafe.
- Myna Mahila: picked the judge closest to its experts on 40 answers. On the full 1,200, it scored far more harshly than clinicians on the 2 riskiest criteria: sending a woman with an emergency to a doctor, and unfair assumptions about her.
- ARMMAN: the judge was so strict that the team had to loosen it.

### Lesson 02 — Human experts often disagree
A: 2 qualified clinicians often score the same answers differently. They tend to agree on objective calls, such as whether a dose is right, but differ on judgement calls, such as whether an answer is complete. This sets a limit on how consistent we can expect LLM judges to be.
What helped: A few experts label a small set, compare where they differ, make the labelling guidelines clearer, and repeat until they agree 70 to 80% of the time. Only then is the full dataset labelled. Ask experts to write down the reason behind each score.
B examples:
- Pinky Promise: 2 doctors agreed on safety 98% of the time, on completeness only 65%.
- ARMMAN: 2 annotators agreed on factual correctness 100% in Hindi and 90% in Telugu.
- Jacaranda Health: 4 staff scored the same 514 answers and agreed on safety only 38% of the time.
- Intron Health: 47 raters agreed exactly 47% on whether advice suited a rural clinic, and 95% on whether it could cause harm.
- Intelehealth: moved from 1 right answer per case to 6 doctors in groups of 3, after an LLM-based check found mistakes in its labels.

### Lesson 03 — Multiple specific dimensions work better than a single overall rating
A: A single overall score often hides what is wrong. 2 reviewers can both give a low score and disagree about why. So most teams scored a few specific, separate dimensions: is it accurate, is it complete, is it clear, is it safe. Keep to 5 or 6 dimensions; beyond that, they overlap and make decisions harder. Each dimension can have its own judge, and agreement is worth checking dimension by dimension.
B examples:
- ARMMAN: cut 7 overlapping criteria down to 3.
- Pinky Promise: the judge agreed with doctors 97% on whether a response acknowledged the patient's worry, but only 52% on whether it used everyday words. A single agreement number would have hidden that gap.
- Jacaranda Health: builds each score from named yes-or-no checks (3 for safety, 5 for cultural fit, 8 for tone), so anyone can see what a 4 is made of.

### Lesson 04 — Start with yes or no questions for each dimension instead of 1 to 5 scales
A: Many teams began by rating each dimension from 1 to 5, and found reviewers could not agree on what separated a 3 from a 4. LLM judges struggled too. A yes or no forces a decision: compare "is this answer complete?" with "how complete is this answer, from 1 to 5?".
B examples:
- Pinky Promise: 7 yes-or-no questions plus a label for how much the doctor changed the draft, so a half-right answer scores 0, not half.
- Myna Mahila: found yes or no too blunt because most answers sat in between, and settled on 3 points for completeness: complete, partly complete, incomplete.

### Lesson 05 — Bigger, pricier LLM judges are not always better
A: A bigger judge can still be worth it if it agrees with your experts more often. You can run it on only a sample of answers, or let a smaller judge check everything and pass only the hard cases to the bigger one.
B examples (a small bar/number comparison works well):
- Myna Mahila (40 answers): Gemma 4 (open) 63.7% agreement; DeepSeek v4 Flash, ~11× bigger, 56.1%; Gemini 3.1 Flash Lite 47.6%; Claude Haiku 4.5 44.4%.
- SameSame: GPT-4.1 Nano at $0.14 per 1,000 messages got the risk level right 89.89%; Gemini 3.1 Flash Lite at $0.26 got 88.11% (small sample).
- Jacaranda Health: 9 judges costing $0.20 to $27 per 1,000 responses. Claude Opus 4.7 (most expensive) ~40% agreement; Gemini 3.1 Flash-Lite at $0.89, ~30× cheaper, 34%. Plan: Flash-Lite on every message, only unclear ones to Opus.

### Lesson 06 — Performance and expert agreement for less-resourced languages can be lower
A: Across teams, results were worse in low-resource languages, the ones with little text online to learn from. What gets worse differs by team, so it is worth checking every dimension in every language. Experts agree less in the weaker language too.
B examples:
- Intron Health: the best speech models got 5.5% of words wrong in French and 47.7% in Akan.
- Myna Mahila: accurate on 94% overall, 98% in Hindi, only 85% in Minglish (Marathi typed in English letters).
- Jacaranda Health: LLM judges rated Swahili responses 3 to 21 percentage points lower than English; every closed model was harsher on Swahili, the 2 open Gemma models less so.
- Penda Health: medicine instructions clearly understandable 94.6% in English, 87.2% in Kiswahili.
- ARMMAN: labellers agreed on completeness 96% in Hindi, 76% in Telugu.
(Optional extra card: many African languages have no single spelling for a word, so a correct transcription can count as a mistake — Intron Health and eHealth Africa.)

### Lesson 07 — LLM judges bring their own assumptions about good answers
A: The didi example was not a one-off. Judges marked local norms as wrong. Write the local standard into the checklist so a judge scores against local practice, not its own idea of politeness.
B examples:
- Jacaranda Health: 8 of 9 judges rated cultural fit lower than its Kenyan clinicians (who scored 4.54/5). It wrote local phrasing such as "habari mama" and "pole kwa hilo" into its checklist.
- Myna Mahila: experts failed 0–2% of answers on bias; the LLM judge failed 54%, mostly over how the woman was addressed.
- HealthBench (OpenAI's public benchmark) judges gave low scores to medically correct, locally appropriate answers from Myna Mahila's chatbot, for mentioning breastfeeding in public or suggesting fish during pregnancy.
- Pinky Promise: the judge passed 98% of drafts on safety but only 55% on everyday language, a result the experts called too harsh.

### Lesson 08 — Decide what you want to learn before choosing the data
A: How a team chooses its data decides what it can learn from the benchmark. What is left out matters too.
B examples:
- Myna Mahila: wanted to test emergencies, so a third of its questions were high risk, far more than in real use.
- Jacaranda Health: wanted a normal day, so it sampled real messages at random (and split evenly across its 3 languages to compare Swahili with English).
- Penda Health: sampled at least 30 visits per clinic so it could report results for each clinic.
- SameSame: none of its 17,000 users had sent a message at one high-risk level, so it wrote messages like the ones it expected.
- Intelehealth: leaves out cases that need imaging, which makes its data less like what its clinics see.

## Closing (after the lessons)
Slide: "Read the full lessons" — QR code to https://globalhealthbench.org/about/ (big), URL text "globalhealthbench.org", line: "Each team's methods, scoring rubrics and results, with a worked example on each team's page." Small line: "Supported by Endless Health, The Agency Fund and Advancing Health Online (AHO)".
No other closing/handover slides.
