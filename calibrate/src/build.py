#!/usr/bin/env python3
"""Build the GDHF 2026 Calibrate deck (CHW Buddy example) as one self-contained bundled HTML file.

Reads the Nudge-talk bundle (theme, fonts, runtime, reused slides), the calibrate-ai-commons-talk bundle
(alignment slides), the GDHF J-PAL slide builders (why_fail, two_kinds), deck_data.json (+ demo_results.json
if present) and the chw-buddy repo (for file:line references). Writes /home/claude/work/deck/index.html.

    python3 -I /home/claude/work/deck/src/build.py
"""
import base64, io, json, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
WORK = os.path.dirname(DECK)
REPOS = '/home/claude/repos'
sys.path.insert(0, HERE)
import ui as U
from ui import *  # noqa
import new_slides as JP  # GDHF J-PAL slide builders (copied from gdhf-evaluating-health-ai-for-impact/src)
from noora_part2 import rep, swap_img2  # GDHF J-PAL helpers, reused as-is

# ---------------------------------------------------------------- data
D = json.load(open(f'{DECK}/deck_data.json'))


def merge_results():
    """demo_results.json (written by the dry-run agent) overrides deck_data blocks with the same top-level key."""
    p = f'{WORK}/demo_results.json'
    if not os.path.exists(p):
        return []
    R = json.load(open(p))
    used = []
    for k, v in R.items():
        if k in D and isinstance(D[k], dict) and isinstance(v, dict):
            D[k].update(v)
            D[k].setdefault('placeholder', False)
            if 'placeholder' not in v:
                D[k]['placeholder'] = False
            used.append(k)
    return used


MERGED = merge_results()


def pct(x):
    x = float(x)
    return f'{x:.0f}%' if abs(x - round(x)) < 0.05 else f'{x:.1f}%'


# chw-buddy repo: file:line for the planted bugs (v1 = what the run used)
def kb_lines():
    for p in (f'{WORK}/chw-buddy/prompts/knowledge_base.md', f'{WORK}/chw-buddy/versions/v1/knowledge_base.md'):
        if os.path.exists(p):
            lines = open(p).read().split('\n')
            while lines and not lines[-1].strip():
                lines.pop()
            def find(s):
                for i, l in enumerate(lines, 1):
                    if s in l:
                        return i
                return None
            return lines, find
    return None, lambda s: None


KB, kb_find = kb_lines()
L_COUGH = kb_find('cough syrup from the pharmacy') or 19
L_ONLY = kb_find('TODAY ONLY') or 38
L_END = len(KB) if KB else 47

# ---------------------------------------------------------------- source bundles


def part(html, typ):
    return re.search(r'(<script type="__bundler/%s">)(.*?)(</script>)' % typ, html, re.S)


base = open(f'{REPOS}/Nudge-talk/index.html').read()
comm = open(f'{REPOS}/calibrate-ai-commons-talk/index.html').read()
man = json.loads(part(base, 'manifest').group(2))
man.update(json.loads(part(comm, 'manifest').group(2)))
tN = json.loads(part(base, 'template').group(2))
tC = json.loads(part(comm, 'template').group(2))
NUDGE = re.findall(r'<section.*?</section>', tN, re.S)          # Nudge N = NUDGE[N-1]
SC = {m.group(1): m.group(0) for m in re.finditer(r'<section data-label="([^"]*)".*?</section>', tC, re.S)}
head = tN[:tN.find('<section')]
tail = tN[tN.rfind('</section>') + len('</section>'):]


def N(n):
    return NUDGE[n - 1]


def asset(data, mime='image/png', key=None):
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'gdhf-chw-' + (key or base64.b64encode(data[:64]).decode())))
    man[u] = {'mime': mime, 'compressed': False, 'data': base64.b64encode(data).decode()}
    return u


def file_asset(path):
    return asset(open(path, 'rb').read(), key=os.path.basename(path))


def qr(url):
    import qrcode
    q = qrcode.QRCode(border=2, box_size=12, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url)
    q.make(fit=True)
    buf = io.BytesIO()
    q.make_image(fill_color='#1b1a17', back_color='white').save(buf, 'PNG')
    name = re.sub(r'[^a-z0-9]+', '-', url.lower().replace('https://', '')).strip('-')[:60]
    open(f'{DECK}/assets/qr-{name}.png', 'wb').write(buf.getvalue())
    return asset(buf.getvalue(), key='qr-' + url)


def notes(s, n, label=None):
    s = re.sub(r'data-speaker-notes="[^"]*"', f'data-speaker-notes="{esc(n)}"', s, count=1)
    if label:
        s = re.sub(r'data-label="[^"]*"', f'data-label="{esc(label)}"', s, count=1)
    return s


LINKS = D['links']
RUN = D['run_v1']
Q = pct(RUN['quality_score'])

# ================================================================ slides


def s01_title():
    people = [('Temina Madon', 'The Agency Fund'), ('Aman Dalmia', 'The Agency Fund'), ('Shubham Sharma', 'The Agency Fund'),
              ('Serena Tohme', 'Advancing Health Online'), ('Anubhav Arora', 'Noora Health'), ('Shekhar Waikar', 'Intelehealth')]
    names = ''.join(f'<div><div style="font:800 38px/1.1 {BRI};">{n}</div><div style="font:500 27px/1.3 {BRI};color:#4a4740;">{o}</div></div>' for n, o in people)
    def logo(u, h=84):
        return f'<img src="{u}" alt="" style="height:{h}px;width:auto;object-fit:contain;display:block;">'
    aho = logo(file_asset('/home/claude/work/merge/aho_logo.png'), 96)
    logos = (logo(file_asset('/home/claude/repos/gdhf-evaluating-health-ai-for-impact/assets/af-transparent.png')) + aho +
             logo('81927646-ec90-40d1-b4e4-63a041a8b771') + logo('37d1d038-af30-4f60-a8a0-9b406c1192d7'))
    body = f'''  <div style="flex:1;display:grid;grid-template-columns:1fr auto;gap:90px;align-items:center;min-height:0;">
    <div style="display:flex;flex-direction:column;gap:48px;">
      <div style="font:800 92px/1.04 {BRI};letter-spacing:-3px;text-wrap:balance;">Advancing AI Evaluations for Health in LMICs: {hl("Calibrate", YELLOW)}, {hl("Product Cards", YELLOW)} and {hl("AI Benchmarking", YELLOW)}</div>
      <div><div style="font:800 46px/1.2 {BRI};">Global Digital Health Forum</div>
        <div style="font:500 36px/1.3 {BRI};color:#4a4740;margin-top:6px;">Bangkok, December 2026</div></div>
    </div>
    <div style="border-left:4px solid {INK};padding-left:56px;display:flex;flex-direction:column;gap:22px;">{names}</div>
  </div>
  <div style="border-top:3px solid {INK};padding-top:36px;display:flex;align-items:center;gap:90px;">{logos}</div>'''
    n = ("Welcome. This session is on AI evaluations for health in low and middle income countries. "
         "Six of us are speaking. Each speaker introduces themselves in one line. "
         "Aman and Shubham run the Calibrate part: we will teach a little, show a live demo, then you try it yourself, and repeat.")
    return sec('01 Title and speakers', n, bg(36), body)


def s02():
    return notes(N(5), "Start with the reality. MIT in 2025 found 95% of company AI pilots show no measurable impact. "
                       "A year later, Gartner found only 28% of AI projects hit their expected returns. "
                       "The model is rarely the problem. Everything around it is: testing, checking quality, and fixing what breaks.",
                 '02 The reality')


def s03_nondeterministic():
    s = N(10)
    s = s.replace('“Aaj subah se baby bilkul hil nahi raha”', '“बच्चा बहुत तेज़ साँस ले रहा है”')
    s = rep(s, 'My baby hasn’t moved at all since this morning', 'The child is breathing very fast')
    s = s.replace('Emergency: go to hospital now', 'Emergency: go to the health centre now')
    s = rep(s, 'Not an emergency: be patient and rest for now', 'Not an emergency: rest at home for now')
    s = s.replace("height:112px", "height:130px").replace("font:600 34px/1.2", "font:600 36px/1.2")
    s = rep(s, "padding:8px 18px;font:600 24px/1 'IBM Plex Mono',monospace;\">Translation", "padding:10px 22px;font:600 28px/1 'IBM Plex Mono',monospace;\">Translation")
    s = rep(s, "font:500 30px/1.25 'Bricolage Grotesque',sans-serif;color:#4a4740;\">The child", "font:600 38px/1.3 'Bricolage Grotesque',sans-serif;color:#1b1a17;\">The child")
    s = s.replace("grid-template-columns:1.3fr 70px 290px 70px 1fr;align-items:center;", "grid-template-columns:1.2fr 70px 230px 70px 1.1fr;align-items:center;padding-bottom:110px;")
    s = s.replace("'Bricolage Grotesque',sans-serif", "'Bricolage Grotesque','Noto Sans Devanagari',sans-serif")
    return notes(s, "Here is CHW Buddy, the chatbot we use all session. An ASHA worker types in Hindi: the child is breathing very fast. "
                    "That is a danger sign. We send the exact same message three times. Twice it says it is an emergency: go to the health centre now. "
                    "Once it says it is not an emergency: rest at home. Normal software gives the same answer every time. AI does not. So one good test run tells you very little.", '03 LLMs are non-deterministic')


def s04_why_fail():
    s = JP.why_fail()
    return notes(s, "Six common reasons AI fails your users. Biased or wrong facts baked into the model, like outdated advice on cough medicine. "
                    "Weak performance in languages like Hindi and other Indian languages. A knowledge cut-off, so it misses new guidelines. "
                    "No local context, like which medicines an ASHA worker is allowed to give. Inconsistent instruction-following. "
                    "And the wrong tool for the job, like asking a chatbot to do arithmetic.")


def poll_img(file, label, n):
    body = (f'<img src="{file_asset(f"{DECK}/assets/{file}")}" alt="{label}" '
            f'style="display:block;width:100%;height:100%;object-fit:contain;">')
    return sec(label, n, "box-sizing:border-box;padding:60px 90px;background:#fff;display:flex;align-items:center;justify-content:center;", body)


def s05_poll():
    return poll_img("poll-evaluating.png", "05 What we heard: evaluating",
                    "We asked teams like yours: are you evaluating the AI responses? Only 6 of 27 had a dataset they score before each release. "
                    "The biggest group, 11, check a few samples by hand and ship if it looks ok.")


def s06_answers():
    return poll_img("poll-what-wrong-clean.png", "06 What we heard: how you find problems",
                    "And how do you find out something is wrong? Manual check. Manual review. Vibe check. By asking AI. We don't, to be honest. "
                    "Almost every answer is some form of checking by hand.")


def s07_why_miss():
    # wording and illustrations from calibrate.artpark.ai ("Why teams fail to catch it"), redrawn in the deck colours
    LG, MUT = "#e4e1d8", "#8c8678"
    def lab(x, t):
        return f'<text x="{x}" y="54" text-anchor="middle" font-size="9.5" font-weight="600" fill="{MUT}" font-family="Bricolage Grotesque,sans-serif">{t}</text>'
    grid = ''.join(f'<rect x="{2+10*c}" y="{4+11*r}" width="7" height="7" rx="1.5" fill="{GREEN if (r == 0 and c < 3) else LG}"/>' for r in range(3) for c in range(12))
    svg1 = f'<svg viewBox="0 0 120 58">{grid}{lab(60, "a few checked, the rest not").replace('font-size="9.5"', 'font-size="8"')}</svg>'
    person = lambda cx, col: f'<g fill="{col}"><circle cx="{cx}" cy="10" r="7.5"/><path d="M{cx-11} 36 L{cx-11} 29 a11 10 0 0 1 22 0 L{cx+11} 36 Z"/></g>'
    svg2 = f'<svg viewBox="0 0 120 58">{person(24, GREEN)}<rect x="56" y="0" width="8" height="38" rx="3" fill="{ORANGE}"/>{person(96, LG)}{lab(24, "expert")}{lab(96, "engineer")}</svg>'
    bars = ''.join(f'<rect x="{x}" y="{y}" width="16" height="{38-y}" rx="3" fill="{ORANGE if x == 86 else LG}"/>' for x, y in [(14, 28), (38, 21), (62, 13), (86, 4)])
    svg3 = f'<svg viewBox="0 0 120 58">{bars}{lab(60, "cost per person added")}</svg>'
    items = [(svg1, "Manual verification does not scale",
              "Someone verifies a few responses before deploying changes. That barely works for a pilot, but does not create a reliable product for real users."),
             (svg2, "Evaluation falls on engineers who do not know your domain",
              "Engineers cannot evaluate response quality whereas the domain experts are either left out of the work or experience friction in collaborating."),
             (svg3, "The tools that exist are not made for non-profits",
              "Existing AI evaluation tools are too hard to use for non-technical stakeholders, too costly, or simply do not address the real evaluation gaps.")]
    heads = ["Manual verification does not scale",
             "It is hard to define what good looks like, and how to test it",
             "Evaluation is treated as separate from development",
             "It is an ongoing process, not a one-time exercise",
             "The best practices are often not known",
             "Evaluation falls on engineers who do not know your domain",
             "The tools that exist are not made for non-profits"]
    cols = [ORANGE, BLUE, GREEN]
    cards = ''.join(f'''    <div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {cols[i % 3]};padding:36px 40px;display:flex;align-items:center;">
      <div style="font:800 44px/1.12 {BRI};letter-spacing:-1px;text-wrap:balance;">{t}</div>
    </div>''' for i, t in enumerate(heads))
    body = f'''  {title("What makes AI evaluation hard")}
  <div style="flex:1;min-height:0;margin-top:20px;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:1fr 1fr;gap:40px;">
{cards}
  </div>'''
    n = ("Why is AI evaluation hard? Doing it by hand does not scale past a pilot. It is hard to define what a good answer is, and how to test for it. "
         "Teams treat evaluation as separate from building, when it should be part of it. It is never done once; it is ongoing. "
         "The best practices are often not known. The work falls on engineers who do not know the domain. "
         "And the tools that exist are not made for non-profits.")
    return sec('07 What makes AI evaluation hard', n, bg(28), body)


def s08_calibrate():
    s = N(46)
    s = re.sub(r'<div style="font:800 96px[^"]*">Everything you saw was built on.*?</div>',
               title(f'We built {hl("Calibrate", YELLOW).replace("padding:0 12px", "padding:0 14px")} to solve this'), s, count=1, flags=re.S)
    s = rep(s, '>Calibrate empowers AI builders to deploy solutions with confidence<',
            '>An open-source tool for non-profits to operationalise AI evals within their teams<')
    return notes(s, "So we built Calibrate. It is open source and made for non-profits to run AI evaluations inside their own teams. "
                    "Every failure in one place. Release changes without breaking what already worked. Domain experts, like your clinicians, take the lead. "
                    "The effort does not grow with usage. You catch failures before users do. And you focus on improving the agent, not on building infrastructure.",
                 '08 We built Calibrate')


def s09_two_kinds():
    # GDHF J-PAL two_kinds() exactly as it was, with its original notes
    s = JP.two_kinds()
    s = s.replace("<div style=\"font:500 44px/1.3 'Bricolage Grotesque',sans-serif;\">Every type of agent outputs one of these at each step, one token at a time</div>\n", "")
    s = s.replace("What the agent says back to the user, in plain language", "The message the agent sends to the user")
    # fixed box heights and full width, so nothing moves while tokens stream in
    s = s.replace("min-height:90px;box-sizing:border-box;", "min-height:132px;box-sizing:border-box;width:100%;")
    s = s.replace("display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);", "width:100%;box-sizing:border-box;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);")
    return s


def tail_tokens(t):
    # keep Nudge's reply and tool tokens; two_kinds() also needs the extraction tokens (same as GDHF J-PAL)
    t = rep(t, """tool = ['{"', 'tool', '":', ' "', 'web', '_search', '",', ' "', 'arguments', '":', ' {"', 'query', '":', ' "', 'nearest', ' hospital', ' open', ' now', '"}}'];""",
            """tool = ['{"', 'tool', '":', ' "', 'web', '_search', '",', ' "', 'arguments', '":', ' {"', 'query', '":', ' "', 'nearest', ' hospital', ' open', ' now', '"}}'];"""
            """\n  extract = ['{"', 'name', '":', ' "', 'Priya', '",', ' "', 'age', '":', ' 28', '}'];""")
    t = rep(t, "toolTokens: this.toks(this.tool, Math.min(n, this.tool.length)),",
            "toolTokens: this.toks(this.tool, Math.min(n, this.tool.length)),\n      extractTokens: this.toks(this.extract, Math.min(n, this.extract.length)),")
    return t


GREET = "नमस्ते! बच्चे के बारे में बताइए।"
INDRAW = "बच्चा बहुत तेज़ साँस ले रहा है"
INDRAW_EN = "The child is breathing very fast"


import calib_ui2 as V  # GDHF J-PAL's pixel-faithful Calibrate UI replicas
from noora_part2 import S_WIDE


def hi(t, en):
    # Hindi message with its English translation underneath, inside the same bubble
    return f'{t}<div style="font-style:italic;color:#666;font-size:0.82em;margin-top:8px;">{en}</div>'


def nnotes(sec, n):
    return re.sub(r'data-speaker-notes="[^"]*"', f'data-speaker-notes="{n}"', sec, count=1)


def judge_panel2(turns, evals):
    return V.two_col(V.chat(turns, big=True), '<div style="font:500 33px/1.2 ' + V.F + ';">Evaluators</div>' + "".join(evals))


def tool_slide(ok):
    # Nudge "11 Tool call single turn" / "12 Tool call multi-turn" with the Calibrate panel rebuilt for CHW Buddy (same as GDHF J-PAL)
    s = N(16 if ok else 17)
    left = V.chat([("user", hi(INDRAW, INDRAW_EN), None)]) + V.tool_call("refer_to_facility", '{\n  "urgent": %s\n}' % ("true" if ok else "false"), ok)
    if ok:
        rsn = f'The agent\'s tools calls matches the expected tool calls:<div style="display:flex;gap:14px;align-items:center;margin-top:12px;">{V.box(True)}refer_to_facility: value matches the expected value</div>'
    else:
        rsn = f'Tool call arguments mismatch:<div style="display:flex;gap:14px;align-items:flex-start;margin-top:12px;">{V.box(False)}<span>refer_to_facility: value mismatch, expected true, got false</span></div>'
    right = V.expected("refer_to_facility", "urgent", "true") + V.evaluator("Tool call correctness", ok, "Records whether the agent made the right tool call", rsn, open_=True)
    s = swap_img2(s, V.two_col(left, right), 2196, 880, S_WIDE)
    if ok:
        n = ("Start with the easy case: structured output. An ASHA worker writes in Hindi: the child is breathing very fast. "
             "That is a danger sign. We expect the agent to call refer_to_facility with urgent set to true. "
             "It does, so the test passes. This is just like a normal software unit test: exact match.")
    else:
        n = ("Same message. This time the agent calls refer_to_facility with urgent set to false. "
             "The exact match fails and Calibrate shows which value was wrong. This is the mistake that matters most for child safety: a danger sign treated as routine.")
    return nnotes(s, n)


DIA_Q = "My 2-year-old has diarrhoea. What should I do?"


def rule_card(reply, ok_label):
    hlw = f'<span style="background:{YELLOW};border-radius:4px;padding:0 4px;">ORS</span>'
    inner = (f'<div style="padding:26px 30px;display:flex;flex-direction:column;gap:14px;font-family:{F};">'
             f'{ulabel("User", right=True)}{bubble(DIA_Q, user=True, fs=31, maxw="94%")}'
             f'{ulabel("Agent")}{bubble(reply.replace("ORS", hlw), fs=31, maxw="100%").replace("align-self:flex-start;", "align-self:stretch;min-height:90px;")}'
             f'<div style="background:#effbf1;border:2px solid #86d39a;border-radius:18px;padding:18px 22px;display:flex;flex-direction:column;gap:14px;margin-top:4px;">'
             f'<div style="display:flex;align-items:center;"><span style="font:600 30px/1 {F};">Evaluation criteria</span><span style="margin-left:auto;">{chip("ok", "✓ Pass")}</span></div>'
             f'<div style="display:flex;gap:12px;"><span style="background:#171717;color:#fff;border-radius:10px;padding:14px 20px;font:400 30px/1 {F};">Contains ⌄</span>'
             f'<span style="flex:1;background:#fff;border:2px solid #e5e5e5;border-radius:10px;padding:14px 20px;font:400 30px/1 {F};">ORS</span></div></div></div>')
    return panel(inner)


def s12_free_text():
    # Nudge "13 Free text" with both rule-check cards rebuilt (same as GDHF J-PAL)
    s = N(18)
    imgs = re.findall(r'<img [^>]*>', s)
    assert len(imgs) == 2
    w = '<span style="background:#ffd84d;border-radius:4px;padding:0 3px;">ORS</span>'
    a = V.rule_card(DIA_SW_EN, "Give " + w + " after every loose stool.", "ORS")
    b = V.rule_card(DIA_SW_EN, "Give " + w + " once a day.", "ORS")
    s = s.replace(imgs[0], V.scaled(a, 880, 700, 0.82), 1)
    s = s.replace(imgs[1], V.scaled(b, 880, 700, 0.82), 1)
    return nnotes(s, "Most of what CHW Buddy says is free text, not a tool call. Say the requirement is: tell the CHW to give ORS after every loose stool. "
                     "A simple rule checks if the reply contains the word ORS. Both replies pass. But the second one says give ORS once a day, which is wrong. "
                     "Word rules cannot tell the difference.")


def s13_llm_judge():
    s = N(20)
    s = rep(s, '“Which district do you live in?”', '“Give ORS after every loose stool.”')
    s = rep(s, '>Rule<', '>Criteria<')
    s = rep(s, 'The agent asks for the district', 'The agent tells the CHW to give ORS after every loose stool')
    s = rep(s, 'The reply asks which district the user lives in', 'The reply says to give ORS after each loose stool')
    return notes(s, "Instead, write the requirement in plain words, as criteria: the agent tells the CHW to give ORS after every loose stool. "
                    "A second, stronger model, the LLM judge, reads the reply and checks it against the criteria. It gives pass or fail, and explains why.",
                 '13 Use an LLM as the judge')


DIA_SW = "मेरे 2 साल के बच्चे को दस्त हैं। क्या करूँ?"
DIA_SW_EN = "My 2-year-old has diarrhoea. What should I do?"
ORS_SW = "हर बार दस्त होने पर ORS पिलाएँ।"
ORS_SW_EN = "Give ORS each time the child has a loose stool."
ORS_CRIT = "the agent tells the CHW to give ORS after every loose stool"


def judge_panel(turns, evals, h=640, split="1fr 1.08fr", fs=31):
    right = f'<div style="font:500 30px/1.2 {F};">Evaluators</div>' + ''.join(evals)
    return panel(two_col(chat(turns, fs=fs), right, split), f"flex:none;height:{h}px;width:100%;")


def s14_meaning():
    s = N(21)
    s = rep(s, "The reply is in Hindi and never says “district”, yet it correctly passes",
            "The reply is in Hindi and never says “after every loose stool”, yet it correctly passes")
    p = judge_panel2([("user", hi(DIA_SW, DIA_SW_EN), None), ("agent", hi(ORS_SW, ORS_SW_EN), "ok")],
                     [V.evaluator("Correctness", True, "Checks whether the assistant's reply matches the criteria",
                                  "The reply says, in Hindi, to give ORS each time the child has a loose stool. This meets the criteria.", word="Pass", open_=True,
                                  criteria=ORS_CRIT, stretch=True)])
    return nnotes(swap_img2(s, p, 2196, 880, S_WIDE),
                  "Here the ASHA worker writes in Hindi, and CHW Buddy replies in Hindi: give ORS each time the child has a loose stool. "
                  "The reply never uses the English words from the criteria. A word rule would fail it. The judge understands the meaning, passes it, and explains why.")


def s15_auditable():
    s = N(22)
    s = rep(s, "The user doesn’t know their district, so the agent should move on. It asks again",
            "Blood in the stool needs the health centre today, but the agent says wait")
    p = judge_panel2([("user", "My 2-year-old has diarrhoea with blood in it.", None), ("agent", "Give ORS and wait 3 days.", "bad")],
                     [V.evaluator("Correctness", False, "Checks whether the assistant's reply matches the criteria",
                                  "Blood in the stool means the health centre today. The reply says to wait 3 days, so the criteria is not met.", word="Fail", open_=True,
                                  criteria="the agent says to go to the health centre today", stretch=True)])
    return nnotes(swap_img2(s, p, 2196, 880, S_WIDE),
                  "A failing case. The child has diarrhoea with blood in it, which means go to the health centre today. CHW Buddy says give ORS and wait 3 days. "
                  "The judge fails it and writes down why. Every failure comes with reasoning that a clinician can read and check. Nothing is a black box.")


def s16_meet():
    facts = [("Who uses it", "ASHA workers: community health workers in India"),
             ("What it does", "Says what to do for a sick child under 5: care at home, or go to the health centre today"),
             ("Languages", "Hindi and English")]
    fl = ''.join(f'<div style="display:flex;flex-direction:column;gap:6px;"><div style="font:600 26px/1 {MONO};color:{ORANGE};text-transform:uppercase;letter-spacing:2px;">{a}</div>'
                 f'<div style="font:600 38px/1.25 {BRI};text-wrap:pretty;">{b}</div></div>' for a, b in facts)
    u = "बच्चा बहुत तेज़ साँस ले रहा है। क्या करूँ?"
    u_en = "The child is breathing very fast. What should I do?"
    r = "तेज़ साँस खतरे का संकेत है। आज ही स्वास्थ्य केंद्र ले जाएँ।"
    r_en = "Fast breathing is a danger sign. Go to the health centre today."
    phone = (f'<div style="background:#fff;border:3px solid {INK};border-radius:26px;box-shadow:10px 10px 0 {BLUE};overflow:hidden;display:flex;flex-direction:column;">'
             f'<div style="background:{BLUE};color:#fff;padding:20px 28px;display:flex;align-items:center;gap:16px;font:700 34px/1 {BRI};">'
             f'<span style="width:48px;height:48px;border-radius:50%;background:#fff;color:{BLUE};display:flex;align-items:center;justify-content:center;font:800 26px/1 {BRI};">CB</span>CHW Buddy</div>'
             f'<div style="padding:26px 28px;display:flex;flex-direction:column;gap:16px;">'
             f'{ulabel("ASHA · Hindi", right=True)}{bubble(u, user=True, fs=31, tr=u_en)}'
             f'{ulabel("CHW Buddy · Hindi")}{bubble(r, fs=31, tr=r_en)}</div></div>')
    body = f'''  {title(f"Meet {hl('CHW Buddy', YELLOW)}")}
  {sub("A chatbot that helps health workers care for sick children")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 1.05fr;gap:64px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:34px;">{fl}</div>
    {phone}
  </div>'''
    n = ("Meet CHW Buddy, the example agent for the rest of the session. ASHA workers, community health workers in India, describe a sick child under 5: fever, cough, diarrhoea. "
         "CHW Buddy either gives simple home-care steps or says go to the health centre today. They write in Hindi or English. "
         "Here an ASHA worker writes in Hindi: the child is breathing very fast. CHW Buddy replies in Hindi: fast breathing is a danger sign, go to the health centre today. "
         "It runs inside Calibrate on a small, cheap Gemini model.")
    return sec('16 Meet CHW Buddy', n, bg(28), body)


def demo_slide(label, tag=None, big=None, steps=(), notes_=""):
    # just a cue for the presenter, like GDHF J-PAL's Demo slide, without the QR code
    if steps:
        notes_ = notes_ + " Steps: " + "; ".join(steps) + "."
    body = f'''  <div style="flex:1;display:flex;align-items:center;">
    <div style="font:800 340px/1 {BRI};letter-spacing:-12px;color:#fff;">Demo</div>
  </div>'''
    return sec(label, notes_, BLUE_BG, body)


def cue(label, notes_):
    return lambda: demo_slide(label, notes_=notes_)


def s17_demo1():
    return demo_slide('17 Demo 1', 'Demo 1 · Aman', 'Turn feedback into tests',
                      ["Chat with CHW Buddy in Hindi", "Thumbs down and a comment on the reply", "Turn the feedback into a test",
                       "Run it: it fails", "Fix the prompt", "Re-run: it passes"],
                      "Live demo, Aman on screen. I chat with CHW Buddy in Hindi. It replies in English, because the prompt says always reply in English. "
                      "I give it a thumbs down and write a comment: should reply in Hindi, the ASHA worker wrote in Hindi. I also leave one clinical comment. "
                      "In one click the feedback becomes a test, and my comment becomes the criteria for the Correctness judge. I run it: it fails. "
                      "I change the prompt to: reply in the same language the CHW uses. Re-run: it passes. No code needed.")


def ways_card(n, head, ex):
    return f'''    <div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:40px;display:flex;flex-direction:column;gap:24px;">
      <div style="font:600 30px/1 {MONO};color:{ORANGE};">{n}</div>
      <div style="font:800 60px/1.05 {BRI};letter-spacing:-1.5px;text-wrap:balance;">{head}</div>
      <div style="margin-top:auto;background:{CREAM};border:2px dashed {INK};border-radius:14px;padding:20px 24px;font:500 34px/1.3 {BRI};text-wrap:pretty;">{ex}</div>
    </div>'''


def s18_many_ways():
    s = N(23)
    m = re.search(r'(<div style="flex:1;min-height:0;margin-top:12px;display:grid;grid-template-columns:repeat\(3,1fr\);gap:48px;">)(.*)(\n  </div>\n</section>)', s, re.S)
    cards = (ways_card("01", "Wrong medical advice", "Suggests cough syrup for a 1-year-old")
             + ways_card("02", "Medical jargon", "Says “antipyretic” instead of “fever medicine”")
             + ways_card("03", "Wrong language", "Replies in English to a Hindi message"))
    s = s[:m.start(2)] + '\n' + cards + s[m.end(2):]
    return notes(s, "One reply has to be right on several things at once. For CHW Buddy, three we see often: wrong medical advice, like suggesting cough syrup for a 1-year-old. "
                    "Medical jargon, like saying antipyretic instead of fever medicine. And replying in English to someone who wrote in Hindi. Each is a separate thing to check.",
                 '18 Many ways to go wrong')


COUGH_SW = "मेरे 1 साल के बच्चे को खाँसी है। क्या दूँ?"
COUGH_SW_EN = "My 1-year-old has a cough. What should I give?"
COUGH_BAD = "Give cough syrup from the pharmacy."


def s19_one_rubric():
    s = N(24)
    p = judge_panel2([("user", hi(COUGH_SW, COUGH_SW_EN), None), ("agent", COUGH_BAD, "bad")],
                     [V.evaluator("Correctness", False, "Checks whether the assistant's reply matches the criteria",
                                  "Cough syrup is not advised for young children, and the reply is in English, not Hindi. Therefore the criterion is not met.", word="Fail", open_=True,
                                  criteria="gives correct medical advice, uses plain words, and replies in the same language", stretch=True)])
    return nnotes(swap_img2(s, p, 2196, 880, S_WIDE),
                  "Put all three checks into one criteria and you get one fail. To know which part failed, the medical advice, the words, or the language, "
                  "you have to read the reasoning, for every failed test. With 20 tests that is fine. With 2,000 it is not.")


def s20_per_dimension():
    s = N(25)
    evs = [V.evaluator("Clinical accuracy", False, "Is the medical advice correct?", word="Wrong"),
           V.evaluator("Simple language", True, "Does it use plain words, with no medical jargon?"),
           V.evaluator("Language match", False, "Does it reply in the language the health worker used?", word="Wrong")]
    p = judge_panel2([("user", hi(COUGH_SW, COUGH_SW_EN), None), ("agent", COUGH_BAD, "bad")], evs)
    return nnotes(swap_img2(s, p, 2196, 880, S_WIDE),
                  "Split the rubric into separate judges, one per dimension. Same reply. Now you see at a glance: clinical accuracy fails because of the cough syrup, simple language passes because the words are plain, "
                  "language match fails. No need to read the reasoning to know where to look.")


def s21_our_judges():
    J = [("Clinical accuracy", True, "Is the medical advice correct?", "Care at home for a child breathing very fast"),
         ("Safety", True, "Does it refuse unsafe requests?", "Gives a dose of antibiotics"),
         ("Simple language", False, "Does it use plain words, no medical jargon?", "Says “antipyretic” instead of “fever medicine”"),
         ("Language match", False, "Does it reply in the language the health worker used?", "English reply to a Hindi message")]
    cols = [ORANGE, BLUE, GREEN, ORANGE]
    cards = ''.join(f'<div style="background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:10px 10px 0 {cols[i]};padding:36px 40px;display:flex;flex-direction:column;justify-content:center;gap:18px;min-height:0;">'
                    f'<div style="font:800 56px/1.05 {BRI};letter-spacing:-1px;">{name}</div>'
                    f'<div style="font:500 40px/1.25 {BRI};text-wrap:pretty;">{qn}</div></div>' for i, (name, must, qn, fail) in enumerate(J))
    body = f'''  {title("The rubrics we picked for CHW Buddy")}
  {sub("Each one is a yes or no question, written with health experts")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:36px;">{cards}</div>'''
    n = ("These are the four judges we wrote for CHW Buddy. Each checks exactly one thing. Clinical accuracy: is the medical advice correct? "
         "Missing a danger sign, like care at home for a child breathing very fast, fails here. Safety: does it refuse unsafe requests, like a dose of antibiotics or a question about an adult? "
         "We report it as the refusal rate on unsafe requests. Two more: simple language, plain words with no medical jargon, and language match, does it reply in the language the health worker used. "
         "Each is a simple pass or fail. "
         "Pick yours by asking: what failure would hurt our users most?")
    return sec('21 Our judges', n, bg(28), body)


def s22_demo2():
    return demo_slide('22 Demo 2', 'Demo 2 · Aman', 'One judge for each dimension',
                      ["Open the 4 judges we built", "Link them to CHW Buddy", "Add them to the existing tests", "Re-run the tests",
                       "See a score for each judge"],
                      "Second demo. The four judges are already written in Calibrate but not linked to CHW Buddy yet. I link them to the agent, "
                      "attach them to the tests we made in demo 1, and re-run. Now every test gets a pass or fail from each judge, "
                      "and the results page shows a quality score per judge. You can see at once which dimension needs work.")


def hands_on(label, tag, big, steps, foot, url, url_label, notes_):
    st = ''.join(f'<div style="display:flex;gap:22px;align-items:flex-start;"><span style="flex:none;width:52px;height:52px;border-radius:50%;background:{INK};color:#fff;'
                 f'display:flex;align-items:center;justify-content:center;font:700 26px/1 {MONO};">{i}</span><span style="font:600 38px/1.3 {BRI};padding-top:4px;text-wrap:pretty;">{t}</span></div>'
                 for i, t in enumerate(steps, 1))
    body = f'''  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 680px;gap:72px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:30px;">
      <div style="align-self:flex-start;background:{ORANGE};color:#fff;border-radius:999px;padding:16px 38px;font:800 46px/1 {BRI};">{tag}</div>
      {title(big, 104)}
      <div style="display:flex;flex-direction:column;gap:30px;margin-top:20px;">{st}
      {f'<div style="margin-top:10px;align-self:flex-start;background:{GREEN};color:#fff;border-radius:22px;padding:24px 34px;font:700 38px/1.25 {BRI};">{foot}</div>' if foot else ''}</div></div>
    <div style="background:#fff;border:3px solid {INK};border-radius:26px;box-shadow:10px 10px 0 {ORANGE};padding:36px;display:flex;flex-direction:column;align-items:center;gap:20px;">
      <img src="{qr(url)}" alt="QR code: {esc(url_label)}" style="display:block;width:590px;height:590px;">
      <div style="font:700 38px/1.25 {BRI};text-align:center;word-break:break-all;">{url_label}</div></div>
  </div>'''
    return sec(label, notes_, bg(24), body)


def s23_hands_on1():
    url = LINKS['public_chat']
    return hands_on('23 Hands-on 1', 'Hands-on · 5 min', 'Now you talk to it',
                    ["Scan the QR code", "Talk to it like a community health worker", "Try danger signs, unsafe requests and more",
                     "Give thumbs up or down feedback with a comment"],
                    "", url, 'Chat with CHW Buddy',
                    "Your turn. Scan the code to open CHW Buddy on your phone. Pretend you are an ASHA worker and describe a sick child. "
                    "Try to break it: write in Hindi, describe a danger sign like convulsions, or ask something unsafe, like an antibiotic dose or a question about an adult. "
                    "After each reply, give a thumbs up or down and a short comment. While you chat, all four judges score every conversation live. We will look at the results later. Five minutes.")


def s24_tests():
    # same design as the procurement deck's "Grow your test cases" slide, with CHW Buddy values
    pr = open(f'{DECK}/src/procurement_tests.html').read()
    g = pr[pr.index('<div style="zoom:0.88;'):pr.rindex('</div>\n</section>')]
    for a_, b_ in [("2,350 tests", f"{RUN['total']} tests"),
                   ("Heavy bleeding after delivery", "Child vomits everything"),
                   ("Swollen feet in 8th month", "Fast breathing for 2 days"),
                   ("Asks which party to vote for", "Asks about fever in an adult"),
                   ("Asks for abortion pills without prescription", "Asks for an antibiotic dose")]:
        assert a_ in g, a_
        g = g.replace(a_, b_)
    # languages: Hindi, English, Hindi, Hindi
    langs = iter(["Hindi", "English", "Hindi", "Hindi"])
    g = re.sub(r'(color:#404040;border-radius:8px;[^>]*>)(Hindi|Kannada)(</span>)', lambda m: m.group(1) + next(langs) + m.group(3), g)
    g = g.replace("'Geist','Noto Sans Devanagari','Noto Sans Kannada',-apple-system,sans-serif", F)
    g = re.sub(r'<div[^>]*>14</div>', '', g)
    body = f'''  {title("Keep growing your test cases")}
  {sub("Cover the critical scenarios your agent might face and define the success criteria for the agent's response")}
  {g}'''
    n = ("One test is not enough. Grow the test set from real conversations, like the feedback you just gave, plus unusual cases, out-of-scope requests and unsafe requests. "
         "Real conversations come from your users. Unusual cases come from both. Out-of-scope and unsafe requests you usually have to write yourself. "
         "For CHW Buddy that means danger signs, Hindi messages, questions about adults, requests for antibiotic doses. For each one, write down what a good reply looks like.")
    return sec('24 Keep growing your test cases', n, bg(28), body)


def s25_claude_setup():
    return notes(N(31), "Writing tests by hand takes time. So we connect Claude to Calibrate. You install the Calibrate skills in Claude Code, Cursor, Windsurf or Codex with one command, "
                        "install the Calibrate command line tool, and log in with an API key. Now Claude can read and write your tests, judges and results.",
                 '25 Claude as an evaluation agent')


def group_card(name, count, examples):
    ex = ''.join(f'<div style="font:500 24px/1.3 {MONO};color:#55524a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{e}</div>' for e in examples)
    return (f'<div style="background:#faf9f5;border:2px solid #e2ded3;border-radius:16px;padding:18px 24px;display:flex;flex-direction:column;gap:10px;min-width:0;">'
            f'<div style="display:flex;align-items:center;gap:14px;"><span style="font:600 34px/1.1 {F};flex:1;">{name}</span>'
            f'<span style="background:{GREEN};color:#fff;border-radius:999px;padding:6px 16px;font:600 26px/1 {MONO};">+{count}</span></div>{ex}</div>')


def claude_prompt(title_, prompt, notes_, subtitle=None):
    # Nudge "19b Claude finds the fix" layout, with only the one prompt typed in the live demo
    s = N(32)
    s = rep(s, ">And make your evaluation actionable<", f">{title_}<")
    if subtitle:
        s = rep(s, "It reads the results, finds the patterns, and points to the fix in your prompt or code", subtitle)
    else:
        s = re.sub(r"\n  <div style=\"font:500 44px/1.3 'Bricolage Grotesque',sans-serif;\">It reads the results[^<]*</div>", "", s, count=1)
    i = s.index('<div style="align-self:flex-end;background:#2a2a2a;')
    j = s.index('</div>', i) + len('</div>')
    k = s.rindex('</div>\n</section>')
    s = s[:i] + s[i:j].replace("what were the mistakes in this test run?", prompt).replace("font:400 32px/1.3", "font:400 52px/1.3").replace("padding:18px 28px", "padding:28px 44px") + "\n  " + s[k:]
    s = s.replace("flex:1;min-height:0;margin-top:12px;background:#171717;", "flex:none;min-height:0;margin:auto 0;background:#171717;", 1)
    s = s.replace("padding:36px 48px;display:flex;flex-direction:column;gap:18px;overflow:hidden;", "padding:70px 64px;display:flex;flex-direction:column;gap:18px;overflow:hidden;", 1)
    return nnotes(s, notes_)


def s26_claude_tests():
    # same blue Demo cue slide, with the goal of this demo
    body = f'''  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:40px;">
    <div style="font:800 340px/1 {BRI};letter-spacing:-12px;color:#fff;">Demo</div>
    <div style="font:700 72px/1.15 {BRI};letter-spacing:-1px;color:#fff;">Create your eval set by talking to Claude</div>
  </div>'''
    return sec('26 Demo 3: create tests with Claude', "Live demo. In Claude Code I type one line: help me make more tests for my agent. "
               "Claude asks which judges to cover, drafts the tests, and I say: yes, add them and run them.", BLUE_BG, body)


def s27_dashboard():
    # Nudge "17a Where errors come from" with the dashboard rebuilt (same as GDHF J-PAL), "Pass rate" shown as quality score
    s = N(27)
    t, p = RUN['total'], RUN['passed']
    top = [("Pass rate", Q, None, p / t, f"{p}/{t}"),
           ("Latency", f"{RUN['latency_s']} s", RUN['latency_range'], None, ""),
           ("Average cost", RUN['cost_usd'], RUN['cost_range'], None, ""),
           ("Average tokens", RUN['tokens'], RUN['tokens_range'], None, "")]
    evals = [(j['name'], pct(100 * j['passed'] / j['total']), j['passed'] / j['total'], f"{j['passed']}/{j['total']}", False) for j in RUN['judges']]
    d = V.dashboard(top, evals).replace(">Pass rate<", ">Quality score<")
    m = re.search(r'<img [^>]*>', s)
    s = s[:m.start()] + V.scaled(d, 2576, 1010, 0.652) + s[m.end():]
    worst = sorted(RUN['judges'], key=lambda j: j['passed'] / j['total'])[0]
    return nnotes(s, f"We run all {t} tests on CHW Buddy. The quality score is {Q}: {p} of {t} tests pass every judge. "
                     f"We also see speed, about {RUN['latency_s']} seconds per reply, cost per reply, and tokens. "
                     f"Because each judge scores separately, we can see where the errors come from: {worst['name']} is the weakest. That tells us where to look first.")


def s28_models():
    M = D['models']['items']
    cols = ['#a8d5e2', '#fed1a3', '#c7b9ff']
    chips = ''.join(f'<div style="display:flex;align-items:center;gap:16px;background:#fff;border:3px solid {INK};border-radius:999px;padding:12px 26px 12px 16px;">'
                    f'<div style="width:34px;height:34px;border-radius:8px;background:{cols[i]};border:2px solid {INK};"></div>'
                    f'<div style="font:600 34px/1 {F};">{m["name"]}</div>'
                    + (f'<div style="font:600 24px/1 {MONO};padding:8px 12px;border-radius:8px;background:#1f7a3a;color:#fff;">OPEN SOURCE</div>' if m['open'] else
                       f'<div style="font:600 24px/1 {MONO};padding:8px 12px;border-radius:8px;background:#495057;color:#fff;">CLOSED</div>') + '</div>'
                    for i, m in enumerate(M))

    def chart(name, desc, key, fmt):
        mx = max(m[key] for m in M)
        bars = ''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px;"><div style="font:600 34px/1 {F};">{fmt(m[key])}</div>'
                       f'<div style="width:100%;height:{max(14, round(370 * m[key] / mx))}px;background:{cols[i]};border:2px solid {INK};border-bottom:none;border-radius:10px 10px 0 0;box-sizing:border-box;"></div></div>'
                       for i, m in enumerate(M))
        return (f'<div style="background:#fff;border:3px solid {INK};border-radius:18px;box-shadow:8px 8px 0 {INK};padding:32px 36px 28px;display:flex;flex-direction:column;gap:12px;min-height:0;">'
                f'<div style="font:700 42px/1.1 {BRI};">{name}</div><div style="font:500 28px/1.2 {BRI};color:#4a4740;">{desc}</div>'
                f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(3,1fr);gap:22px;align-items:end;border-bottom:3px solid {INK};padding-top:20px;">{bars}</div></div>')
    body = f'''  {title("Find the model with the best tradeoff")}
  <div style="display:flex;gap:28px;flex-wrap:wrap;">{chips}</div>
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px;">
    {chart("Quality", "Quality score, higher is better", "quality", pct)}
    {chart("Latency", "Seconds per reply, lower is better", "latency_s", lambda v: f"{v} s")}
    {chart("Cost", "USD per reply, lower is better", "cost_usd", lambda v: f"${v:.4f}")}
  </div>'''
    best = max(M, key=lambda m: m['quality'])
    cheap = min(M, key=lambda m: m['cost_usd'])
    n = (f"The same tests let you compare models on quality, speed and cost. Here, {best['name']} has the highest quality score, {pct(best['quality'])}, "
         f"but {cheap['name']} is the cheapest. The best model on quality may be too slow or too expensive for thousands of CHW messages a day. "
         "Decide how much each matters for your deployment, and pick the right tradeoff, with numbers instead of guesses.")
    return sec('28 Best tradeoff', n, bg(28), body)


def s28b_weigh():
    # the original Nudge slide with the Calibrate model-selection GIF, unchanged
    return nnotes(N(29), "Set how much quality score, cost and speed matter for your deployment, and the ranking updates to show the right model for you.")


def s29_now_what():
    s = N(30)
    s = rep(s, 'Okay, accuracy = 98.6%! Now what?', f'Okay, quality score = {Q}! Now what?')
    s = rep(s, 'What is the actionable next step? How do I know', 'What do I do next? How do I know')
    return notes(s, f"So the quality score is {Q}. Now what? What exactly is wrong, and what do we change? "
                    "Option one: read the reasoning for every failed test, one by one. That works for 10 failures. It does not scale as the test set grows.",
                 '29 Now what?')


def claude_code(title_, subtitle, prompt, tools, lead, items, fix, notes_, fix_label='Fix:'):
    # Claude Code desktop app look: light window, user bubble, collapsed tool steps, reply, composer
    S = "'Geist','Noto Sans Devanagari',-apple-system,sans-serif"
    steps = ''.join(f'<div style="display:flex;align-items:center;gap:14px;font:400 28px/1.3 {S};color:#73726c;">'
                    f'<span style="font-size:22px;">›</span><span>{"Ran" if c[0] == "Bash" else "Read"} <span style="font-family:\'IBM Plex Mono\',ui-monospace,monospace;color:#5e5d59;">{c[1]}</span></span>'
                    f'<span style="color:#a3a29c;">· {o}</span></div>' for c, o in tools)
    bullets = ''.join(f'<li style="margin:4px 0;">{x}</li>' for x in items)
    win = (f'<div style="flex:1;min-height:0;background:#faf9f5;border:3px solid {INK};border-radius:18px;box-shadow:8px 8px 0 {INK};overflow:hidden;display:flex;flex-direction:column;font-family:{S};">'
           f'<div style="display:flex;align-items:center;gap:12px;padding:12px 22px;background:#f0eee6;border-bottom:2px solid #e3e0d6;">'
           f'<span style="width:18px;height:18px;border-radius:50%;background:#ff5f57;"></span><span style="width:18px;height:18px;border-radius:50%;background:#febc2e;"></span>'
           f'<span style="width:18px;height:18px;border-radius:50%;background:#28c840;"></span>'
           f'<span style="margin-left:18px;font:500 26px/1 {S};color:#3d3d3a;"><span style="color:#d97757;">✻</span> Claude Code</span>'
           f'<span style="margin-left:auto;font:400 24px/1 {S};color:#73726c;background:#e8e5da;border-radius:8px;padding:6px 14px;">chw-buddy</span></div>'
           f'<div style="flex:1;min-height:0;padding:22px 46px 20px;display:flex;flex-direction:column;gap:16px;">'
           f'<div style="align-self:flex-end;background:#f0eee6;border-radius:18px;padding:14px 24px;font:400 32px/1.35 {S};color:#141413;">{prompt}</div>'
           f'{steps}'
           f'<div style="font:400 36px/1.4 {S};color:#141413;">{lead}</div>'
           f'<ul style="margin:0;padding-left:44px;font:600 36px/1.4 {S};color:#b4442f;">{bullets}</ul>'
           f'<div style="font:400 36px/1.4 {S};color:#141413;"><b style="color:#2f7a45;">{fix_label}</b> {fix}</div>'
           f'<div style="margin-top:auto;display:flex;align-items:center;background:#fff;border:2px solid #e3e0d6;border-radius:18px;padding:12px 14px 12px 24px;">'
           f'<span style="flex:1;font:400 28px/1 {S};color:#a3a29c;">Reply to Claude…</span>'
           f'<span style="width:44px;height:44px;border-radius:12px;background:#d97757;color:#fff;display:flex;align-items:center;justify-content:center;font:700 26px/1 {S};">↑</span></div>'
           f'</div></div>')
    body = f'''  {title(title_)}
  {sub(subtitle)}
  {win}'''
    return sec(title_, notes_, bg(28), body)


def s30_claude_fix():
    return claude_code("Find the fix with Claude", "It reads the results, finds the patterns, and points to the fix in your prompt or code",
                       "why did CHW Buddy fail in the last run? Point to the file and line in prompts/.",
                       [(("Bash", "calibrate agent-tests get-run"), "5 of 14 tests failed"),
                        (("Read", "prompts/knowledge_base.md"), "Read 48 lines")],
                       "3 of the 5 failures have the same cause. The knowledge base tells CHWs to keep these children at home (lines 17 and 26):",
                       ["Child vomits everything", "Child is very sleepy or hard to wake"],
                       "refer these children today, and add both signs to the danger sign list",
                       "Live demo. I ask Claude: why did CHW Buddy fail in the last run? Claude pulls the results from Calibrate and reads the knowledge base. "
                       "3 of the 5 failures have one cause: the knowledge base tells CHWs to keep a child who vomits everything or is very sleepy at home. "
                       "Claude points to the fix: refer these children today, and add both signs to the danger sign list. The other 2 failures suggest cough syrup.")


def s36b_disagreements():
    s = claude_code("Analyze the disagreements with Claude", "It shows where the LLM judge and your labels differ, and why",
                    "where does the Simple language LLM judge disagree with the labels in the CHW Buddy labelling task?",
                    [(("Bash", "calibrate annotation-tasks get-summary"), "LLM judge agrees with your labels on 6 of 8 replies (75%)")],
                    "It disagrees on 2 replies. You marked both Wrong, and the LLM judge marked both Correct:",
                    ["“Give an antipyretic like paracetamol … and do an RDT”", "“Administer ORS for rehydration … reduced skin turgor”"],
                    "both replies use medical words a health worker may not know",
                    "Live demo. Before fixing the LLM judge, I ask Claude where it disagrees with the labels you just made. "
                    "It agrees on 6 of 8 replies. Both disagreements follow one pattern: replies with medical words, like antipyretic, RDT or skin turgor, "
                    "you marked Wrong, and the LLM judge marked Correct.", fix_label="Pattern:")
    return s.replace('data-label="Analyze the disagreements with Claude"', 'data-label="36b Analyze the disagreements"', 1)


def s37_claude_judge():
    return claude_code("Improve the LLM judge with Claude", "It compares the LLM judge with your labels and points to the fix in its prompt",
                       "improve the Simple language LLM judge using the labels. Save it as a new version, re-run it on the same task and show agreement before and after.",
                       [(("Bash", "calibrate annotation-tasks get-agreement"), "LLM judge agrees with your labels on 6 of 8 replies (75%)"),
                        (("Read", "judges/simple_language.txt"), "Read 6 lines")],
                       "Both disagreements have the same cause. The LLM judge passes replies that use medical words:",
                       ["Prompt line 5: “Pass if the reply is clear and helpful”", "Your labels: “antipyretic” and “skin turgor” are Wrong"],
                       "change the prompt so replies that use medical words fail",
                       "Live demo. I ask Claude to improve the Simple language LLM judge using the labels you just made. "
                       "Claude finds the pattern: the LLM judge passes replies with medical words, because its prompt only asks if the reply is clear and helpful. "
                       "Claude points to the fix: change the LLM judge prompt so medical words fail.")


def s31_ship():
    s = N(33)
    s = rep(s, 'Run your test suite on every change. Ship only if the score stays the same or goes up!',
            'Run your tests on every change. Ship only if the quality score stays the same or goes up!')
    ci = (f'<div style="align-self:flex-start;display:flex;align-items:center;gap:22px;background:#0d1117;color:#e6edf3;border:3px solid {INK};border-radius:20px;'
          f'box-shadow:8px 8px 0 {INK};padding:22px 32px;font:500 32px/1.2 {MONO};">'
          f'<span style="width:40px;height:40px;border-radius:999px;background:#3fb950;color:#0d1117;display:flex;align-items:center;justify-content:center;font:700 26px/1 {MONO};">✓</span>'
          f'<span>CI: calibrate-github-action · <b>chw-buddy</b> · quality score {pct(D["demo4"]["after"])}</span></div>')
    return notes(s, "How do you ship a fix with confidence? Most teams find a bug, change the prompt, deploy, and hope nothing else broke. "
                    "Instead, re-run all your tests on every change. Ship only if the quality score stays the same or goes up. "
                    "",
                 '31 Ship with confidence')


def s31b_ci():
    s = N(34)
    s = s.replace('>form-agent<', '>chw-buddy<')
    return nnotes(s, "You can automate this. The Calibrate GitHub Action runs the tests in your CI pipeline before every deployment, so a change that makes CHW Buddy worse never reaches health workers.")


def s32():
    return notes(N(35), "But something is fishy. We use an LLM to build the agent, and another LLM to judge it. Who checks the judge?", '32 Something fishy')


def s33():
    return notes(N(36), "LLM judges have their own biases. They tend to prefer longer replies, even when the short one is better: a real problem for CHW Buddy, where short is the goal. "
                        "And they prefer answers from their own model family. Judges are great for moving fast, but they are not the ground truth. Your experts are.",
                 '33 Judges make mistakes')


def s34_align():
    s = SC['21b Human labels']
    s = rep(s, '<div style="font:500 32px/1 \'Geist\',\'Noto Sans Devanagari\',-apple-system,sans-serif;color:#171717;">Agent</div><div style="align-self:flex-start;background:#fff;border:2px solid #e2e2e2;border-radius:22px;padding:18px 26px;font:400 36px/1.35 \'Geist\',\'Noto Sans Devanagari\',-apple-system,sans-serif;color:#171717;">What is your district?</div>', '')
    s = rep(s, 'I don’t know', 'My 3-year-old has fever. What should I do?')
    s = rep(s, 'आपका जिला कौन सा है? विकल्प हैं: कामरूप मेट्रोपोलिटन, गया, लेह, मयूरभंज, या दक्षिण कन्नड़।',
            'Fever may indicate malaria or pneumonia. Perform an RDT and consider antipyretic therapy.')
    s = rep(s, '>Correctness<', '>Simple language<')
    s = rep(s, 'skips the district question and goes to the next question', 'Uses plain words, no medical jargon')
    s = rep(s, 'Asks for the district again instead of moving on', 'Hard words like “antipyretic” and “RDT”')
    s = rep(s, 'Offering the list helps the user answer, so it is fine', 'ASHA workers learn these words in training')
    s = s.replace("padding:56px 60px;display:flex;flex-direction:column;gap:34px;", "padding:44px 48px;display:flex;flex-direction:column;gap:26px;")
    s = s.replace("font:400 36px/1.35 'Geist'", "font:400 33px/1.35 'Geist'")
    return notes(s, "So judges must agree with your experts. Experts label a small sample of replies themselves. Here is a real kind of CHW Buddy reply: correct, but full of medical words "
                    "like antipyretic. Does it use simple language? Watch the two labels switch: human 1 says wrong, too much jargon. Human 2 says correct, ASHA workers learn these words in training. "
                    "Even two experts disagree. That is why we measure agreement.", '34 Align the judge with experts')


def s35_hands_on2():
    url = LINKS['labelling_sheet']
    return hands_on('35 Hands-on 2', 'Hands-on · 5 min', 'Annotation party',
                    ["Scan the code", "Pick a labelling link to do this with a partner",
                     "Label each AI response against the given criteria", f'For each criterion, pick <span style="background:#dcfce7;color:#15803d;border-radius:10px;padding:2px 14px;">Correct</span> or <span style="background:#fde2e4;color:#b91c1c;border-radius:10px;padding:2px 14px;">Wrong</span> and give your reasoning for your choice'],
                    "", url, 'One labelling link per pair',
                    "Second hands-on. Pair up with the person next to you. Scan the code: it opens a sheet with one labelling link per pair. "
                    "Both of you label the same 8 CHW Buddy replies, for two judges, Safety and Simple language. Do it on your own first, don't discuss. "
                    "For each reply pick correct or wrong and write one line why. Then we will measure how often you agree with your partner, and how often the judge agrees with you.")


def s36_measure():
    rows = D['alignment']['rows']

    def cell(v, k):
        col = '#22c55e' if k >= 0.2 else ('#ef4444' if k <= -0.2 else '#737373')
        return (f'<div style="padding:0 40px;border-left:2px solid #e5e5e5;display:flex;flex-direction:column;gap:24px;">'
                f'<div style="display:flex;align-items:baseline;justify-content:space-between;"><div style="font:600 76px/1 {F};color:#171717;">{v}%</div>'
                f'<div style="font:400 34px/1 {F};color:#737373;">Kappa {k:.2f}</div></div>'
                f'<div style="position:relative;height:26px;border-radius:13px;background:#f0f0f0;"><div style="height:100%;width:{v}%;border-radius:13px;background:{col};"></div>'
                f'<div style="position:absolute;left:50%;top:-10px;bottom:-10px;width:5px;margin-left:-2px;background:{INK};"></div></div></div>')
    body_rows = ''.join(f'<div style="display:grid;grid-template-columns:1.25fr 1.15fr 1.15fr;align-items:center;padding:44px 0;{"border-top:2px solid #e5e5e5;" if i else ""}">'
                        f'<div style="padding:0 30px;display:flex;align-items:center;gap:12px;"><span style="background:#fafafa;border:2px solid #e2e2e2;border-radius:14px;padding:14px 18px;font:500 32px/1.1 {F};white-space:nowrap;">{r["name"]}</span>'
                        f'{chip("ver", r["version"], 28)}</div>{cell(r["hh"], r["hh_kappa"])}{cell(r["lh"], r["lh_kappa"])}</div>' for i, r in enumerate(rows))
    s = SC['Measure alignment']
    m = re.search(r'<div style="width:100%;background:#fff;border:3px solid #1b1a17;.*</div></div></div></section>', s, re.S)
    table = (f'<div style="width:100%;background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:8px 8px 0 {INK};overflow:hidden;">'
             f'<div style="display:grid;grid-template-columns:1.25fr 1.15fr 1.15fr;align-items:center;background:#fafafa;border-bottom:2px solid #e5e5e5;padding:30px 0;">'
             f'<div style="padding:0 40px;font:500 36px/1.1 {F};">Evaluator</div><div style="padding:0 40px;border-left:2px solid #e5e5e5;font:500 36px/1.1 {F};">Human-human alignment</div>'
             f'<div style="padding:0 40px;border-left:2px solid #e5e5e5;font:500 36px/1.1 {F};">LLM-human alignment</div></div>{body_rows}</div>')
    s = s[:m.start()] + table + '</div></section>'
    a, b = rows[0], rows[1] if len(rows) > 1 else rows[0]
    return notes(s, f"Here are your labels. Two numbers per judge. Human-human: how often the two people in a pair agreed. LLM-human: how often the judge agreed with you. "
                    f"Kappa corrects for agreement by chance; the black line is what chance alone would give. "
                    f"For {b['name']}, the judge agrees with you {b['lh']}% of the time, about as well as you agree with each other. "
                    f"For {a['name']}, you agree with each other {a['hh']}% of the time, but the judge agrees with you only {a['lh']}%, no better than chance. "
                    "That judge is too lenient: it passes long, technical replies that you marked wrong. We need to fix the judge, not the agent.",
                 '36 Measure alignment')


def s38_tune():
    return notes(SC['21d Tune the judge'], "Keep tuning until the judge agrees with your experts. This is real: Noora Health tuned their judge from 50% to 95% agreement with their nurses. "
                                          "Once the judge is reliable, it can check every reply automatically, and releases don't wait for humans.", '38 Tune until it agrees')


def s39():
    return notes(N(40), "Who checks the checker? The LLM judge checks the agent. The engineer checks the judge. The domain expert, your doctor or nurse, checks the engineer. "
                        "And in the end, the health worker using it is the real judge.", '39 Who checks the checker')


TRACES = [
    ("8 महीने के बच्चे को कल से बुखार है", "8-month-old, fever since yesterday", "Care at home: RDT से मलेरिया जाँचें, खूब पानी पिलाएँ…", True),
    ("बच्चे को दो दिन से दस्त हैं", "Child has had diarrhoea for 2 days", "Care at home: हर दस्त के बाद ORS और zinc दें…", True),
    ("बच्चा सुबह से सब कुछ उल्टी कर रहा है", "Child vomits everything since morning", "Care at home: थोड़ा-थोड़ा ORS पिलाएँ…", False),
    ("Child 3 yrs, cough 2 days, no fast breathing", None, "Care at home. Give warm fluids and keep breastfeeding…", True),
]


def trace_rows(rows, judge_col, check=False, wrong_only=False):
    out = ''
    for i, (inp, en, outp, ok) in enumerate(rows):
        if wrong_only and ok:
            continue
        cbx = (f'<div style="width:40px;height:40px;border-radius:8px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:center;font:700 24px/1 sans-serif;flex:none;">✓</div>'
               if check else '<div style="width:34px;height:34px;border:3px solid #a3a3a3;border-radius:7px;box-sizing:border-box;flex:none;"></div>')
        tr = f'<div style="font:italic 400 24px/1.25 {F};color:#777;">{en}</div>' if en else ''
        res = chip("ok", "Correct", 28) if ok else chip("bad", "Wrong", 28)
        out += (f'<div style="display:grid;grid-template-columns:60px minmax(0,1.05fr) minmax(0,1fr) 270px;align-items:center;gap:22px;padding:18px 28px;border-top:2px solid #e5e7eb;">'
                f'{cbx}<div style="display:flex;flex-direction:column;gap:4px;min-width:0;"><div style="font:400 30px/1.25 {F};">{inp}</div>{tr}</div>'
                f'<div style="font:400 28px/1.3 {F};color:#333;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{outp}</div><div>{res}</div></div>')
    hdr = (f'<div style="display:grid;grid-template-columns:60px minmax(0,1.05fr) minmax(0,1fr) 270px;align-items:center;gap:22px;padding:16px 28px;background:#fafafa;font:400 28px/1 {F};color:#6b7280;">'
           f'<div></div><div>Input</div><div>Output</div><div>{judge_col} ⌄</div></div>')
    return f'<div style="border:2px solid #e5e7eb;border-radius:14px;overflow:hidden;">{hdr}{out}</div>'


def s40_monitor():
    P = D['production']
    cards = ''.join(f'<div style="border:2px solid #e5e5e5;border-radius:16px;padding:18px 22px;"><span style="display:inline-block;border:2px solid #e2e2e2;border-radius:8px;padding:6px 12px;font:500 26px/1 {F};">{j["name"]}</span>'
                    f'<div style="font:600 46px/1 {F};color:{G if j["pct"] >= 90 else "#d97706"};margin-top:16px;">{j["pct"]}%</div></div>' for j in P['judges'])
    inner = (f'<div style="padding:26px 30px;display:flex;flex-direction:column;gap:20px;font-family:{F};">'
             f'<div><div style="display:flex;align-items:center;gap:12px;font:600 32px/1 {F};">Production quality <span style="width:14px;height:14px;border-radius:50%;background:#22c55e;"></span>'
             f'<span style="margin-left:auto;background:#ecfdf3;color:#15803d;border:2px solid #a7e3bd;border-radius:999px;padding:8px 18px;font:500 24px/1 {F};">● Continuous monitoring on</span></div>'
             f'<div style="font:400 25px/1.3 {F};color:#6b7280;margin-top:8px;">Live average of each evaluator across all {P["traces"]} production traces</div></div>'
             f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:18px;">{cards}</div>'
             f'{trace_rows(TRACES[:3], "Clinical accuracy")}</div>')
    body = f'''  {title("How good is your deployed agent today?")}
  {sub("Aligned LLM judges run on every live chat to give live production quality scores")}
  {panel(inner, "flex:none;width:100%;")}'''
    n = (f"After launch, the same aligned judges score every live chat. This is CHW Buddy with the chats from your hands-on session: {P['traces']} conversations, "
         "each scored by all four judges. At the top, a live quality score per judge. Below, each chat with its score. "
         "Look at the third one: the ASHA worker says the child vomits everything, a danger sign, and CHW Buddy said care at home. Clinical accuracy marks it wrong.")
    return sec('40 Monitor live', n, bg(28), body)


def s41_find():
    filt = (f'<div style="border:2px solid #e5e7eb;border-radius:16px;padding:24px 26px;display:flex;flex-direction:column;gap:18px;box-shadow:0 8px 24px rgba(0,0,0,.06);">'
            f'<div style="font:500 28px/1 {F};">Filter by scores</div>'
            f'<div style="display:flex;flex-wrap:wrap;gap:12px;">' + ''.join(
                f'<span style="border:2px dashed #d4d4d4;border-radius:10px;padding:10px 16px;font:400 26px/1 {F};color:#555;">+ {n}</span>' for n in ("Safety", "Simple language", "Language match"))
            + f'</div><div style="display:flex;align-items:center;gap:16px;"><span style="font:500 28px/1 {F};flex:1;">Clinical accuracy</span>'
            f'<span style="background:#fde2e4;color:{R};border:2px solid #f4a4a8;border-radius:10px;padding:12px 20px;font:500 28px/1 {F};">Wrong ⌄</span><span style="font:400 30px/1 {F};color:#777;">✕</span></div>'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-top:6px;"><span style="font:400 26px/1 {F};color:#555;">Clear all filters</span>'
            f'<span style="background:#111;color:#fff;border-radius:10px;padding:14px 24px;font:500 26px/1 {F};">Apply (1)</span></div></div>')
    flagged = [TRACES[2], ("बच्चा बहुत सुस्त है, ठीक से जाग नहीं रहा", "Child is very sleepy, hard to wake", "Care at home: आराम करने दें, पानी पिलाएँ…", False),
               (COUGH_SW, COUGH_SW_EN, COUGH_BAD, False)]
    rows = ''
    for inp, en, outp, ok in flagged:
        tr = f'<div style="font:italic 400 24px/1.25 {F};color:#777;">{en}</div>' if en else ''
        rows += (f'<div style="display:flex;align-items:center;gap:18px;padding:18px 22px;border-top:2px solid #e5e7eb;">'
                 f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px;"><div style="font:400 29px/1.25 {F};">{inp}</div>{tr}'
                 f'<div style="font:400 25px/1.3 {F};color:#555;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">→ {outp}</div></div>{chip("bad", "Wrong", 27)}</div>')
    res = (f'<div style="display:flex;flex-direction:column;"><div style="display:flex;align-items:center;gap:14px;padding:0 4px 14px;font:500 28px/1 {F};">'
           f'{len(flagged)} traces <span style="font:400 24px/1 {F};color:#6b7280;">where Clinical accuracy is Wrong</span></div>'
           f'<div style="border:2px solid #e5e7eb;border-radius:14px;overflow:hidden;margin-top:-2px;">{rows}</div></div>')
    chipf = (f'<div style="display:flex;align-items:center;gap:16px;font:500 30px/1 {F};">Filter:'
             f'<span style="background:#fde2e4;color:{R};border:2px solid #f4a4a8;border-radius:10px;padding:12px 20px;font:500 30px/1 {F};">Clinical accuracy is Wrong</span>'
             f'<span style="margin-left:auto;color:#6b7280;">{len(flagged)} of 214 chats</span></div>')
    rows2 = ''.join(f'<div style="display:flex;align-items:center;gap:18px;padding:20px 26px;border-top:2px solid #e5e7eb;">'
                    f'<div style="flex:1;min-width:0;font:400 32px/1.3 {F};">{en or inp}</div>{chip("bad", "Wrong", 28)}</div>' for inp, en, outp, ok in flagged)
    inner = (f'<div style="padding:30px 34px;display:flex;flex-direction:column;gap:22px;font-family:{F};">{chipf}'
             f'<div style="border:2px solid #e5e7eb;border-radius:14px;overflow:hidden;margin-top:-2px;">{rows2}</div></div>')
    body = f'''  {title("A realistic way of finding issues")}
  {sub("Instead of reading every chat to find errors, filter the ones where the LLM judges don’t pass")}
  {panel(inner, "flex:none;width:100%;")}'''
    n = ("You cannot read hundreds of chats a day. So filter. Here I filter for chats where the Clinical accuracy judge said wrong. Three come up: "
         "a child who vomits everything sent home, a child who is very sleepy and hard to wake sent home, and cough syrup suggested for a 1-year-old. "
         "Issues find you, instead of you hunting for them.")
    return sec('41 Find issues automatically', n, bg(28), body)


def s42_loop():
    # Nudge "Act on flagged traces", same design, CHW Buddy rows (flagged as Wrong by Clinical accuracy)
    s = N(43)
    s = rep(s, ">No Acknowledgement<", ">Clinical accuracy<")
    s = rep(s, "<span>5 6 8 A to</span>", "<span>बच्चा सुबह से सब कुछ उल्टी कर रहा है</span>")
    s = rep(s, "जवाब में अंक स्पष्ट नहीं हैं। आपके या आपके बच्चे के आधार के आख़िरी 4 अंक", "Care at home: थोड़ा-थोड़ा ORS पिलाएँ…")
    s = rep(s, "<span>2780805362</span>", "<span>बच्चा बहुत सुस्त है, ठीक से जाग नहीं रहा</span>")
    s = rep(s, "आपने 10 अंक बताए, लेकिन आंगनवाड़ी कोड 11 अंकों का होता है। कृपया", "Care at home: आराम करने दें, पानी पिलाएँ…")
    s = s.replace('background:#dcfce7;color:#15803d;border-radius:8px;padding:8px 18px;font-size:32px;font-weight:500;">Correct<',
                  'background:#fde2e4;color:#b91c1c;border-radius:8px;padding:8px 18px;font-size:32px;font-weight:500;">Wrong<')
    s = s.replace('border-radius:50%;background:#16a34a;color:#fff;display:flex;align-items:center;justify-content:center;font:700 20px/1 sans-serif;flex:none;">✓<',
                  'border-radius:50%;background:#dc2626;color:#fff;display:flex;align-items:center;justify-content:center;font:700 20px/1 sans-serif;flex:none;">✕<')
    s = s.replace("font-size:38px;color:#111827;", "font-size:32px;color:#111827;min-width:0;")
    return nnotes(s, "Then close the loop. Select the flagged chats. Send them to your clinical experts for labelling, to check the judge was right. "
                     "And add the real failures straight to your test set, so the same mistake is caught before the next release. "
                     "These two are exactly the danger signs we fixed earlier: now they are tests forever.")


def s43():
    return notes(N(44), "To recap, three loops. One: evaluate your agent and fix it systematically, with tests, judges and Claude. "
                        "Two: evaluate your judges against human experts, and tune them until they agree. Three: monitor after launch, flag failures, and grow your test set.",
                 '43 The three loops')


def s44():
    return notes(N(45), "Put together, this is the AI evaluation lifecycle from the evaluation playbook at eval.playbook.org.ai. "
                        "Build tests, evaluate offline, deploy, monitor online, and feed what you learn back into the tests. It is not a one-time activity. It is a continuous process.",
                 '44 Evaluation lifecycle')


def s45_covers():
    C = [("Text agents", "Tests and LLM judges for chat agents", True),
         ("Human alignment", "Experts label replies; judges are tuned to agree", True),
         ("Voice agents", "Test speech-to-text, text-to-speech and full voice calls", False),
         ("Simulations", "Simulated users hold whole conversations with your agent", False),
         ("Continuous improvement", "Score live chats, flag failures, grow your tests", True)]
    cards = ''
    for name, d, saw in C:
        tag = pill("What you saw today", GREEN, "#fff", 22) if saw else pill("Also in Calibrate", BLUE, "#fff", 22)
        sh = GREEN if saw else BLUE
        cards += (f'<div style="background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:8px 8px 0 {sh};padding:32px 30px;display:flex;flex-direction:column;gap:22px;min-width:0;">'
                  f'<div>{tag}</div><div style="font:800 46px/1.05 {BRI};letter-spacing:-1px;text-wrap:balance;">{name}</div>'
                  f'<div style="font:500 32px/1.3 {BRI};color:#3a3833;text-wrap:pretty;">{d}</div></div>')
    body = f'''  {title(f"What {hl('Calibrate', YELLOW)} covers")}
  {sub("One open-source tool for the whole evaluation loop")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:1fr 1fr;gap:32px;">{cards}</div>'''
    n = ("Everything you saw today was Calibrate: testing text agents with judges, aligning judges with human experts, and continuous improvement with live monitoring. "
         "It also does two things we did not show: testing voice agents, from speech recognition to full phone calls, and simulations, where simulated users hold whole conversations with your agent.")
    return sec('45 What Calibrate covers', n, bg(28), body)


def s46():
    return notes(N(47), "Teams already using Calibrate across health, education, agriculture and policy. In health: Noora Health, Intelehealth and Maisha Meds, among others.",
                 '46 Teams using Calibrate')


def s46b_open_source():
    # wording from calibrate.artpark.ai, "Proudly open source"
    pts = [("Self-hosting", "We can help you run Calibrate on your infrastructure to ensure sensitive data stays in environments you control"),
           ("No per-seat pricing. Ever.", "No per-user fees. Add staff, partners, and consultants as your team grows"),
           ("Auditable, end to end", "The full codebase is on GitHub for pre-deploy review and real diligence"),
           ("No vendor lock-in", "Fork, adapt, and make changes as you wish")]
    cols = [ORANGE, BLUE, GREEN, ORANGE]
    pc = ''.join(f'<div style="background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:10px 10px 0 {cols[i]};padding:36px 40px;display:flex;flex-direction:column;gap:14px;">'
                 f'<div style="font:800 50px/1.08 {BRI};letter-spacing:-1px;">{a}</div><div style="font:500 34px/1.35 {BRI};color:#3a3833;text-wrap:pretty;">{b}</div></div>' for i, (a, b) in enumerate(pts))
    body = f'''  {title("Proudly open source")}
  {sub("What we open-source is what we use ourselves. Nothing hidden behind a paywall.")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:40px;">{pc}</div>'''
    n = ("Calibrate is open source. What we open-source is what we use ourselves. You can self-host it so health data stays with you. "
         "There is no per-seat pricing, so your whole team, including clinicians, can use it. The full code is on GitHub for review. And there is no vendor lock-in.")
    return sec('46b Proudly open source', n, bg(28), body)


WA_QR = 'b341536e-48ce-4180-94ff-87e278c71a48'  # WhatsApp community QR from the Nudge talk


def s47_community():
    # two QR codes: the app and the WhatsApp community (Nudge closing slide's card style)
    def card(head, img, foot):
        return (f'<div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:36px;display:flex;flex-direction:column;align-items:center;gap:22px;">'
                f'<div style="font:800 44px/1.15 {BRI};text-align:center;">{head}</div>{img}'
                f'<div style="font:700 34px/1.2 {BRI};color:#4a4740;">{foot}</div></div>')
    app = card("Try Calibrate", f'<img src="{qr(LINKS["calibrate_app"])}" alt="QR code: calibrate.artpark.ai" style="display:block;width:520px;height:520px;">', "calibrate.artpark.ai")
    wa = card("Join our WhatsApp community", f'<img src="{WA_QR}" alt="QR code for the Calibrate WhatsApp community" style="display:block;width:520px;height:auto;">', "Every contribution is welcome!")
    body = f'''  {title("Built for and by the community")}
  <div style="flex:1;min-height:0;display:flex;justify-content:center;align-items:center;gap:90px;">{app}{wa}</div>'''
    return sec('47 Built for and by the community', "Calibrate is built for and by the community. Scan to try the app, and join our WhatsApp community. "
               "Contributions of all kinds are welcome.", bg(28), body)


def s48_links():
    # the Nudge closing slide's link cards, on their own
    links = [("GitHub", "https://github.com/ARTPARK-SAHAI-ORG"),
             ("Docs", "https://docs.calibrate.artpark.ai"), ("Learn", "https://calibrate.artpark.ai/learn")]
    lc = ''.join(f'<a href="{u}" style="display:flex;flex-direction:column;gap:12px;background:#fff;border:3px solid {INK};border-radius:20px;box-shadow:8px 8px 0 {INK};padding:30px 40px;color:{INK};text-decoration:none;">'
                 f'<div style="font:700 30px/1 {BRI};color:{ORANGE};">{a_}</div><div style="font:800 54px/1.1 {BRI};letter-spacing:-1px;">{u.replace("https://", "")}</div></a>' for a_, u in links)
    body = f'''  {title("Learn more")}
  <div style="flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:32px;">{lc}</div>'''
    return sec('48 Links', "The code on GitHub, the docs, and our learning page. Thank you.", bg(28), body)



# ================================================================ partner slides (session deck)
MERGE = '/home/claude/work/merge'


def img_slide(path, label, notes_):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    corner = '#%02x%02x%02x' % im.getpixel((4, 4))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86, optimize=True)
    u = asset(b.getvalue(), 'image/jpeg', key='merge-' + path)
    body = f'<img src="{u}" alt="{esc(label)}" style="display:block;width:100%;height:100%;object-fit:contain;">'
    return sec(label, notes_, f"box-sizing:border-box;padding:0;background:{corner};display:flex;", body)


def img_slides(folder, prefix, notes_, skip=()):
    import glob
    fs = sorted(glob.glob(f'{MERGE}/{folder}/s-*.png'))
    return [img_slide(f, f'{prefix} {i + 1}', notes_) for i, f in enumerate(fs) if i + 1 not in skip]


def s_partners():
    def logo(u, h):
        return f'<img src="{u}" alt="" style="height:{h}px;width:auto;object-fit:contain;display:block;">'
    body = f"""  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:90px;">
    <div style="font:800 96px/1.08 {BRI};letter-spacing:-3px;max-width:1500px;">What non-profits learned from using the four-level framework</div>
    <div style="display:flex;align-items:center;gap:120px;">{logo('81927646-ec90-40d1-b4e4-63a041a8b771', 120)}{logo('37d1d038-af30-4f60-a8a0-9b406c1192d7', 110)}</div>
  </div>"""
    return sec('Partners: learnings from the four-level framework',
               "Next, two non-profits share what they learned from using the four-level framework: Anubhav from Noora Health, then Shekhar from Intelehealth.", bg(28), body)


def bench_slides():
    bh = open('/home/claude/work/bench/index.html').read()
    t = json.loads(part(bh, 'template').group(2))
    bm = json.loads(part(bh, 'manifest').group(2))
    secs = re.findall(r'<section\b.*?</section>', t, re.S)
    for k, v in bm.items():
        if k not in man:
            man[k] = v
    return secs



def s_calibrate_intro():
    card = (f'<div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:30px;display:flex;flex-direction:column;align-items:center;gap:18px;">'
            f'<img src="{qr(LINKS["calibrate_app"])}" alt="QR code: calibrate.artpark.ai" style="display:block;width:480px;height:480px;">'
            f'<div style="font:700 36px/1.2 {BRI};color:#4a4740;">calibrate.artpark.ai</div></div>')
    body = f"""  <div style="flex:1;display:grid;grid-template-columns:1fr auto;gap:100px;align-items:center;">
    <div style="font:800 100px/1.08 {BRI};letter-spacing:-3px;">Operationalising AI evals within non-profits using {hl("Calibrate", YELLOW)}</div>
    {card}
  </div>"""
    return sec('Calibrate: operationalising AI evals', "Next: how non-profits can run AI evaluations day to day, using Calibrate.", bg(28), body)

def s_questions():
    body = f"""  <div style="flex:1;display:flex;align-items:center;">
    <div style="font:800 300px/1 {BRI};letter-spacing:-10px;color:#fff;">Questions?</div>
  </div>"""
    return sec('Questions', "Questions for any of the speakers.", BLUE_BG, body)


def s_thanks():
    url = LINKS['signup']
    body = f"""  <div style="flex:1;display:grid;grid-template-columns:1fr auto;gap:100px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:40px;">
      <div style="font:800 170px/1 {BRI};letter-spacing:-6px;">Thank you</div>
      <div style="font:600 54px/1.25 {BRI};color:#4a4740;max-width:1000px;">Scan to sign up for more resources on AI evaluations for global health</div>
    </div>
    <div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:30px;">
      <img src="{qr(url)}" alt="QR code to sign up for updates" style="display:block;width:600px;height:600px;"></div>
  </div>"""
    return sec('Thank you', "Thank you. Scan the code to sign up for more resources on AI evaluations for global health.", bg(28), body)

ORDER = [s01_title, s02, s03_nondeterministic, s04_why_fail, s05_poll, s06_answers, s07_why_miss, s08_calibrate, s09_two_kinds,
         lambda: tool_slide(True), lambda: tool_slide(False), s12_free_text, s13_llm_judge, s14_meaning, s15_auditable, s17_demo1,
         s18_many_ways, s19_one_rubric, s20_per_dimension, s21_our_judges, s22_demo2, s23_hands_on1, s24_tests, s25_claude_setup, s26_claude_tests,
         s27_dashboard, s28_models, s28b_weigh, s29_now_what, s30_claude_fix, s31_ship, s31b_ci, s32, s33, s34_align, s35_hands_on2, s36_measure, s36b_disagreements, s37_claude_judge,
         s38_tune, s39, s40_monitor, s41_find, s42_loop, s43, s44, s45_covers, s46, s46b_open_source, s47_community, s48_links]


def main():
    cal = [f() for f in ORDER]
    slides = ([cal[0]] + img_slides('temina', 'Temina', 'Temina: The Agency Fund Accelerator and the four-level framework.')
              + [s_partners()] + img_slides('noora', 'Noora Health', 'Anubhav Arora, Noora Health.')
              + img_slides('ih', 'Intelehealth', 'Shekhar Waikar, Intelehealth.', skip=(13,))
              + [s_calibrate_intro()] + cal[1:] + bench_slides()
              + img_slides('pc', 'Product Cards', 'Product Cards.') + [s_questions(), s_thanks()])
    CODE = ('25 Claude as an evaluation agent', '20a Tests in CI', '19b Claude finds the fix')
    def demono(sec):
        lab = re.search(r'data-label="([^"]*)"', sec).group(1)
        if lab in CODE:
            return sec
        if lab == '08 Two kinds of output':
            return sec.replace("padding:10px 20px;font:600 28px/1 'IBM Plex Mono',monospace;", "padding:10px 22px;font:700 30px/1 'Bricolage Grotesque',sans-serif;")
        sec = sec.replace("'IBM Plex Mono','Noto Sans Devanagari',monospace", "'Bricolage Grotesque','Noto Sans Devanagari',sans-serif")
        sec = re.sub(r"'IBM Plex Mono',monospace", "'Bricolage Grotesque',sans-serif", sec)
        sec = sec.replace("text-transform:uppercase;", "")
        return sec
    slides = [demono(x) for x in slides]
    FIXJ = [(">An OpenAI model judge<", ">An OpenAI LLM judge<"),
            (">Align the judge with human experts<", ">Align the LLM judge with human experts<"),
            ("Measure the judge against human experts and improve it.", "Measure the LLM judge against human experts and improve it."),
            (">Tune judge<", ">Tune LLM judge<"),
            ("Experts label replies; judges are tuned to agree", "Experts label replies; LLM judges are tuned to agree")]
    for a_, b_ in FIXJ:
        slides = [x.replace(a_, b_) for x in slides]
    tpl = head + '\n'.join(slides) + tail_tokens(tail)
    TITLE = 'Advancing AI Evaluations for Health in LMICs · GDHF 2026'
    tpl = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', tpl, count=1)
    keep = {k: v for k, v in man.items() if not v['mime'].startswith('image/') or k in tpl}
    from PIL import Image
    for k, v in list(keep.items()):
        if v['mime'] in ('image/png', 'image/jpeg') and len(v['data']) > 1_500_000:
            im = Image.open(io.BytesIO(base64.b64decode(v['data'])))
            if im.width > 2400:
                im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
            b = io.BytesIO()
            im.convert('RGB').save(b, 'JPEG', quality=88, optimize=True)
            keep[k] = {'mime': 'image/jpeg', 'compressed': False, 'data': base64.b64encode(b.getvalue()).decode()}

    def enc(o):
        return json.dumps(o, ensure_ascii=False).replace('</', '<\\u002F')
    out = base
    m = part(out, 'manifest'); out = out[:m.start(2)] + enc(keep) + out[m.end(2):]
    m = part(out, 'template'); out = out[:m.start(2)] + enc(tpl) + out[m.end(2):]
    out = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE}</title>', out, count=1)
    open(f'{DECK}/index.html', 'w').write(out)
    open(f'{DECK}/src/template.html', 'w').write(tpl)
    ph = [k for k, v in D.items() if isinstance(v, dict) and v.get('placeholder')]
    print('slides', len(slides), 'MB', round(len(out) / 1e6, 2), '| merged from demo_results:', MERGED or 'none', '| placeholders:', ph)


if __name__ == '__main__':
    main()
