#!/usr/bin/env python3
"""Build the "Global Health AI Benchmarks" section deck (GDHF 2026) as one self-contained bundled HTML file.

Theme, fonts and runtime come from the Nudge-talk bundle (same as the Calibrate deck in ../deck).
Content follows ../CONTENT.md (wording from https://globalhealthbench.org/about/).

    python3 -I /home/claude/work/bench/src/build.py
    python3 -I /home/claude/work/bench/src/shots.py /home/claude/work/bench/index.html /home/claude/work/bench/shots
"""
import base64, io, json, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
REPOS = '/home/claude/repos'
sys.path.insert(0, HERE)
from ui import *  # noqa  (bg, sec, hl, pill, esc, colours, fonts) copied from ../deck/src/ui.py
import ui as _ui
_ui.MONO = BRI  # no monospace text anywhere in this deck
MONO = BRI

GREY = "#8c8678"
MUTED = "#4a4740"
URL = "https://globalhealthbench.org/about/"
KICK = "Global Health AI Benchmarks"


def part(html, typ):
    return re.search(r'(<script type="__bundler/%s">)(.*?)(</script>)' % typ, html, re.S)


base = open(f'{REPOS}/Nudge-talk/index.html').read()
man = json.loads(part(base, 'manifest').group(2))
tN = json.loads(part(base, 'template').group(2))
head = tN[:tN.find('<section')]
tail = tN[tN.rfind('</section>') + len('</section>'):]


def asset(data, mime='image/png', key=None):
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'gdhf-bench-' + (key or base64.b64encode(data[:64]).decode())))
    man[u] = {'mime': mime, 'compressed': False, 'data': base64.b64encode(data).decode()}
    return u


def qr(url):
    import qrcode
    q = qrcode.QRCode(border=2, box_size=14, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url)
    q.make(fit=True)
    buf = io.BytesIO()
    q.make_image(fill_color='#1b1a17', back_color='white').save(buf, 'PNG')
    os.makedirs(f'{DECK}/assets', exist_ok=True)
    open(f'{DECK}/assets/qr-globalhealthbench-about.png', 'wb').write(buf.getvalue())
    return asset(buf.getvalue(), key='qr-' + url)


# ---------------------------------------------------------------- pieces

def kicker(t, color=ORANGE):
    return ''  # kickers removed on request
    return f'<div style="font:600 28px/1 {MONO};color:{color};text-transform:uppercase;letter-spacing:3px;">{t}</div>'


def ttl(t, size=88):
    return f'<div style="font:800 {size}px/1.04 {BRI};letter-spacing:-2.5px;text-wrap:balance;">{t}</div>'


def card(inner, shadow=INK, pad="36px 40px", extra=""):
    return (f'<div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {shadow};'
            f'padding:{pad};box-sizing:border-box;display:flex;flex-direction:column;gap:16px;min-width:0;{extra}">{inner}</div>')


def fact(org, big, text, color, big_size=84, fs=31, extra=""):
    inner = (f'<div style="font:800 36px/1.1 {BRI};letter-spacing:-.5px;">{org}</div>'
             + (f'<div style="font:800 {big_size}px/0.95 {BRI};letter-spacing:-3px;color:{color};">{big}</div>' if big else '') +
             f'<div style="font:500 {fs}px/1.3 {BRI};text-wrap:pretty;">{text}</div>')
    return card(inner, color, "30px 36px", extra)


def facts_grid(cards, layout):
    """layout: '3' (one row), '2', '2x2', '3+2', '3x2'"""
    cs = [c for c in cards]
    if layout == '3+2':
        cells = ''.join(f'<div style="grid-column:span 2;display:flex;min-width:0;">{c}</div>' for c in cs[:3])
        cells += ''.join(f'<div style="grid-column:span 3;display:flex;min-width:0;">{c}</div>' for c in cs[3:])
        g = 'grid-template-columns:repeat(6,1fr);grid-template-rows:1fr 1fr;'
    else:
        cols = {'3': 3, '2': 2, '2x2': 2, '3x2': 3}[layout]
        rows = {'3': 1, '2': 1, '2x2': 2, '3x2': 2}[layout]
        cells = ''.join(f'<div style="display:flex;min-width:0;">{c}</div>' for c in cs)
        g = f'grid-template-columns:repeat({cols},1fr);grid-template-rows:repeat({rows},1fr);'
    cells = cells.replace('min-width:0;">', 'min-width:0;">', 1)
    return f'<div style="flex:1;min-height:0;display:grid;{g}gap:36px 40px;margin-top:8px;">{cells}</div>'


def fill(c):
    # make a card stretch inside its grid cell
    return c.replace('display:flex;flex-direction:column;gap:16px;min-width:0;', 'display:flex;flex-direction:column;gap:16px;min-width:0;flex:1;', 1)


def b(t):
    return f'<b style="font-weight:800;">{t}</b>'


# ---------------------------------------------------------------- slides

def s_title():
    stats = [("9", "benchmarks", ORANGE), ("25", "languages", BLUE), ("8", "countries", GREEN)]
    cards = ''.join(card(f'<div style="font:800 170px/0.85 {BRI};letter-spacing:-6px;color:{c};">{n}</div>'
                         f'<div style="font:700 48px/1.1 {BRI};">{w}</div>', c, "36px 44px", "flex:1;gap:20px;")
                    for n, w, c in stats)
    body = f'''  <div>{pill("The Agency Fund × Endless Health", INK, "#fff", 28)}</div>
  <div style="font:800 128px/1.0 {BRI};letter-spacing:-4px;">Global Health AI {hl("Benchmarks")}</div>
  <div style="font:500 46px/1.3 {BRI};max-width:1560px;text-wrap:pretty;">Lessons and results from building benchmarks for evaluating 9 health AI services across the Global South</div>
  <div style="font:700 44px/1.2 {BRI};color:{BLUE};">globalhealthbench.org</div>
  <div style="margin-top:auto;display:flex;gap:40px;">{cards}</div>
  <div style="font:500 32px/1.35 {BRI};color:{MUTED};">Supported by Endless Health, The Agency Fund and Advancing Health Online (AHO)</div>'''
    n = ("This part of the session is about benchmarks for health AI. Over the past months, The Agency Fund and Endless Health "
         "worked with 9 organisations that run health AI services in the Global South. Each built a benchmark for its own service. "
         "Together they cover 25 languages and 8 countries. I will share what they learned, with real examples from the teams.")
    return sec('B01 Title', n, bg(36), body)


def s_why():
    hook = card(
        f'<div style="font:600 26px/1 {MONO};color:{ORANGE};letter-spacing:2px;">MYNA MAHILA · INDIA</div>'
        f'<div style="font:500 36px/1.35 {BRI};text-wrap:pretty;">Myna Mahila’s LLM judge {b("failed")} an answer for calling the user “didi” (elder sister in colloquial Hindi).</div>'
        f'<div style="font:500 36px/1.35 {BRI};text-wrap:pretty;">Scoring the same answer for empathy, the same judge {b("praised")} “didi” as culturally resonant.</div>'
        f'<div style="margin-top:auto;display:flex;gap:16px;flex-wrap:wrap;">{chip("bad", "✕ Failed", 30)}{chip("ok", "✓ Praised for empathy", 30)}</div>',
        ORANGE, "40px 44px", "gap:26px;")
    body = f'''  {kicker(KICK)}
  {ttl(f"General benchmarks miss how a tool serves {hl('your users')}")}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1.1fr 1fr;gap:64px;margin-top:16px;">
    <div style="display:flex;flex-direction:column;gap:32px;font:500 40px/1.38 {BRI};text-wrap:pretty;">
      <div>Most checks of these tools rely on general AI benchmarks, which test models on questions written by others, often in a different language and setting.</div>
      <div>A high score may say little about how a tool serves a {b("Kenyan mother texting in Swahili")}, or a {b("nurse midwife in India asking for guidance in Telugu")}.</div>
    </div>
    {hook}
  </div>'''
    n = ("Why build your own benchmark? Most checks of health AI tools use general AI benchmarks. Those test models on questions someone else wrote, "
         "often in another language and another setting. A high score there may tell you little about how the tool serves a Kenyan mother texting in Swahili, "
         "or a nurse midwife in India asking a question in Telugu. A small example from Myna Mahila: their LLM judge failed an answer because it called the woman didi, "
         "which means elder sister in everyday Hindi. But when the same judge scored the same answer for empathy, it praised didi as culturally resonant. "
         "Same word, same judge, opposite verdicts.")
    return sec('B02 Why this exists', n, bg(28), body)


def s_goals():
    def g(nm, t, c):
        return card(f'<div style="font:600 34px/1 {MONO};color:{c};">{nm}</div>'
                    f'<div style="font:600 42px/1.32 {BRI};text-wrap:pretty;">{t}</div>', c, "44px 48px", "flex:1;gap:28px;")
    body = f'''  {kicker(KICK)}
  {ttl(f"Two {hl('goals')}")}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:48px;margin-top:12px;">
    {g("01", "Help health organisations build their own benchmarks: real cases from their services, scored against standards set by their own experts, so they could see how well different AI models do for their use case and where today’s leading models fall short.", ORANGE)}
    {g("02", "Bring together what the 9 teams learned and share the patterns they had in common with others in the field.", BLUE)}
  </div>
  <div style="font:500 36px/1.35 {BRI};text-wrap:pretty;">We gave grants and held regular working sessions. {b("The benchmarks, and the choices behind them, were owned by the organisations.")}</div>'''
    n = ("The programme had two goals. First, help health organisations build their own benchmarks: real cases from their own services, "
         "scored against standards their own experts set. That way they can see how well different AI models do for their use case, and where today's best models fall short. "
         "Second, bring together what the 9 teams learned and share the common patterns with everyone else. "
         "We gave grants and ran regular working sessions, but each organisation owned its benchmark and the choices behind it.")
    return sec('B03 The programme', n, bg(28), body)


COHORT = [
    ("Health helplines that patients chat with", [
        ("Myna Mahila", "India", "Women in low-income neighbourhoods in Mumbai ask a chatbot about sexual and reproductive health.", "1,200 questions in 4 languages"),
        ("Jacaranda Health", "Kenya", "Mothers text a maternal health helpline through pregnancy and after birth.", "528 real exchanges in English, Swahili and a mix"),
        ("SameSame", "South Africa, Zimbabwe", "Queer young people use a mental health service on WhatsApp.", "AI grades self-harm risk so staff can route each case"),
    ]),
    ("Tools for frontline health workers", [
        ("ARMMAN", "India", "Nurse midwives ask for guidance on high-risk pregnancies.", "1,010 real questions in Hindi and Telugu mixed with English"),
        ("Intron Health", "6 African countries", "AI transcribes, translates and answers spoken clinical questions.", "5,200 audio clips in 19 languages, 40+ accents"),
        ("eHealth Africa", "Nigeria", "Turns community health workers’ speech into text and works out what they are asking for.", "30,000 recordings across 4 dialects"),
    ]),
    ("Tools for doctor consultations", [
        ("Pinky Promise", "India", "AI drafts replies to patients’ follow-up questions; a gynaecologist edits before sending.", "996 drafts"),
        ("Intelehealth", "India", "For telemedicine doctors, AI gives a ranked list of likely diagnoses and a treatment plan.", "1,000 case histories"),
    ]),
    ("Tools for after a clinic visit", [
        ("Penda Health", "Kenya", "Patients leaving clinics get AI-written instructions on medicines, test results and vital signs.", "1,000 visits, English and Swahili"),
    ]),
]


def org_card(org, country, line, bench, color, fs=28):
    inner = (f'<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap;">'
             f'<span style="font:800 38px/1.05 {BRI};letter-spacing:-.5px;">{org}</span>'
             f'<span style="font:600 22px/1.2 {MONO};color:{MUTED};text-transform:uppercase;letter-spacing:1px;">{country}</span></div>'
             f'<div style="font:500 {fs}px/1.3 {BRI};text-wrap:pretty;">{line}</div>'
             f'<div style="margin-top:auto;border-top:2px dashed {INK};padding-top:14px;font:800 {fs}px/1.25 {BRI};color:{color};text-wrap:pretty;">{bench}</div>')
    return card(inner, color, "26px 32px", "flex:1;gap:14px;")


GROUP_COL = [ORANGE, BLUE, GREEN, "#7e22ce"]


def group_label(t, c):
    return f'<div style="display:flex;align-items:center;gap:14px;font:700 32px/1 {BRI};"><span style="width:20px;height:20px;border-radius:5px;background:{c};border:2.5px solid {INK};"></span>{t}</div>'


def s_cohort1():
    rows = ''
    for gi in (0, 1):
        g, orgs = COHORT[gi]
        c = GROUP_COL[gi]
        cards = ''.join(org_card(*o, c) for o in orgs)
        rows += (f'<div style="flex:1;min-height:0;display:flex;flex-direction:column;gap:16px;">{group_label(g, c)}'
                 f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(3,1fr);gap:36px;">{cards}</div></div>')
    body = f'''  {kicker(KICK + " · The cohort 1/2")}
  {ttl(f"9 teams, 9 {hl('benchmarks')}", 72)}
  <div style="flex:1;min-height:0;display:flex;flex-direction:column;gap:22px;margin-top:4px;">{rows}</div>'''
    n = ("Here are the 9 teams, in four groups. First, health helplines that patients chat with. Myna Mahila in Mumbai: women in low-income neighbourhoods ask a chatbot about sexual and reproductive health; "
         "their benchmark has 1,200 questions in 4 languages. Jacaranda Health in Kenya: mothers text a maternal health helpline through pregnancy and after birth; 528 real exchanges in English, Swahili and a mix. "
         "SameSame, in South Africa and Zimbabwe: queer young people use a mental health service on WhatsApp, and AI grades self-harm risk so staff can route each case. "
         "Second, tools for frontline health workers. ARMMAN in India: nurse midwives ask about high-risk pregnancies; 1,010 real questions in Hindi and Telugu mixed with English. "
         "Intron Health across 6 African countries: AI transcribes, translates and answers spoken clinical questions; 5,200 audio clips in 19 languages. "
         "eHealth Africa in Nigeria turns community health workers' speech into text and works out what they are asking for; 30,000 recordings across 4 dialects.")
    return sec('B04 Cohort 1/2', n, bg(18, 'padding:68px 120px 72px;'), body)


def s_cohort2():
    cols = ''
    for gi, fr in ((2, 2), (3, 1)):
        g, orgs = COHORT[gi]
        c = GROUP_COL[gi]
        cards = ''.join(org_card(*o, c, fs=42) for o in orgs)
        cols += (f'<div style="grid-column:span {fr};min-height:0;display:flex;flex-direction:column;gap:20px;">{group_label(g, c)}'
                 f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat({fr},1fr);gap:40px;">{cards}</div></div>')
    body = f'''  {kicker(KICK + " · The cohort 2/2")}
  {ttl(f"9 teams, 9 {hl('benchmarks')}", 80)}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(3,1fr);gap:40px;margin-top:6px;">{cols}</div>'''
    n = ("Third, tools for doctor consultations. Pinky Promise in India: AI drafts replies to patients' follow-up questions, and a gynaecologist edits each one before sending; their benchmark has 996 drafts. "
         "Intelehealth in India: for telemedicine doctors, AI gives a ranked list of likely diagnoses and a treatment plan; 1,000 case histories. "
         "And fourth, tools for after a clinic visit. Penda Health in Kenya: patients leaving clinics get AI-written instructions on medicines, test results and vital signs; 1,000 visits in English and Swahili.")
    return sec('B05 Cohort 2/2', n, bg(20), body)


LESSONS = [
    ("LLM judges should be checked against human experts", "LLM judges should be {checked} against human experts"),
    ("Human experts often disagree", "Human experts often {disagree}"),
    ("Multiple specific dimensions work better than a single overall rating", "Multiple specific {dimensions} work better than a single overall rating"),
    ("Start with yes or no questions for each dimension instead of 1 to 5 scales", "Start with {yes or no} questions for each dimension instead of 1 to 5 scales"),
    ("Bigger, pricier LLM judges are not always better", "Bigger, pricier LLM judges are not always {better}"),
    ("Performance and expert agreement for less-resourced languages can be lower", "Performance and expert agreement for {less-resourced languages} can be lower"),
    ("LLM judges bring their own assumptions about good answers", "LLM judges bring their own {assumptions} about good answers"),
    ("Decide what you want to learn before choosing the data", "Decide what you want to learn {before} choosing the data"),
]


def lt(i):
    t = LESSONS[i][1]
    return re.sub(r'\{(.*?)\}', lambda m: hl(m.group(1)), t)


def s_overview():
    items = ''.join(
        f'<div style="display:flex;align-items:center;gap:26px;background:#fff;border:3px solid {INK};border-radius:18px;box-shadow:6px 6px 0 {INK};padding:0 30px;min-height:0;">'
        f'<span style="flex:none;font:700 36px/1 {MONO};color:{ORANGE};">{i+1:02d}</span>'
        f'<span style="font:700 33px/1.18 {BRI};text-wrap:balance;">{t[0]}</span></div>' for i, t in enumerate(LESSONS))
    body = f'''  {kicker(KICK)}
  {ttl(f"The same lessons kept {hl('coming up')}", 84)}
  <div style="font:500 36px/1.32 {BRI};color:{MUTED};text-wrap:pretty;">Many had less to do with the AI itself than with how to measure it: who judges an answer, what standards they use, and which data they test it on.</div>
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(4,1fr);grid-auto-flow:column;gap:22px 40px;margin-top:10px;">{items}</div>'''
    n = ("Across the 9 teams, the same lessons kept coming up. And many of them had less to do with the AI itself than with how to measure it: "
         "who judges an answer, what standards they use, and which data they test it on. There are 8. I will take each one, "
         "first the lesson, then real examples from the teams.")
    return sec('B06 Eight lessons', n, bg(24), body)


def lesson_a(i, lines, notes_, extra=""):
    n = f"{i+1:02d}"
    ls = ''.join(f'<div style="display:flex;gap:24px;align-items:baseline;"><span style="flex:none;width:16px;height:16px;background:{INK};transform:translateY(-6px);"></span><span>{l}</span></div>' for l in lines)
    nch = sum(len(re.sub(r'<[^>]+>', '', l)) for l in lines)
    fs = 38 if extra else (52 if nch < 160 else 46 if nch < 300 else 42)
    body = f'''  {kicker(f"Lesson {n} of 08")}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:330px 1fr;gap:56px;margin-top:8px;">
    <div style="font:800 300px/0.8 {BRI};letter-spacing:-14px;color:{ORANGE};">{n}</div>
    <div style="display:flex;flex-direction:column;gap:{30 if extra else 40}px;min-width:0;">
      {ttl(lt(i), 80)}
      <div style="display:flex;flex-direction:column;gap:20px;font:500 {fs}px/1.36 {BRI};text-wrap:pretty;">{ls}</div>
      {extra}
    </div>
  </div>'''
    return sec(f'B{7+2*i:02d} Lesson {n}', notes_, bg(20), body)


def lesson_b(i, grid, notes_, size=68, foot=""):
    n = f"{i+1:02d}"
    body = f'''  {kicker(f"Lesson {n} of 08 · Examples")}
  {ttl(f"Examples from the {hl('cohort')}", size)}
  <div style="font:600 32px/1.25 {BRI};color:{MUTED};">{LESSONS[i][0]}</div>
  {grid}{foot}'''
    return sec(f'B{8+2*i:02d} Lesson {n} examples', notes_, bg(18, "padding:68px 120px 72px;"), body)


C = [ORANGE, BLUE, GREEN, ORANGE, BLUE, GREEN]


def FG(cards, layout, big=80, fs=31):
    return facts_grid([fill(fact(o, bg_, t, C[k], big, fs)) for k, (o, bg_, t) in enumerate(cards)], layout)


def lessons():
    out = []
    # 01
    out.append(lesson_a(0, [
        "Checking every answer by hand does not scale, so teams use an LLM judge instead.",
        "An LLM judge is only useful if it agrees with the human experts it stands in for, and getting there often takes more than 1 round.",
        "A judge that disagrees with experts usually leans the same way on every answer, too lenient or too strict, rather than making mistakes at random."],
        "Lesson 1. Checking every answer by hand does not scale, so teams use an LLM judge: another AI model that scores the answers. "
        "But a judge is only useful if it agrees with the human experts it replaces, and getting there usually takes more than one round. "
        "The useful thing to know: when a judge disagrees with experts, it usually leans the same way every time. Too lenient, or too strict. It is not random noise, so you can find it and fix it."))
    out.append(lesson_b(0, FG([
        ("Jacaranda Health", "125", f"Jacaranda Health tested {b('9 judges')}. All of them agreed poorly with its experts, and the most lenient judge passed {b('125 answers')} that clinicians said were unsafe."),
        ("Myna Mahila", "40 → 1,200", f"Myna Mahila tested several judges on {b('40 answers')} and chose the one whose scores were closest to its experts. But on the full set of {b('1,200 answers')}, that judge scored far more harshly than the clinicians on the 2 criteria that carry the most risk."),
        ("ARMMAN", "", "ARMMAN’s judge was so strict that the team had to loosen it."),
    ], '3', 84, 36),
        "Examples. Jacaranda Health tested 9 different judges. All of them agreed poorly with their experts. The most lenient one passed 125 answers that clinicians had marked unsafe. "
        "Myna Mahila went the other way. They picked the judge that matched their experts best on 40 answers. But on the full set of 1,200, it was far harsher than clinicians on the two riskiest criteria: "
        "sending a woman with an emergency to a doctor, and making unfair assumptions about her. ARMMAN's judge was so strict they had to loosen it. Too lenient or too strict: always one direction."))
    # 02
    helped = (f'<div style="background:{CREAM};border:2.5px dashed {INK};border-radius:18px;padding:24px 30px;display:flex;flex-direction:column;gap:12px;">'
              f'<div style="font:600 26px/1 {MONO};color:{BLUE};letter-spacing:3px;">WHAT HELPED</div>'
              f'<div style="font:500 34px/1.36 {BRI};text-wrap:pretty;">What helped was getting experts to agree before scaling up. A few of them label a small set of answers, compare where they differ, make the labelling guidelines clearer, and repeat until they agree {b("70 to 80%")} of the time. '
              f'Only then is the full dataset labelled. Asking experts to write down the reason behind each score speeds this up.</div></div>')
    out.append(lesson_a(1, [
        "2 qualified clinicians often score the same answers differently.",
        "They tend to agree on objective calls, such as whether a dose is right, but differ on judgement calls, such as whether an answer is complete.",
        "This sets a limit on how consistent we can expect LLM judges to be."],
        "Lesson 2. Even two qualified clinicians often score the same answer differently. They agree on objective things, like whether a dose is right. "
        "They differ on judgement calls, like whether an answer is complete. That matters, because if experts cannot agree, we cannot expect an LLM judge to agree with them more than they agree with each other. "
        "What helped: a few experts label a small set, look at where they differ, make the guidelines clearer, and repeat until they agree 70 to 80% of the time. Only then label the full dataset. "
        "And ask experts to write down why they gave each score.", helped))
    out.append(lesson_b(1, FG([
        ("Pinky Promise", "98% vs 65%", f"Pinky Promise’s 2 doctors agreed on safety {b('98%')} of the time, but on completeness only {b('65%')} of the time."),
        ("ARMMAN", "100% vs 90%", f"ARMMAN’s 2 annotators agreed on factual correctness {b('100%')} of the time in Hindi and {b('90%')} of the time in Telugu."),
        ("Jacaranda Health", "38%", f"Jacaranda Health’s 4 staff scored the same 514 answers and agreed on safety only {b('38%')} of the time."),
        ("Intron Health", "47% vs 95%", f"Intron Health’s 47 raters gave 14,739 ratings. They agreed exactly {b('47%')} of the time on whether advice suited a rural clinic, and {b('95%')} of the time on whether it could cause harm."),
        ("Intelehealth", "6 doctors", f"Intelehealth stopped keeping 1 right answer per case and moved to {b('6 doctors working in groups of 3')}, after an LLM-based check found mistakes in its labels."),
    ], '3+2', 68, 30),
        "Examples. At Pinky Promise, two doctors agreed on safety 98% of the time, but on completeness only 65%. "
        "ARMMAN's two annotators agreed on factual correctness 100% in Hindi, and 90% in Telugu. "
        "At Jacaranda Health, 4 staff scored the same 514 answers and agreed on safety only 38% of the time. "
        "Intron Health had 47 raters. They agreed exactly only 47% of the time on whether advice suited a rural clinic, but 95% on whether it could cause harm. Objective versus judgement call again. "
        "And Intelehealth moved from one right answer per case to 6 doctors in groups of 3, after an LLM-based check found mistakes in its labels."))
    # 03
    out.append(lesson_a(2, [
        "A single overall score, such as answer quality, often hides what is wrong. 2 reviewers can both give an answer a low score and disagree about why.",
        "So most teams scored a few specific, separate dimensions instead: is it accurate, is it complete, is it clear, is it safe.",
        "Keep to 5 or 6 dimensions. Beyond that, they start to overlap and make decisions harder.",
        "Each dimension can have its own judge. Agreement is worth checking dimension by dimension too."],
        "Lesson 3. A single overall score hides what is wrong. Two reviewers can both give a low score and disagree about why. "
        "So most teams scored a few separate dimensions: is it accurate, complete, clear, safe. Keep it to 5 or 6. Beyond that they overlap and make decisions harder. "
        "Each dimension can have its own judge, and you should check agreement dimension by dimension."))
    out.append(lesson_b(2, FG([
        ("ARMMAN", "7 → 3", f"ARMMAN cut {b('7')} overlapping criteria down to {b('3')}."),
        ("Pinky Promise", "97% vs 52%", f"Pinky Promise’s judge agreed with its doctors {b('97%')} of the time on whether a response acknowledged the patient’s worry, but only {b('52%')} of the time on whether it used everyday words. A single overall agreement number would have hidden that gap."),
        ("Jacaranda Health", "3 · 5 · 8", f"Jacaranda Health builds each score from named yes-or-no checks: {b('3')} for safety, {b('5')} for cultural fit and {b('8')} for tone. A score of 4 or more is a pass, so anyone can see what a 4 is made of."),
    ], '3', 84, 36),
        "Examples. ARMMAN cut 7 overlapping criteria down to 3. "
        "At Pinky Promise, the judge agreed with doctors 97% of the time on whether a reply acknowledged the patient's worry, but only 52% on whether it used everyday words. One overall agreement number would have hidden that gap. "
        "Jacaranda Health builds each score from named yes-or-no checks: 3 for safety, 5 for cultural fit, 8 for tone. So anyone can see what a score of 4 is made of."))
    # 04
    out.append(lesson_a(3, [
        "Many teams began by rating each dimension from 1 to 5, and found that reviewers could not agree on what separated a 3 from a 4. LLM judges struggled with this too.",
        f"A yes or no forces a decision, while a finer scale lets reviewers avoid choosing: compare {b('“is this answer complete?”')} with {b('“how complete is this answer, from 1 to 5?”')}."],
        "Lesson 4. Many teams started by rating each dimension from 1 to 5. Then reviewers could not agree on what separates a 3 from a 4, and LLM judges struggled too. "
        "A yes or no question forces a decision. Compare: is this answer complete? Versus: how complete is this answer, from 1 to 5?"))
    out.append(lesson_b(3, FG([
        ("Pinky Promise", "7 yes-or-no", f"Pinky Promise asks {b('7 yes-or-no questions')}, plus a label for how much the doctor changed the draft, so a half-right answer scores {b('0')}, not half."),
        ("Myna Mahila", "3 points", f"After some testing, Myna Mahila found yes or no too blunt, because most answers sat somewhere in between, and settled on {b('3 points')} for completeness: complete, partly complete and incomplete."),
    ], '2', 120, 42),
        "Examples. Pinky Promise used 7 yes-or-no questions, plus a label for how much the doctor changed the draft. So a half-right answer scores 0, not half. "
        "Myna Mahila found yes or no too blunt, because most answers sat somewhere in between. They settled on 3 points for completeness: complete, partly complete, incomplete. "
        "So the advice is to start with yes or no, and add a middle option only if you need it."))
    # 05
    out.append(lesson_a(4, [
        "A bigger judge can still be worth it if it agrees with your experts more often.",
        "You can run it on only a sample of answers. Or a smaller judge can check everything and pass only the hard cases to the bigger one."],
        "Lesson 5. Bigger, more expensive LLM judges are not always better. A bigger judge can still be worth it if it agrees with your experts more often. "
        "If so, you can run it on only a sample of answers. Or let a small, cheap judge check everything, and send only the hard cases to the big one."))
    bars = [("Gemma 4 (open)", 63.7, ORANGE), ("DeepSeek v4 Flash, ~11× bigger", 56.1, GREY), ("Gemini 3.1 Flash Lite", 47.6, GREY), ("Claude Haiku 4.5", 44.4, GREY)]
    bh = ''.join(
        f'<div style="display:flex;flex-direction:column;gap:10px;"><div style="font:{700 if c == ORANGE else 500} 32px/1.15 {BRI};">{nm}</div>'
        f'<div style="display:flex;align-items:center;gap:22px;"><div style="width:{v / 70 * 620:.0f}px;height:46px;border-radius:23px;background:{c};border:3px solid {INK};box-sizing:border-box;"></div>'
        f'<div style="font:800 48px/1 {BRI};color:{c if c == ORANGE else INK};">{v}%</div></div></div>' for nm, v, c in bars)
    myna = card(f'<div style="display:flex;align-items:baseline;gap:16px;flex-wrap:wrap;"><span style="font:800 38px/1.1 {BRI};">Myna Mahila</span>'
                f'<span style="font:600 24px/1.2 {MONO};color:{MUTED};">AGREEMENT WITH EXPERTS · 40 ANSWERS</span></div>'
                f'<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly;gap:18px;">{bh}</div>', ORANGE, "32px 40px", "flex:1;")
    right = (fill(fact("SameSame", "$0.14 → 89.89%", f"At SameSame, GPT-4.1 Nano, at {b('$0.14')} per 1,000 messages, predicted the right risk level {b('89.89%')} of the time, and Gemini 3.1 Flash Lite, at {b('$0.26')}, predicted it {b('88.11%')} of the time, though the sample was too small for firm conclusions.", BLUE, 60, 29))
             + fill(fact("Jacaranda Health", "40% vs 34%", f"Jacaranda Health’s 9 judges cost from 20 cents to 27 dollars to score 1,000 responses. Claude Opus 4.7, the most expensive, agreed with its experts about {b('40%')} of the time, and Gemini 3.1 Flash-Lite, at 89 cents, agreed {b('34%')} of the time.", GREEN, 60, 28)))
    grid = (f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-top:8px;">'
            f'<div style="display:flex;min-width:0;">{myna}</div><div style="display:flex;flex-direction:column;gap:36px;min-width:0;">{right}</div></div>')
    out.append(lesson_b(4, grid,
        "Examples. Myna Mahila compared 4 judges on 40 answers. The open model Gemma 4 agreed with their experts 63.7% of the time. DeepSeek v4 Flash, about 11 times bigger, got 56.1%. "
        "Gemini 3.1 Flash Lite 47.6%, and Claude Haiku 4.5 44.4%. The smallest, open model came out on top. "
        "SameSame: GPT-4.1 Nano, at 14 cents per 1,000 messages, got the risk level right 89.89% of the time. Gemini 3.1 Flash Lite at 26 cents got 88.11%. That was a small sample. "
        "Jacaranda Health tried 9 judges costing from 20 cents to 27 dollars per 1,000 responses. The most expensive, Claude Opus 4.7, agreed about 40%. Gemini 3.1 Flash-Lite, about 30 times cheaper, got 34%. "
        "Their plan: run Flash-Lite on every message and send only the unclear ones to Opus."))
    # 06
    out.append(lesson_a(5, [
        "Across teams, results were worse in low-resource languages, the ones with little text online to learn from.",
        "What gets worse differs by team. So it is worth checking every dimension in every language.",
        "Experts agree less in the weaker language too."],
        "Lesson 6. Across teams, results were worse in low-resource languages: languages with little text online for models to learn from. "
        "What gets worse is different for each team, so check every dimension in every language. And it is not just the AI: experts also agree less with each other in the weaker language."))
    out.append(lesson_b(5, FG([
        ("Intron Health", "5.5% vs 47.7%", f"In Intron Health’s benchmark, the best speech models got {b('5.5%')} of words wrong in French and {b('47.7%')} wrong in Akan."),
        ("Myna Mahila", "98% vs 85%", f"Myna Mahila’s chatbot was accurate on 94% of answers overall, but on {b('98%')} in Hindi and only {b('85%')} in Minglish, which is Marathi typed in English letters."),
        ("ARMMAN", "96% vs 76%", f"ARMMAN’s labellers agreed on completeness {b('96%')} of the time in Hindi and {b('76%')} of the time in Telugu."),
        ("Jacaranda Health", "3–21 pts lower", f"Jacaranda Health’s LLM judges rated Swahili responses {b('3 to 21 percentage points')} lower than English ones."),
        ("Penda Health", "94.6% vs 87.2%", f"Penda Health’s medicine instructions were clearly understandable {b('94.6%')} of the time in English and {b('87.2%')} of the time in Kiswahili."),
    ], '3+2', 56, 28),
        "Examples. Intron Health: the best speech models got 5.5% of words wrong in French, and 47.7% in Akan. "
        "Myna Mahila: accurate on 98% in Hindi, but only 85% in Minglish, which is Marathi typed in English letters. "
        "Jacaranda Health: LLM judges rated Swahili answers 3 to 21 points lower than English ones. Every closed model was harsher on Swahili; the two open Gemma models less so. "
        "Penda Health: medicine instructions were clearly understandable 94.6% of the time in English, 87.2% in Kiswahili. "
        "ARMMAN: labellers agreed on completeness 96% in Hindi, 76% in Telugu. "
        "And for Intron and eHealth Africa, many African languages have no single spelling for a word, so a correct transcription can be counted as a mistake.",
        foot=f'<div style="font:500 25px/1.3 {BRI};color:{MUTED};margin-top:4px;">Many African languages have no single spelling for a word. When the model and the expert spell a word differently, it counts as a mistake even though both are right. Intron Health and eHealth Africa both found this.</div>'))
    # 07
    out.append(lesson_a(6, [
        "Myna Mahila’s LLM judge failed one of the chatbot’s answers for calling the user didi, a word common in colloquial Hindi that means elder sister. Yet when it scored the same answer for empathy, the same judge praised the use of didi as culturally resonant.",
        "The didi example was not a one-off."],
        "Lesson 7. Remember the didi example from the start? It was not a one-off. LLM judges bring their own idea of a good answer, and they marked local norms as wrong. "
        "The fix: write the local standard into the checklist, so the judge scores against local practice and not its own idea of politeness."))
    out.append(lesson_b(6, FG([
        ("Jacaranda Health", "8 of 9", f"{b('8 of the 9')} judges that Jacaranda Health tested rated cultural fit lower than its Kenyan clinicians did. It wrote local phrasing, such as the Swahili greeting habari mama, into its checklist, so its judge would score against local practice and not its own idea of politeness."),
        ("Myna Mahila", "0–2% vs 54%", f"Myna Mahila’s doctors, social workers and community member failed {b('0 to 2%')} of answers on bias, and the LLM judge failed {b('54%')} of them, mostly over how the woman was addressed."),
        ("HealthBench", "", "The judges in HealthBench, OpenAI’s public health benchmark, gave low scores to medically correct, locally appropriate answers from Myna Mahila’s chatbot for mentioning breastfeeding in public or suggesting fish during pregnancy."),
        ("Pinky Promise", "98% vs 55%", f"Pinky Promise’s judge passed {b('98%')} of drafts on safety but only {b('55%')} on whether they used everyday language, a result the experts called too harsh."),
    ], '2x2', 60, 28),
        "Examples. Jacaranda Health: 8 of 9 judges rated cultural fit lower than their Kenyan clinicians did. So they wrote local phrases like habari mama and pole kwa hilo into the checklist. "
        "Myna Mahila: experts failed 0 to 2% of answers on bias. The LLM judge failed 54%, mostly over how the woman was addressed. That is the didi problem at scale. "
        "HealthBench, OpenAI's public benchmark: its judges gave low scores to medically correct, locally appropriate answers from Myna Mahila's chatbot, for mentioning breastfeeding in public or suggesting fish during pregnancy. "
        "Pinky Promise: the judge passed 98% of drafts on safety but only 55% on everyday language, which the experts said was too harsh."))
    # 08
    out.append(lesson_a(7, [
        "How a team chooses its data decides what it can learn from the benchmark.",
        "What is left out matters too."],
        "Lesson 8, the last one. How you choose your data decides what you can learn from the benchmark. And what you leave out matters too. So decide first what you want to learn."))
    out.append(lesson_b(7, FG([
        ("Myna Mahila", "", f"Myna Mahila wanted to test emergencies, so {b('a third')} of its questions were high risk, far more than in real use."),
        ("Jacaranda Health", "", f"Jacaranda Health wanted to capture a normal day, so it sampled real messages {b('at random')}."),
        ("Penda Health", "", f"Penda Health sampled {b('at least 30 visits per clinic')} so it could report results for each clinic."),
        ("SameSame", "", f"SameSame wanted to test every risk level, but none of its {b('17,000 users')} had sent a message at one high-risk level, so it wrote messages like the ones it expected for that level."),
        ("Intelehealth", "", "Intelehealth leaves out cases that need imaging, which makes its data less like what its clinics see."),
    ], '3+2', 68, 30),
        "Examples. Myna Mahila wanted to test emergencies, so a third of its questions were high risk, far more than in real use. "
        "Jacaranda Health wanted a normal day, so it sampled real messages at random, split evenly across its 3 languages to compare Swahili with English. "
        "Penda Health sampled at least 30 visits per clinic, so it could report results for each clinic. "
        "SameSame: none of its 17,000 users had ever sent a message at one high-risk level, so the team wrote messages like the ones they expected. "
        "Intelehealth leaves out cases that need imaging, which makes its data less like what its clinics actually see. Each choice answers a different question."))
    return out


def s_close():
    q = qr(URL)
    body = f'''  {kicker(KICK)}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:auto 1fr;gap:90px;align-items:center;">
    <div style="background:#fff;border:3px solid {INK};border-radius:28px;box-shadow:12px 12px 0 {ORANGE};padding:28px;">
      <img src="{q}" alt="QR code to {URL}" style="display:block;width:620px;height:620px;image-rendering:pixelated;">
    </div>
    <div style="display:flex;flex-direction:column;gap:40px;min-width:0;">
      {ttl(f"Read the full {hl('lessons')}", 104)}
      <div style="font:700 64px/1.1 {MONO};letter-spacing:-2px;color:{BLUE};">globalhealthbench.org</div>
      <div style="font:500 42px/1.35 {BRI};text-wrap:pretty;">Each team’s methods, scoring rubrics and results, with a worked example on each team’s page.</div>
    </div>
  </div>'''
    n = ("That is a quick tour. The full write-up is at globalhealthbench.org: scan the QR code. It has each team's methods, scoring rubrics and results, "
         "with a worked example on each team's page. This work was supported by Endless Health, The Agency Fund and Advancing Health Online.")
    return sec('B23 Read the full lessons', n, bg(20), body)


def s_why_short():
    body = f'''  {kicker(KICK)}
  {ttl(f"Standard benchmarks don’t reflect {hl('where these tools run')}", 104)}
  <div style="font:500 52px/1.35 {BRI};max-width:1560px;text-wrap:pretty;margin-top:24px;">They test a model on someone else’s questions, in someone else’s language. They don’t tell a team how {b("its own tool")} does for {b("its own users")}.</div>'''
    n = ("Why this initiative? General health benchmarks test a model on questions someone else wrote, often in another language. "
         "They don't tell a team how its own tool does for its own users.")
    return sec('B02 Why this exists', n, bg(28), body)


def s_programme():
    def st(big, small, c):
        return card(f'<div style="font:800 92px/0.95 {BRI};letter-spacing:-3px;color:{c};">{big}</div>'
                    f'<div style="font:500 40px/1.3 {BRI};text-wrap:pretty;">{small}</div>', c, "44px 48px", "flex:1;gap:24px;")
    cards = st("$20k", "grant per organisation", ORANGE) + st("Model only", "performance, not adoption or outcomes", BLUE) + st("Public", "learnings and methods. Datasets stay private", GREEN)
    body = f'''  {kicker(KICK)}
  {ttl(f"The {hl('initiative')}")}
  <div style="font:500 44px/1.35 {BRI};max-width:1600px;text-wrap:pretty;">Each team built a benchmark from its own real data, in the languages its users speak.</div>
  <div style="margin-top:auto;display:flex;gap:40px;">{cards}</div>'''
    n = ("The Agency Fund and Endless Health gave each organisation a 20,000 dollar grant to build a benchmark from its own production data, "
         "in its users' languages. Scope was model performance only, not adoption or health outcomes. The learnings and methods are public; "
         "each organisation keeps its dataset.")
    return sec('B03 The initiative', n, bg(28), body)


def s_cohort_table():
    rows = [("Myna Mahila", "India", "Sexual and reproductive health chatbot for women", "Live"),
            ("Jacaranda Health", "Kenya", "Pregnancy and newborn helpline by SMS", "Live"),
            ("ARMMAN", "India", "Guidance for nurse midwives", "Live"),
            ("Pinky Promise", "India", "Drafts doctors’ replies to patients", "Live"),
            ("Intelehealth", "India", "Likely diagnoses for telemedicine doctors", "Live"),
            ("Intron Health", "6 African countries", "Clinical speech to text and translation", "Pre-launch"),
            ("Penda Health", "Kenya", "Medicine instructions after a clinic visit", "Pre-launch"),
            ("eHealth Africa", "Nigeria", "Hausa clinical speech to text", "Pre-launch"),
            ("SameSame", "South Africa, Zimbabwe", "Grades self-harm risk in WhatsApp messages", "Pre-launch")]
    th = f'font:600 24px/1 {MONO};color:{GREY};text-transform:uppercase;letter-spacing:2px;padding:0 0 14px;text-align:left;'
    td = f'font:500 31px/1.2 {BRI};padding:13px 24px 13px 0;border-top:2px solid #e8e4d8;vertical-align:middle;'
    def stage(t):
        c = GREEN if t == "Live" else BLUE
        return f'<span style="font:600 24px/1 {MONO};color:#fff;background:{c};border-radius:999px;padding:7px 14px;white-space:nowrap;">{t}</span>'
    trs = ''.join(f'<tr><td style="{td}font-weight:800;">{o}</td><td style="{td}color:{MUTED};">{c}</td><td style="{td}">{w}</td><td style="{td}">{stage(s_)}</td></tr>' for o, c, w, s_ in rows)
    table = (f'<table style="width:100%;border-collapse:collapse;"><thead><tr><th style="{th}">Organisation</th><th style="{th}">Country</th>'
             f'<th style="{th}">What the AI does</th><th style="{th}">Stage</th></tr></thead><tbody>{trs}</tbody></table>')
    body = f'''  {kicker(KICK)}
  {ttl(f"The cohort {hl('at a glance')}", 80)}
  {card(table, INK, "26px 40px", "margin-top:8px;")}'''
    n = ("Nine organisations: five with tools already live, four before launch. Chatbots for women and mothers, tools for nurse midwives and doctors, "
         "speech to text for health workers, and a mental health service. All in India and Africa.")
    return sec('B04 The cohort', n, bg(28), body)


def main():
    slides = [s_title(), s_why_short(), s_programme(), s_cohort_table(), s_overview()] + lessons() + [s_close()]
    tpl = head + '\n'.join(slides) + tail
    TITLE = 'Global Health AI Benchmarks @ GDHF 2026'
    tpl = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', tpl, count=1)
    keep = {k: v for k, v in man.items() if not v['mime'].startswith('image/') or k in tpl}

    def enc(o):
        return json.dumps(o, ensure_ascii=False).replace('</', '<\\u002F')
    out = base
    m = part(out, 'manifest'); out = out[:m.start(2)] + enc(keep) + out[m.end(2):]
    m = part(out, 'template'); out = out[:m.start(2)] + enc(tpl) + out[m.end(2):]
    out = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE}</title>', out, count=1)
    open(f'{DECK}/index.html', 'w').write(out)
    open(f'{HERE}/template.html', 'w').write(tpl)
    print('slides', len(slides), 'MB', round(len(out) / 1e6, 2))


if __name__ == '__main__':
    main()
