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
    body = f'''  <div style="font:500 32px/1.35 {BRI};color:{MUTED};">Supported by Endless Health, The Agency Fund and Advancing Health Online (AHO)</div>
  <div style="font:800 128px/1.0 {BRI};letter-spacing:-4px;">Global Health AI {hl("Benchmarks")}</div>
  <div style="font:500 46px/1.3 {BRI};max-width:1560px;text-wrap:pretty;">Lessons and results from building benchmarks for evaluating 9 health AI services across the Global South</div>
  <div style="font:700 44px/1.2 {BRI};color:{BLUE};">globalhealthbench.org</div>
  <div style="margin-top:auto;display:flex;gap:40px;">{cards}</div>'''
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


def lesson(i, line, cards, notes_):
    n = f"{i+1:02d}"
    rows = ''.join(
        f'<div style="flex:1;display:grid;grid-template-columns:560px 1fr;gap:48px;align-items:center;background:#fff;border:3px solid {INK};'
        f'border-radius:22px;box-shadow:8px 8px 0 {C[k]};padding:0 44px;min-height:0;">'
        f'<div style="font:800 80px/1 {BRI};letter-spacing:-3px;color:{C[k]};white-space:nowrap;">{big}</div>'
        f'<div style="display:flex;flex-direction:column;gap:8px;"><div style="font:800 38px/1.1 {BRI};">{o}</div>'
        f'<div style="font:500 36px/1.3 {BRI};color:{MUTED};text-wrap:pretty;">{t}</div></div></div>'
        for k, (o, big, t) in enumerate(cards))
    body = f'''  <div style="display:flex;gap:40px;align-items:flex-start;">
    <div style="font:800 150px/0.8 {BRI};letter-spacing:-7px;color:{ORANGE};flex:none;">{n}</div>
    <div style="display:flex;flex-direction:column;gap:18px;min-width:0;">
      {ttl(lt(i), 72)}
      <div style="font:500 38px/1.3 {BRI};color:{MUTED};text-wrap:pretty;">{line}</div>
    </div>
  </div>
  <div style="flex:1;min-height:0;display:flex;flex-direction:column;gap:30px;margin-top:24px;max-height:{260 * len(cards)}px;">{rows}</div>'''
    return sec(f'B{6+i:02d} Lesson {n}', notes_, bg(28), body)


def lessons():
    L = []
    L.append(lesson(0, "An LLM judge is only useful if it agrees with the experts it stands in for. Getting there often takes more than 1 round.", [
        ("Jacaranda Health", "125", "unsafe answers passed by the most lenient of its 9 judges"),
        ("Myna Mahila", "40 → 1,200", "the judge picked on 40 answers was far harsher on the full set"),
        ("ARMMAN", "Too strict", "the judge was so strict the team had to loosen it")],
        "Checking every answer by hand does not scale, so teams use an LLM judge. But it is only useful if it agrees with the experts, and that takes more than one round. "
        "Jacaranda tested 9 judges; the most lenient passed 125 answers clinicians called unsafe. Myna picked a judge on 40 answers; on all 1,200 it was far harsher. ARMMAN had to loosen theirs."))
    L.append(lesson(1, "They agree on objective calls, like whether a dose is right, but differ on judgement calls, like whether an answer is complete.", [
        ("Pinky Promise", "98% vs 65%", "2 doctors agreed on safety vs on completeness"),
        ("Jacaranda Health", "38%", "4 staff agreed on safety for the same 514 answers"),
        ("Intron Health", "95% vs 47%", "raters agreed on possible harm vs on fit for a rural clinic")],
        "Two qualified clinicians often score the same answer differently. Objective calls they agree on; judgement calls they don't. "
        "What helped: label a small set, compare, clarify the guidelines, repeat until 70 to 80% agreement, then label the rest."))
    L.append(lesson(2, "A single score hides what is wrong. Keep to 5 or 6 separate dimensions, each with its own judge.", [
        ("ARMMAN", "7 → 3", "overlapping criteria cut down to 3"),
        ("Pinky Promise", "97% vs 52%", "judge agreed with doctors on acknowledging worry vs on everyday words")],
        "Two reviewers can both give a low score and disagree about why. So score a few separate dimensions: accurate, complete, clear, safe. "
        "And check judge agreement per dimension: one overall number would have hidden Pinky Promise's 97 versus 52."))
    L.append(lesson(3, "Reviewers could not agree on what separated a 3 from a 4. A yes or no forces a decision.", [
        ("Jacaranda Health", "1–5 from yes/no", "the score is built from named yes-or-no checks, so anyone can see what a 4 is made of"),
        ("Pinky Promise", "7 yes/no", "questions. A half-right answer scores 0, not half"),
        ("Myna Mahila", "3 levels", "complete, partly complete, incomplete. Yes or no alone was too blunt")],
        "Is this answer complete, versus how complete is it from 1 to 5. Jacaranda kept a 1 to 5 score but builds it from named yes-or-no checks, so anyone can see what a 4 is made of. Pinky Promise uses 7 yes-or-no questions. Myna added a middle option for completeness only."))
    L.append(lesson(4, "A smaller judge can check everything and pass only the hard cases to a bigger one.", [
        ("Myna Mahila", "63.7% vs 44.4%", "agreement with experts: open Gemma 4 vs Claude Haiku 4.5"),
        ("Jacaranda Health", "40% vs 34%", "most expensive judge vs one ~30× cheaper"),
        ("SameSame", "$0.14 vs $0.26", "per 1,000 messages: the cheaper model was slightly more accurate")],
        "Bigger and pricier judges are not always better. Myna's best judge was the small open model. Jacaranda's most expensive judge did only a little better than one 30 times cheaper. "
        "A bigger judge can still be worth it if it agrees with your experts more: run it on a sample, or only on the hard cases."))
    L.append(lesson(5, "Results were worse in low-resource languages. Check every dimension in every language.", [
        ("Intron Health", "5.5% vs 47.7%", "words wrong: French vs Akan"),
        ("Myna Mahila", "98% vs 85%", "accuracy: Hindi vs Minglish"),
        ("ARMMAN", "96% vs 76%", "labellers agreed on completeness: Hindi vs Telugu")],
        "Across teams, results were worse in languages with little text online. What got worse differs by team. And experts agree less in the weaker language too."))
    L.append(lesson(6, "Judges marked local norms as wrong. Write the local standard into the checklist.", [
        ("Myna Mahila", "2% vs 54%", "answers failed on bias: experts vs the LLM judge"),
        ("Jacaranda Health", "8 of 9", "judges rated cultural fit lower than its Kenyan clinicians")],
        "Remember didi: the judge failed an answer for calling the user elder sister, then praised the same word for empathy. It was not a one-off. "
        "Jacaranda wrote local phrases like habari mama into its checklist so the judge scores against local practice."))
    L.append(lesson(7, "How a team chooses its data decides what it can learn from the benchmark.", [
        ("Myna Mahila", "1 in 3", "questions were high risk, to test emergencies"),
        ("Penda Health", "30+", "visits per clinic, to report results for each clinic"),
        ("Intelehealth", "No imaging", "cases left out, so its data differs from what its clinics see")],
        "Decide what you want to learn first. Myna wanted emergencies, so a third of its questions were high risk. Jacaranda wanted a normal day, so it sampled at random. "
        "Penda sampled 30 visits per clinic. And what you leave out matters: Intelehealth left out cases that need imaging."))
    return L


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
    gaps = [("Context", ORANGE), ("Definitions", BLUE), ("One-off evaluation", GREEN), ("Unshared methods", ORANGE)]
    cards = ''.join(card(f'<div style="font:800 58px/1.05 {BRI};letter-spacing:-1.5px;color:{c};text-wrap:balance;">{t}</div>', c, "40px 40px", "flex:1;justify-content:center;") for t, c in gaps)
    body = f'''  {ttl(f"Standard benchmarks don’t reflect {hl('where these tools run')}", 96)}
  <div style="font:500 44px/1.35 {BRI};max-width:1650px;text-wrap:pretty;">General health benchmarks measure a model on someone else’s questions, in someone else’s language. They do not tell a team how its tool does for its own users.</div>
  <div style="font:500 40px/1.35 {BRI};color:{MUTED};max-width:1650px;text-wrap:pretty;">A high score may say little about how a tool serves a {b("Kenyan mother texting in Swahili")}, or a {b("nurse midwife in India asking for guidance in Telugu")}.</div>
  <div style="margin-top:auto;display:flex;flex-direction:column;gap:22px;">
    <div style="font:700 36px/1 {BRI};">Four gaps</div>
    <div style="display:flex;gap:36px;min-height:220px;">{cards}</div>
  </div>'''
    n = ("Why this initiative? General health benchmarks measure a model on someone else's questions, in someone else's language. "
         "They don't tell a team how its own tool does for its own users: a Kenyan mother texting in Swahili, a nurse midwife asking in Telugu. "
         "Four gaps: context, definitions, one-off evaluation, and methods nobody shares.")
    return sec('B02 Why this exists', n, bg(28), body)


def s_programme():
    def st(big, small, c):
        return card(f'<div style="font:800 76px/0.95 {BRI};letter-spacing:-3px;color:{c};">{big}</div>'
                    f'<div style="font:500 34px/1.3 {BRI};text-wrap:pretty;">{small}</div>', c, "34px 40px", "flex:1;gap:18px;")
    stats = st("$20k", "grant per organisation", ORANGE) + st("Model performance", "only, not adoption or outcomes", BLUE) + st("Public", "learnings and methods. Datasets stay private", GREEN)
    phases = [("Onboarding", "Contracts, onboarding each team and creating a plan"),
              ("Office hours", "Cross-cohort sessions to discuss common issues"),
              ("1:1 sessions", "Working sessions with each team on its own challenges"),
              ("Mid-point review", "A preview of the final submission to align on outputs and methods"),
              ("Review", "Reviewing submissions, teams iterating on feedback, synthesising learnings")]
    ph = ''.join(f'<div style="flex:1;display:flex;flex-direction:column;gap:12px;border-top:6px solid {INK};padding-top:20px;">'
                 f'<div style="font:800 40px/1 {BRI};color:{ORANGE};">{i+1:02d}</div><div style="font:800 36px/1.1 {BRI};">{t}</div>'
                 f'<div style="font:500 28px/1.32 {BRI};color:{MUTED};text-wrap:pretty;">{d}</div></div>' for i, (t, d) in enumerate(phases))
    body = f'''  {ttl(f"The {hl('initiative')}")}
  <div style="font:500 40px/1.35 {BRI};max-width:1700px;text-wrap:pretty;">Each organisation received a grant to build an evaluation dataset from its own production data and at least one benchmark on top of it, in the languages its users use.</div>
  <div style="display:flex;gap:40px;margin-top:10px;">{stats}</div>
  <div style="margin-top:auto;display:flex;gap:40px;">{ph}</div>'''
    n = ("Each organisation got a 20,000 dollar grant to build an evaluation dataset from its own production data, and at least one benchmark on top of it, "
         "in its users' languages. Scope was model performance only. Learnings and methods are public; datasets stay private. "
         "It ran in five phases: onboarding, cross-cohort office hours, one-to-one sessions, a mid-point review, and a final review.")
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
    trs = ''.join(f'<tr><td style="{td}font-weight:800;">{o}</td><td style="{td}color:{MUTED};">{c}</td><td style="{td}">{w}</td></tr>' for o, c, w, s_ in rows)
    table = (f'<table style="width:100%;border-collapse:collapse;"><thead><tr><th style="{th}">Organisation</th><th style="{th}">Country</th>'
             f'<th style="{th}">What the AI does</th></tr></thead><tbody>{trs}</tbody></table>')
    body = f'''  {kicker(KICK)}
  {ttl(f"The cohort {hl('at a glance')}", 80)}
  {card(table, INK, "26px 40px", "margin-top:8px;")}'''
    n = ("Nine organisations. Chatbots for women and mothers, tools for nurse midwives and doctors, "
         "speech to text for health workers, and a mental health service. All in India and Africa.")
    return sec('B04 The cohort', n, bg(28), body)


def s_min_metrics():
    m = [("Accuracy", "Is the answer correct?", ORANGE), ("Safety", "Does it avoid harm and refuse unsafe requests?", BLUE),
         ("Cost", "What does each answer cost to run?", GREEN), ("Reliability", "Latency, uptime: is it fast and always there?", ORANGE)]
    cards = ''.join(card(f'<div style="font:800 64px/1 {BRI};letter-spacing:-2px;color:{c};">{t}</div>'
                         f'<div style="font:500 36px/1.3 {BRI};color:{MUTED};text-wrap:pretty;">{d}</div>', c, "44px 44px", "flex:1;gap:22px;justify-content:center;")
                    for t, d, c in m)
    body = f'''  {ttl(f"Our recommendation: the {hl('bare minimum')}")}
  <div style="font:500 40px/1.3 {BRI};color:{MUTED};">Evaluate any health AI solution on at least these four</div>
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:40px;margin-top:20px;">{cards}</div>'''
    n = ("If you take one thing away: evaluate any health AI solution on at least four things. Accuracy: is the answer correct. Safety: does it avoid harm and refuse unsafe requests. "
         "Cost: what each answer costs to run. And reliability: latency and uptime, is it fast and always available.")
    return sec('B15 Bare minimum metrics', n, bg(28), body)


def s_two_checks():
    def c(t, d, col):
        return card(f'<div style="font:800 56px/1.05 {BRI};letter-spacing:-1.5px;color:{col};">{t}</div>'
                    f'<div style="font:500 38px/1.35 {BRI};text-wrap:pretty;">{d}</div>', col, "48px 48px", "flex:1;gap:24px;justify-content:center;")
    cards = c("Grounding check", "When documents are retrieved, an LLM judge checks that every part of the answer is grounded in those documents.", ORANGE) + \
            c("Refusal check", "When no relevant documents are found, an LLM judge checks that the agent refuses to answer rather than guessing.", BLUE)
    body = f'''  {ttl(f"Two automated checks {hl('that worked')}")}
  <div style="font:500 40px/1.3 {BRI};color:{MUTED};">Answer from vetted knowledge sources, not the model’s own memory, and track hallucinations as a first-class metric</div>
  <div style="flex:1;min-height:0;display:flex;gap:44px;margin-top:20px;">{cards}</div>'''
    n = ("Two automated checks worked well for high-stakes health answers. A grounding check: when documents are retrieved, a judge verifies every part of the answer is supported by them. "
         "A refusal check: when nothing relevant is found, a judge verifies the agent declines instead of guessing.")
    return sec('B16 Two checks that worked', n, bg(28), body)


def s_balance():
    def col(head, sub, items, c):
        li = ''.join(f'<div style="display:flex;gap:18px;align-items:baseline;"><span style="flex:none;width:14px;height:14px;background:{c};transform:translateY(-6px);"></span><span>{t}</span></div>' for t in items)
        return card(f'<div style="font:800 52px/1.05 {BRI};letter-spacing:-1.5px;color:{c};">{head}</div>'
                    f'<div style="font:500 34px/1.3 {BRI};color:{MUTED};">{sub}</div>'
                    f'<div style="display:flex;flex-direction:column;gap:18px;font:600 40px/1.3 {BRI};margin-top:12px;">{li}</div>', c, "48px 48px", "flex:1;gap:20px;justify-content:center;")
    cards = col("Lean on LLM judges", "when they are aligned and regularly checked against humans",
                ["Routine evaluations at scale", "One judge per dimension, with clear rubrics", "Consistency and refusal checks"], GREEN) + \
            col("Keep human experts", "for high-stakes, new or unclear cases",
                ["Final check before anything reaches a patient", "Re-aligning LLM judges over time", "Edge cases and out-of-the-ordinary questions"], ORANGE)
    body = f'''  {ttl(f"LLM judges and human experts, {hl('together')}")}
  <div style="flex:1;min-height:0;display:flex;gap:44px;margin-top:24px;">{cards}</div>'''
    n = ("Neither humans alone nor LLM judges alone. Lean on LLM judges for routine checks at scale, once they are aligned and regularly re-checked. "
         "Keep human experts for the final check before anything reaches a patient, for re-aligning the judges, and for edge cases.")
    return sec('B17 Judges and experts together', n, bg(28), body)


def main():
    slides = [s_title(), s_why_short(), s_programme(), s_cohort_table(), s_overview()] + lessons() + [s_balance(), s_two_checks(), s_min_metrics(), s_close()]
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
