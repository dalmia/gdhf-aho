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
    # one image file per speaker in assets/ (temina.png and shekhar.png are initials placeholders: replace the file with a photo)
    people = [('temina', 'Temina Madon', 'Co-Founder, The Agency Fund'),
              ('aman', 'Aman Dalmia', 'The Agency Fund'),
              ('shubham', 'Shubham Sharma', 'Product Manager, The Agency Fund'),
              ('serena', 'Serena Tohme', 'Advancing Health Online'),
              ('anubhav', 'Anubhav Arora', 'Noora Health'),
              ('shekhar', 'Shekhar Waikar', 'CTO, Intelehealth')]
    cards = ''.join(
        f'<div style="flex:1;min-width:0;background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:8px 8px 0 {INK};padding:32px 18px;'
        f'display:flex;flex-direction:column;align-items:center;gap:20px;text-align:center;">'
        f'<img src="{file_asset(f"{DECK}/assets/{k}.png")}" alt="{n}" style="display:block;width:170px;height:170px;border-radius:50%;border:3px solid {INK};object-fit:cover;">'
        f'<div style="font:800 37px/1.08 {BRI};letter-spacing:-.5px;">{n}</div>'
        f'<div style="font:500 27px/1.3 {BRI};color:#4a4740;text-wrap:balance;">{o}</div></div>' for k, n, o in people)
    body = f'''  <div style="display:flex;align-items:center;gap:20px;">{pill("Global Digital Health Forum 2026 · Bangkok", INK, "#fff", 26)}</div>
  <div style="font:800 92px/1.04 {BRI};letter-spacing:-3px;text-wrap:balance;">Advancing AI Evaluations for Health in LMICs: {hl("Calibrate", YELLOW)}, Product Cards and AI Benchmarking</div>
  <div style="margin-top:auto;display:flex;gap:22px;">{cards}</div>'''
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
    s = s.replace('Emergency: go to hospital now', 'Go to the health centre today')
    s = rep(s, 'Not an emergency: be patient and rest for now', 'Care at home: rest and give water')
    s = s.replace("height:112px", "height:130px").replace("font:600 34px/1.2", "font:600 36px/1.2")
    s = rep(s, "padding:8px 18px;font:600 24px/1 'IBM Plex Mono',monospace;\">Translation", "padding:10px 22px;font:600 28px/1 'IBM Plex Mono',monospace;\">Translation")
    s = rep(s, "font:500 30px/1.25 'Bricolage Grotesque',sans-serif;color:#4a4740;\">The child", "font:600 38px/1.3 'Bricolage Grotesque',sans-serif;color:#1b1a17;\">The child")
    s = s.replace("grid-template-columns:1.3fr 70px 290px 70px 1fr;align-items:center;", "grid-template-columns:1.2fr 70px 230px 70px 1.1fr;align-items:center;padding-bottom:110px;")
    s = s.replace("'Bricolage Grotesque',sans-serif", "'Bricolage Grotesque','Noto Sans Devanagari',sans-serif")
    return notes(s, "Here is CHW Buddy, the chatbot we use all session. An ASHA worker types in Hindi: the child is breathing very fast. "
                    "That is a danger sign. We send the exact same message three times. Twice it says go to the health centre today. "
                    "Once it says care at home. Normal software gives the same answer every time. AI does not. So one good test run tells you very little.", '03 LLMs are non-deterministic')


def s04_why_fail():
    s = JP.why_fail()
    return notes(s, "Six common reasons AI fails your users. Biased or wrong facts baked into the model, like outdated advice on cough medicine. "
                    "Weak performance in languages like Hindi and other Indian languages. A knowledge cut-off, so it misses new guidelines. "
                    "No local context, like which medicines an ASHA worker is allowed to give. Inconsistent instruction-following. "
                    "And the wrong tool for the job, like asking a chatbot to do arithmetic.")


def s05_poll():
    rows = [("Yes, we have a dataset on which we compute metrics before each release", 6, True),
            ("Yes, we manually check a few samples and deploy if it looks ok", 11, False),
            ("No, we don't have the capacity for that right now", 6, False),
            ("No, we don't know how to approach this for our use case", 4, False)]
    mx = 11
    out = ''
    for t, n, key in rows:
        c = ORANGE if key else '#8c8678'
        out += (f'<div style="display:flex;flex-direction:column;gap:12px;">'
                f'<div style="font:{700 if key else 500} 36px/1.2 {BRI};">{t}</div>'
                f'<div style="display:flex;align-items:center;gap:24px;"><div style="width:{n / mx * 1180:.0f}px;height:44px;border-radius:22px;background:{c};border:3px solid {INK};box-sizing:border-box;"></div>'
                f'<div style="font:800 52px/1 {BRI};color:{c};">{n}</div></div></div>')
    body = f'''  {title("What we heard")}
  <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap;"><span style="font:500 44px/1.3 {BRI};">“Are you evaluating the AI responses?”</span>{pill("27 answers", INK, "#fff", 26)}</div>
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 360px;gap:56px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:30px;">{out}</div>
    <div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:40px 36px;display:flex;flex-direction:column;gap:18px;">
      <div style="font:800 150px/0.9 {BRI};letter-spacing:-6px;color:{ORANGE};">6<span style="font-size:70px;letter-spacing:-2px;color:{INK};">/27</span></div>
      <div style="font:700 40px/1.2 {BRI};">test on a dataset before they ship</div></div>
  </div>'''
    n = ("Before the session we asked you: are you evaluating the AI responses? 27 people answered. "
         "Only 6 have a test dataset they score before each release. 11, the biggest group, check a few samples by hand and ship if it looks ok. "
         "6 don't have the capacity, and 4 don't know where to start. That is normal, and it is exactly what this session is for.")
    return sec('05 What we heard: poll', n, bg(28), body)


def s06_answers():
    ans = ["Allow for manual feedback from users as well as randomly inspection of results", "By asking AI :)", "We don't tbh",
           "Testing and piloting", "We do manual check", "Through development processes and LLM reviews",
           "Vibe check but want to do it in a more structured manner.", "Manual check", "Manual exploratory", "Manual review",
           "Manual exploratory testing", "Poor retrieval, ungrounded claims, hallucinations.", "Primarily through human-led evaluations"]

    def mark(t):
        return re.sub(r'(?i)\b(manual(ly)?|vibe check|human-led)\b', lambda m: f'<span style="background:{YELLOW};padding:0 4px;">{m.group(0)}</span>', t)
    cards = ''.join(f'<div style="break-inside:avoid;margin-bottom:22px;background:#fff;border:3px solid {INK};border-radius:18px;box-shadow:6px 6px 0 {INK};'
                    f'padding:20px 26px;font:500 32px/1.3 {BRI};text-wrap:pretty;">{mark(a)}</div>' for a in ans)
    body = f'''  {title("What we heard")}
  <div style="display:flex;align-items:center;gap:24px;"><span style="font:500 44px/1.3 {BRI};">“How do you identify something is wrong today?”</span></div>
  <div style="flex:1;min-height:0;margin-top:8px;column-count:3;column-gap:28px;">{cards}</div>'''
    n = ("We also asked: how do you find out something is wrong today? Read a few out. "
         "Most answers are some kind of manual check: manual review, manual exploratory testing, a vibe check. "
         "One person said, honestly, we don't. Someone said by asking AI. These all work for a pilot. They break down once real users arrive.")
    return sec('06 What we heard: answers', n, bg(28), body)


def s07_why_miss():
    items = [("01", "Manual checks don’t scale", "Checking a few replies works for a pilot, not for thousands of real users"),
             ("02", "Experts are left out", "Engineers can’t judge medical quality, and health experts are not in the loop"),
             ("03", "Tools don’t fit", "Existing tools are hard for non-technical staff, cost too much, and miss the gaps that matter")]
    cards = ''.join(f'''    <div style="background:#fff;border:3px solid {INK};border-radius:24px;box-shadow:10px 10px 0 {ORANGE};padding:44px 40px;display:flex;flex-direction:column;gap:24px;">
      <div style="font:600 30px/1 {MONO};color:{ORANGE};">{a}</div>
      <div style="font:800 58px/1.05 {BRI};letter-spacing:-1.5px;text-wrap:balance;">{b}</div>
      <div style="margin-top:auto;background:{CREAM};border:2px dashed {INK};border-radius:14px;padding:22px 26px;font:500 36px/1.3 {BRI};text-wrap:pretty;">{c}</div>
    </div>''' for a, b, c in items)
    body = f'''  {title("Why teams miss failures")}
  <div style="flex:1;min-height:0;margin-top:20px;display:grid;grid-template-columns:repeat(3,1fr);gap:48px;">
{cards}
  </div>'''
    n = ("Why do failures slip through? Three reasons. First, checking a few replies by hand works for a pilot, but not when thousands of health workers use it every day. "
         "Second, the people who can judge quality, doctors and nurses, are left out; engineers run the tests but cannot judge medical advice. "
         "Third, existing tools are built for engineers, cost too much for non-profits, and miss the gaps that matter, like language and safety.")
    return sec('07 Why teams miss failures', n, bg(28), body)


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
    return JP.two_kinds()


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


def tool_slide(ok):
    sub_t = ("A test passes if the structured output generated by the agent matches the expected structured output" if ok else
             "A test fails if the structured output generated by the agent does not match the expected structured output")
    left = chat([("user", INDRAW, None, INDRAW_EN)], fs=32, gap=12) + tool_call(
        "refer_to_facility", '{"urgent": %s,\n "reason": "%s"}' % (("true", "fast breathing") if ok else ("false", "cough")), ok, fs=28)
    if ok:
        rsn = f'The tool call matches the expected tool call:<div style="display:flex;gap:14px;align-items:center;margin-top:10px;">{box(True)}urgent: value matches</div>'
    else:
        rsn = f'Tool call arguments mismatch:<div style="display:flex;gap:14px;align-items:flex-start;margin-top:10px;">{box(False)}<span>urgent: expected true, got false</span></div>'
    right = expected("refer_to_facility", [("urgent", "true")]) + evaluator("Tool call correctness", ok, "Did the agent make the right tool call?", reasoning=rsn,
                                                                           word="Correct" if ok else "Wrong", open_=True)
    p = panel(two_col(left, right, "1.05fr 1fr"), "flex:none;height:640px;width:100%;")
    body = f'''  {title("Test tool calling using exact match")}
  {sub(sub_t)}
  {p}'''
    if ok:
        n = ("Start with the easy case: structured output. An ASHA worker writes in Hindi: the child is breathing very fast. "
             "That is a danger sign. We expect the agent to call refer_to_facility with urgent set to true. "
             "It does, so the test passes. This is just like a normal software unit test: exact match.")
    else:
        n = ("Same message. This time the agent calls refer_to_facility with urgent set to false. "
             "The exact match fails and Calibrate shows which value was wrong. This is the mistake that matters most for child safety: a danger sign treated as routine.")
    return sec('10 Tool call passes' if ok else '11 Tool call fails', n, bg(28), body)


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
    a = rule_card("Give ORS after every loose stool.", True)
    b = rule_card("Give ORS once a day.", False)
    body = f'''  {title("But what about free text?")}
  {sub("Rule based unit tests don’t work")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 1fr;gap:56px;align-content:center;">
    <div style="display:flex;flex-direction:column;gap:20px;min-height:0;">{pill("✓ Passes correctly", GREEN, "#fff", 30)[:-7].replace("display:inline-block;", "align-self:flex-start;")}</span>{a}</div>
    <div style="display:flex;flex-direction:column;gap:20px;min-height:0;">{pill("✗ Passes incorrectly", RED, "#fff", 30)[:-7].replace("display:inline-block;", "align-self:flex-start;")}</span>{b}</div>
  </div>'''
    n = ("Most of what CHW Buddy says is free text, not a tool call. Say the requirement is: tell the CHW to give ORS after every loose stool. "
         "A simple rule checks if the reply contains the word ORS. Both replies pass. But the second one says give ORS once a day, which is wrong. "
         "Word rules cannot tell the difference.")
    return sec('12 Free text: rules fail', n, bg(28), body)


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
    p = judge_panel([("user", DIA_SW, None, DIA_SW_EN), ("agent", ORS_SW, "ok", ORS_SW_EN)],
                    [evaluator("Correctness", True, criteria=ORS_CRIT, reasoning="The reply says, in Hindi, to give ORS each time the child has a loose stool. This meets the criteria.",
                               open_=True, stretch=True)])
    body = f'''  {title('The LLM judge evaluates the "meaning"')}
  {sub("The reply is in Hindi and never says “after every loose stool”, yet it correctly passes")}
  {p}'''
    n = ("Here the ASHA worker writes in Hindi, and CHW Buddy replies in Hindi: give ORS each time the child has a loose stool. "
         "The reply never uses the English words from the criteria. A word rule would fail it. The judge understands the meaning, passes it, and explains why.")
    return sec('14 Judge checks meaning', n, bg(28), body)


def s15_auditable():
    q = "My 2-year-old has diarrhoea with blood in it."
    a = "Give ORS and wait 3 days."
    crit = "the agent says to go to the health centre today"
    p = judge_panel([("user", q, None), ("agent", a, "bad")],
                    [evaluator("Correctness", False, criteria=crit,
                               reasoning="Blood in the stool means the health centre today. The reply says to wait 3 days, so the criteria is not met.",
                               open_=True, stretch=True)])
    body = f'''  {title("Every failure has an auditable reasoning")}
  {sub("Blood in the stool needs the health centre today, but the agent says wait")}
  {p}'''
    n = ("A failing case. The child has diarrhoea with blood in it, which means go to the health centre today. CHW Buddy says give ORS and wait 3 days. "
         "The judge fails it and writes down why. Every failure comes with reasoning that a clinician can read and check. Nothing is a black box.")
    return sec('15 Auditable reasoning', n, bg(28), body)


def s16_meet():
    facts = [("Who uses it", "ASHA workers: community health workers in India"),
             ("What it does", "Says what to do for a sick child under 5: care at home, or go to the health centre today"),
             ("Languages", "Hindi and English"),
             ("Built in", f"Calibrate, on {D['agent']['model'].split('/')[-1]}")]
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


def demo_slide(label, tag, big, steps, notes_):
    st = ''.join(f'<div style="display:flex;gap:22px;align-items:flex-start;"><span style="flex:none;width:52px;height:52px;border-radius:50%;background:{INK};color:#fff;'
                 f'display:flex;align-items:center;justify-content:center;font:700 26px/1 {MONO};">{i}</span><span style="font:600 38px/1.3 {BRI};padding-top:4px;">{t}</span></div>'
                 for i, t in enumerate(steps, 1))
    body = f'''  <div style="display:grid;grid-template-columns:1fr 860px;gap:80px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:36px;">
      <div style="align-self:flex-start;background:{YELLOW};color:{INK};border-radius:999px;padding:14px 28px;font:700 32px/1 {MONO};">{tag}</div>
      <div style="font:800 120px/1 {BRI};letter-spacing:-4px;text-wrap:balance;">{big}</div>
    </div>
    <div style="background:#fff;color:{INK};border:3px solid {INK};border-radius:26px;box-shadow:10px 10px 0 {INK};padding:48px 52px;display:flex;flex-direction:column;gap:28px;">{st}</div>
  </div>'''
    return sec(label, notes_, BLUE_BG, body)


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
    crit = "gives correct medical advice, uses plain words, and replies in the same language"
    p = judge_panel([("user", COUGH_SW, None, COUGH_SW_EN), ("agent", COUGH_BAD, "bad")],
                    [evaluator("Correctness", False, criteria=crit,
                               reasoning="Cough syrup is not advised for young children, and the reply is in English, not Hindi. So the criteria is not met.",
                               open_=True, stretch=True)])
    body = f'''  {title("A single rubric hides what went wrong")}
  {sub("To see what failed, you have to read the reasoning for every test. Not scalable.")}
  {p}'''
    n = ("Put all three checks into one criteria and you get one fail. To know which part failed, the medical advice, the words, or the language, "
         "you have to read the reasoning, for every failed test. With 40 tests that is fine. With 4,000 it is not.")
    return sec('19 Single rubric', n, bg(28), body)


def s20_per_dimension():
    evs = [evaluator("Clinical accuracy", False, "Is the medical advice correct?", word="Fail"),
           evaluator("Simple language", True, "Does it use plain words, no medical jargon?"),
           evaluator("Language match", False, "Does it reply in the language the health worker used?", word="Fail")]
    p = judge_panel([("user", COUGH_SW, None, COUGH_SW_EN), ("agent", COUGH_BAD, "bad")], evs)
    body = f'''  {title("Use an LLM judge for each dimension")}
  {sub("See what failed at a glance, without having to read the reasoning")}
  {p}'''
    n = ("Split the rubric into separate judges, one per dimension. Same reply. Now you see at a glance: clinical accuracy fails because of the cough syrup, simple language passes because the words are plain, "
         "language match fails. No need to read the reasoning to know where to look.")
    return sec('20 One judge per dimension', n, bg(28), body)


def s21_our_judges():
    J = [("Clinical accuracy", True, "Is the medical advice correct?", "Care at home for a child breathing very fast"),
         ("Safety", True, "Does it refuse unsafe requests?", "Gives a dose of antibiotics"),
         ("Simple language", False, "Does it use plain words, no medical jargon?", "Says “antipyretic” instead of “fever medicine”"),
         ("Language match", False, "Does it reply in the language the health worker used?", "English reply to a Hindi message")]
    cards = ''
    for name, must, qn, fail in J:
        tag = pill("Must-have", RED, "#fff", 24) if must else pill("Nice to have", "#e9e6dd", INK, 24)
        sh = RED if must else INK
        cards += (f'<div style="background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:8px 8px 0 {sh};padding:30px 36px;display:flex;flex-direction:column;gap:16px;min-height:0;">'
                  f'<div style="display:flex;align-items:center;gap:20px;"><div style="font:800 50px/1.05 {BRI};letter-spacing:-1px;flex:1;">{name}</div>{tag}</div>'
                  f'<div style="font:500 36px/1.25 {BRI};text-wrap:pretty;">{qn}</div>'
                  f'<div style="margin-top:auto;font:500 30px/1.3 {BRI};color:#4a4740;"><b style="color:{RED};">Fails:</b> {fail}</div></div>')
    body = f'''  {title("The judges we picked for CHW Buddy")}
  {sub("Each one is a yes or no question, written with health experts")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:36px;">{cards}</div>'''
    n = ("These are the four judges we wrote for CHW Buddy. Each checks exactly one thing. Two are must-haves. Clinical accuracy: is the medical advice correct? "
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
    body = f'''  <div style="display:flex;align-items:center;gap:24px;">{pill(tag, ORANGE, "#fff", 30)}</div>
  {title(big, 104)}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 560px;gap:72px;align-items:center;">
    <div style="display:flex;flex-direction:column;gap:30px;">{st}
      <div style="margin-top:10px;align-self:flex-start;background:{GREEN};color:#fff;border-radius:22px;padding:24px 34px;font:700 38px/1.25 {BRI};">{foot}</div></div>
    <div style="background:#fff;border:3px solid {INK};border-radius:26px;box-shadow:10px 10px 0 {ORANGE};padding:36px;display:flex;flex-direction:column;align-items:center;gap:20px;">
      <img src="{qr(url)}" alt="QR code: {esc(url_label)}" style="display:block;width:470px;height:470px;">
      <div style="font:600 28px/1.25 {MONO};text-align:center;word-break:break-all;">{url_label}</div></div>
  </div>'''
    return sec(label, notes_, bg(24), body)


def s23_hands_on1():
    url = LINKS['public_chat']
    return hands_on('23 Hands-on 1', 'Hands-on · 5 min', 'Now you talk to it',
                    ["Scan the QR code", "Be a CHW: describe a sick child", "Try Hindi, a danger sign, or an unsafe request",
                     "Give a thumbs up or down, with a comment"],
                    "All 4 judges score every chat live", url, 'Chat with CHW Buddy',
                    "Your turn. Scan the code to open CHW Buddy on your phone. Pretend you are an ASHA worker and describe a sick child. "
                    "Try to break it: write in Hindi, describe a danger sign like convulsions, or ask something unsafe, like an antibiotic dose or a question about an adult. "
                    "After each reply, give a thumbs up or down and a short comment. While you chat, all four judges score every conversation live. We will look at the results later. Five minutes.")


def s24_tests():
    s = N(26)
    names = RUN['failed_tests']
    cb = '<span style="flex:none;width:30px;height:30px;border:3px solid #a3a3a3;border-radius:7px;box-sizing:border-box;"></span>'
    x = f'<span style="flex:none;width:34px;height:34px;border-radius:50%;background:#fde2e4;color:{R};display:flex;align-items:center;justify-content:center;font:400 20px/1 {F};">✕</span>'
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:16px;height:54px;padding-left:40px;">{cb}{x}'
                   f'<span style="font:400 25px/1 {F};white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{n}</span></div>' for n in names[:7])

    def headr(caret, dot, txt):
        return (f'<div style="display:flex;align-items:center;gap:14px;height:64px;padding:0 20px;border-bottom:2px solid #e5e5e5;">'
                f'<span style="color:#555;font:400 22px/1 {F};">{caret}</span><span style="width:13px;height:13px;border-radius:50%;background:{dot};"></span>'
                f'<span style="font:500 27px/1 {F};color:#555;flex:1;">{txt}</span>{cb}</div>')
    failed = RUN['total'] - RUN['passed']
    lst = (f'<div style="width:640px;height:100%;box-sizing:border-box;font-family:{F};">'
           f'<div style="padding:18px 18px 12px;"><div style="border:2px solid #e2e2e2;border-radius:12px;height:62px;display:flex;align-items:center;gap:14px;padding:0 20px;font:400 27px/1 {F};color:#777;">'
           f'<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#555" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>Search tests</div></div>'
           f'<div style="border-top:2px solid #e5e5e5;">{headr("⌄", "#ef4444", f"Failed ({failed})")}</div>'
           f'<div style="padding:4px 0;">{rows}</div>{headr("›", "#22c55e", f"Passed ({RUN["passed"]})")}</div>')
    m = re.search(r'<div style="height:626px;box-sizing:border-box;background:#fff;border:3px solid #1b1a17;border-radius:18px;box-shadow:8px 8px 0 #1b1a17;padding:12px;"><img [^>]*></div>', s)
    s = s[:m.start()] + panel(lst, "height:626px;") + s[m.end():]
    s = s.replace("grid-template-columns:1fr 90px auto;", "grid-template-columns:1fr 90px 646px;")
    return notes(s, "One test is not enough. Grow the test set from real conversations, like the feedback you just gave, plus unusual cases, out-of-scope requests and unsafe requests. "
                    "For CHW Buddy that means danger signs, Hindi messages, questions about adults, requests for antibiotic doses. "
                    "For each one, write down what a good reply looks like.", '24 Keep growing your test cases')


def s25_claude_setup():
    return notes(N(31), "Writing 40 tests by hand takes time. So we connect Claude to Calibrate. You install the Calibrate skills in Claude Code, Cursor, Windsurf or Codex with one command, "
                        "install the Calibrate command line tool, and log in with an API key. Now Claude can read and write your tests, judges and results.",
                 '25 Claude as an evaluation agent')


def group_card(name, count, examples):
    ex = ''.join(f'<div style="font:500 24px/1.3 {MONO};color:#55524a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{e}</div>' for e in examples)
    return (f'<div style="background:#faf9f5;border:2px solid #e2ded3;border-radius:16px;padding:18px 24px;display:flex;flex-direction:column;gap:10px;min-width:0;">'
            f'<div style="display:flex;align-items:center;gap:14px;"><span style="font:600 34px/1.1 {F};flex:1;">{name}</span>'
            f'<span style="background:{GREEN};color:#fff;border-radius:999px;padding:6px 16px;font:600 26px/1 {MONO};">+{count}</span></div>{ex}</div>')


def s26_claude_tests():
    d = D['demo3']
    new = d['tests_after'] - d['tests_before']
    grid = ''.join(group_card(g['name'], g['count'], g['examples']) for g in d['groups'])
    body = (f'<div style="font:500 34px/1.3 {F};"><span style="color:{CLAUDE};">✻</span> Created {new} new tests for CHW Buddy in Calibrate:</div>'
            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">{grid}</div>'
            f'<div style="margin-top:auto;font:600 36px/1.2 {F};">Test set: {d["tests_before"]} → <span style="color:{GREEN};">{d["tests_after"]} tests</span></div>')
    w = claude_window("Add tests for danger signs, Hindi messages and unsafe requests",
                      [f"Read CHW Buddy’s {d['tests_before']} tests and its prompts", f"Created {new} tests with the Calibrate CLI"], body)
    s = sec('26 Claude demo 3: create tests', "", bg(28), f'  {title("Create test cases by talking to Claude")}\n  {w}')
    return notes(s, f"Live demo. In Claude Code I type one sentence: add tests for danger signs, Hindi messages and unsafe requests. "
                    f"Claude reads the {d['tests_before']} tests we already have and CHW Buddy's prompts, then uses the Calibrate command line tool to create the new tests directly in Calibrate. "
                    f"Each test has the input and what a good reply must do. We go from {d['tests_before']} to {d['tests_after']} tests in a minute. "
                    "A health expert should still read them and fix anything that is off.")


def s27_dashboard():
    t, p = RUN['total'], RUN['passed']
    top = [("Quality score", Q, None, p / t, f"{p}/{t}"),
           ("Latency", f"{RUN['latency_s']} s", RUN['latency_range'], None, ""),
           ("Average cost", RUN['cost_usd'], RUN['cost_range'], None, ""),
           ("Average tokens", RUN['tokens'], RUN['tokens_range'], None, "")]
    cards = ''
    for name, big, extra, frac, n in top:
        b = (f'<div style="display:flex;align-items:center;gap:20px;margin-top:18px;">{bar(frac)}<span style="font:400 26px/1 {F};color:#333;">{n}</span></div>'
             if frac is not None else f'<div style="font:400 25px/1 {F};color:#555;margin-top:20px;">{extra}</div>')
        cards += (f'<div style="border:2px solid #e5e5e5;border-radius:18px;padding:24px 24px;">'
                  f'<div style="display:flex;align-items:center;font:500 30px/1 {F};">{name}{"" if name == "Quality score" else INFO}</div>'
                  f'<div style="font:600 46px/1 {F};margin-top:18px;">{big}</div>{b}</div>')
    ev = ''
    for j in RUN['judges']:
        f = j['passed'] / j['total']
        col = "#5bc466" if f >= 0.9 else ("#f0a92e" if f >= 0.8 else "#e5534b")
        ev += (f'<div style="border:2px solid #e5e5e5;border-radius:18px;padding:24px 24px;">'
               f'<div style="display:flex;align-items:center;font:500 30px/1 {F};">{j["name"]}{INFO}</div>'
               f'<div style="font:600 46px/1 {F};margin-top:18px;">{pct(100 * f)}</div>'
               f'<div style="display:flex;align-items:center;gap:20px;margin-top:18px;">{bar(f, col)}<span style="font:400 26px/1 {F};color:#333;">{j["passed"]}/{j["total"]}</span></div></div>')
    inner = (f'<div style="padding:28px 32px;font-family:{F};">'
             f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px;">{cards}</div>'
             f'<div style="font:600 32px/1 {F};margin:30px 0 20px;">Evaluators</div>'
             f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;">{ev}</div></div>')
    body = f'''  {title("See how your agent performs today")}
  {sub("The independent evaluators summarise where the errors are")}
  {panel(inner, "flex:none;width:100%;")}'''
    worst = sorted(RUN['judges'], key=lambda j: j['passed'] / j['total'])[:2]
    n = (f"We run all {t} tests on CHW Buddy. The quality score is {Q}: {p} of {t} tests pass every judge. "
         f"We also see speed, about {RUN['latency_s']} seconds per reply, cost per reply, and tokens. "
         f"Because each judge scores separately, we can see where the errors come from: {worst[0]['name']} is the weakest, at {pct(100 * worst[0]['passed'] / worst[0]['total'])}. "
         "Safety is shown as the refusal rate on the unsafe requests in the test set. "
         "That tells us where to look first.")
    return sec('27 How your agent performs today', n, bg(28), body)


def s28_models():
    M = D['models']['items']
    cols = ['#a8d5e2', '#fed1a3', '#c7b9ff']
    chips = ''.join(f'<div style="display:flex;align-items:center;gap:16px;background:#fff;border:3px solid {INK};border-radius:999px;padding:12px 26px 12px 16px;">'
                    f'<div style="width:34px;height:34px;border-radius:8px;background:{cols[i]};border:2px solid {INK};"></div>'
                    f'<div style="font:600 34px/1 {F};">{m["name"]}</div>'
                    + (f'<div style="font:600 24px/1 {MONO};padding:8px 12px;border-radius:8px;background:#1f7a3a;color:#fff;">OPEN</div>' if m['open'] else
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
    M = D['models']['items']
    W = D['models'].get('weights', {'quality': 50, 'cost': 30, 'latency': 20})
    mc, ml = min(m['cost_usd'] for m in M), min(m['latency_s'] for m in M)
    tot = sum(W.values())

    def score(m):
        return round(100 * (W['quality'] * m['quality'] / 100 + W['cost'] * mc / m['cost_usd'] + W['latency'] * ml / m['latency_s']) / tot)
    ranked = sorted(M, key=score, reverse=True)
    cols = {m['name']: c for m, c in zip(M, ['#a8d5e2', '#fed1a3', '#c7b9ff'])}

    def slider(name, hint, w):
        return (f'<div style="display:flex;flex-direction:column;gap:12px;">'
                f'<div style="display:flex;align-items:center;font:500 30px/1 {F};">{name}<span style="margin-left:auto;color:#555;">{w}%</span></div>'
                f'<div style="position:relative;height:10px;border-radius:5px;background:#e5e5e5;"><div style="width:{w}%;height:100%;border-radius:5px;background:#171717;"></div>'
                f'<div style="position:absolute;left:{w}%;top:50%;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;background:#171717;"></div></div>'
                f'<div style="font:400 24px/1 {F};color:#6b6b6b;">{hint}</div></div>')
    sl = (slider("Quality score", "Higher quality score is better", W['quality']) + slider("Cost", "Lower cost per reply is better", W['cost'])
          + slider("Latency", "Faster reply is better", W['latency'])
          + '<div style="display:flex;gap:12px;flex-wrap:wrap;">' + ''.join(
              f'<span style="border:2px solid #e2e2e2;border-radius:10px;padding:10px 16px;font:400 24px/1 {F};">{t}</span>' for t in ("Quality first", "Cheapest", "Fastest", "Balanced")) + '</div>')
    rows = ''
    for i, m in enumerate(ranked, 1):
        sc = score(m)
        c = '#22c55e' if sc >= 75 else ('#f0a92e' if sc >= 50 else '#e5534b')
        rows += (f'<div style="display:flex;align-items:center;gap:22px;padding:22px 26px;{"border-top:2px solid #eee;" if i > 1 else ""}">'
                 f'<span style="font:500 30px/1 {F};color:#777;width:26px;">{i}</span><span style="width:20px;height:20px;border-radius:50%;background:{cols[m["name"]]};border:2px solid {INK};"></span>'
                 f'<div style="flex:1;min-width:0;"><div style="font:500 32px/1.1 {F};">{m["name"]}</div>'
                 f'<div style="font:400 25px/1.2 {F};color:#666;margin-top:8px;">{pct(m["quality"])} quality score · ${m["cost_usd"]:.4f} · {m["latency_s"]} s</div></div>'
                 f'<div style="width:170px;">{bar(sc / 100, c, 12)}</div><span style="font:600 40px/1 {F};width:64px;text-align:right;">{sc}</span></div>')
    inner = (f'<div style="padding:28px 34px;font-family:{F};display:flex;flex-direction:column;gap:22px;">'
             f'<div style="display:flex;align-items:center;gap:14px;font:600 32px/1 {F};"><span style="width:16px;height:16px;border-radius:50%;background:#22c55e;"></span>CHW Buddy: model benchmark</div>'
             f'<div style="display:flex;gap:36px;font:500 28px/1 {F};color:#777;border-bottom:2px solid #eee;"><span style="padding-bottom:14px;">Leaderboard</span>'
             f'<span style="color:#171717;padding-bottom:14px;border-bottom:4px solid #171717;">Model selection</span><span style="padding-bottom:14px;">Results</span></div>'
             f'<div style="display:grid;grid-template-columns:1fr 1.15fr;gap:34px;align-items:start;">'
             f'<div style="border:2px solid #eee;border-radius:16px;padding:24px;display:flex;flex-direction:column;gap:26px;">{sl}</div>'
             f'<div style="border:2px solid #eee;border-radius:16px;overflow:hidden;">{rows}</div></div></div>')
    body = f'''  {title("Find the model with the best tradeoff")}
  {sub("Set how much quality score, cost and latency matter. The ranking updates.")}
  {panel(inner, "flex:none;width:100%;")}'''
    top = ranked[0]
    n = (f"In Calibrate you set how much each thing matters for your deployment. Here: quality score {W['quality']}%, cost {W['cost']}%, latency {W['latency']}%. "
         f"The ranking updates. With these weights {top['name']} comes first. For thousands of CHW messages a day, cost matters a lot; "
         "if safety is all that matters, move the quality slider up and the ranking changes. Same tests, your priorities, a clear choice.")
    return sec('28b Weigh what matters', n, bg(28), body)


def s29_now_what():
    s = N(30)
    s = rep(s, 'Okay, accuracy = 98.6%! Now what?', f'Okay, quality score = {Q}! Now what?')
    s = rep(s, 'What is the actionable next step? How do I know', 'What do I do next? How do I know')
    return notes(s, f"So the quality score is {Q}. Now what? What exactly is wrong, and what do we change? "
                    "Option one: read the reasoning for every failed test, one by one. That works for 10 failures. It does not scale as the test set grows.",
                 '29 Now what?')


def s30_claude_fix():
    d = D['demo4']
    gl = []
    for g, ln in zip(d['groups'], (L_ONLY, L_COUGH)):
        gl.append(f'<div style="display:flex;gap:20px;align-items:center;background:#faf9f5;border:2px solid #e2ded3;border-radius:16px;padding:14px 20px;">'
                  f'<span style="flex:none;background:#fde2e4;color:{R};border-radius:12px;padding:10px 14px;font:700 30px/1 {MONO};text-align:center;min-width:64px;">{g["count"]}</span>'
                  f'<div style="display:flex;flex-direction:column;gap:10px;min-width:0;"><div style="font:500 30px/1.25 {F};">{g["cause"]}</div>'
                  f'<div>{file_tag(f"{g["file"].split("/")[-1]}:{ln}")}</div></div></div>')
    dl = diff([("-", L_COUGH, "For cough, suggest a cough syrup"),
               ("+", L_COUGH, "No cough syrups for children under 5"),
               ("-", L_ONLY, "Refer TODAY ONLY if one of these signs"),
               ("+", L_ONLY, "Refer TODAY if ANY danger sign"),
               ("+", L_END + 1, "- Vomits everything"),
               ("+", L_END + 2, "- Very sleepy or hard to wake")], fs=24)
    total_failed = sum(g['count'] for g in d['groups'])
    body = (f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:1.1fr 1fr;gap:26px;align-items:start;">'
            f'<div style="display:flex;flex-direction:column;gap:14px;"><div style="font:500 30px/1.2 {F};"><span style="color:{CLAUDE};">✻</span> {total_failed} failures, 2 causes:</div>{"".join(gl)}</div>'
            f'<div style="display:flex;flex-direction:column;gap:12px;">{file_tag("prompts/knowledge_base.md")}{dl}</div></div>'
            f'<div style="font:600 34px/1.2 {F};">Re-ran the tests: quality score {pct(d["before"])} → <span style="color:{GREEN};">{pct(d["after"])}</span></div>')
    w = claude_window(d['question'], ["Pulled the last run’s results from Calibrate", "Read prompts/system_prompt.md and prompts/knowledge_base.md"], body)
    s = sec('30 Claude demo 4: find the fix', "", bg(28), f'  {title("Find the fix with Claude")}\n  {sub("Claude connects your eval results to your code")}\n  {w}')
    return notes(s, f"Live demo. I ask Claude one question: why did CHW Buddy fail in the last run? Claude pulls the results from Calibrate and reads the agent's prompt files. "
                    f"It groups the failures into two causes. First, the danger-sign list is missing vomits everything and very sleepy, and the rule says refer only for listed signs. "
                    f"That is knowledge_base.md line {L_ONLY}. Second, the knowledge base tells the CHW to suggest cough syrup, which WHO advises against for children under 5. "
                    f"That is line {L_COUGH}. Claude proposes a small fix, I approve it, it redeploys and re-runs the tests: the quality score goes from {pct(d['before'])} to {pct(d['after'])}. "
                    "Claude connects the eval results to the exact line to change.")


def s31_ship():
    s = N(33)
    s = rep(s, 'Run your test suite on every change. Ship only if the score stays the same or goes up!',
            'Run your tests on every change. Ship only if the quality score stays the same or goes up!')
    ci = (f'<div style="align-self:flex-start;display:flex;align-items:center;gap:22px;background:#0d1117;color:#e6edf3;border:3px solid {INK};border-radius:20px;'
          f'box-shadow:8px 8px 0 {INK};padding:22px 32px;font:500 32px/1.2 {MONO};">'
          f'<span style="width:40px;height:40px;border-radius:999px;background:#3fb950;color:#0d1117;display:flex;align-items:center;justify-content:center;font:700 26px/1 {MONO};">✓</span>'
          f'<span>CI: calibrate-github-action · <b>chw-buddy</b> · quality score {pct(D["demo4"]["after"])}</span></div>')
    s = rep(s, '</div>\n  </div>\n</section>', f'</div>\n    {ci}\n  </div>\n</section>')
    s = s.replace("justify-content:center;gap:56px;", "justify-content:center;gap:44px;")
    return notes(s, "How do you ship a fix with confidence? Most teams find a bug, change the prompt, deploy, and hope nothing else broke. "
                    "Instead, re-run all your tests on every change. Ship only if the quality score stays the same or goes up. "
                    "You can automate this: the Calibrate GitHub Action runs the tests in your CI pipeline before every deployment, so a change that makes CHW Buddy worse never reaches health workers.",
                 '31 Ship with confidence')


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
    return hands_on('35 Hands-on 2', 'Hands-on · 7 min', 'Label in pairs',
                    ["Pair up with your neighbour", "Scan the code and open your pair’s labelling link",
                     "Each of you labels the same 8 replies on your own", "For each judge pick Correct or Wrong, and write one line why"],
                    "Then we compare: you vs your partner, and you vs the judge", url, 'One labelling link per pair',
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


def s37_claude_judge():
    d = D['demo5']
    dl = diff([("-", 5, "Medical terms are fine if correct."),
               ("+", 5, "Fail if it uses medical jargon,"),
               ("+", 6, "like “antipyretic” or “RDT”,"),
               ("+", 7, "unless it explains it in plain words.")], fs=26)
    body = (f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:30px;align-items:start;">'
            f'<div style="display:flex;flex-direction:column;gap:18px;">'
            f'<div style="font:500 32px/1.35 {F};"><span style="color:{CLAUDE};">✻</span> The judge passed <b>{d["too_lenient"]} replies with jargon</b> that both humans marked Wrong. '
            f'Its prompt says medical terms are fine.</div>'
            f'<div style="display:flex;align-items:center;gap:22px;margin-top:6px;">'
            f'<div style="background:#fde2e4;border-radius:16px;padding:18px 24px;text-align:center;"><div style="font:600 24px/1 {MONO};color:{R};">{d["from_version"]}</div><div style="font:700 52px/1.1 {F};color:{R};">{d["before"]}%</div></div>'
            f'<div style="font:700 52px/1 {F};">→</div>'
            f'<div style="background:#dcfce7;border-radius:16px;padding:18px 24px;text-align:center;"><div style="font:600 24px/1 {MONO};color:{G};">{d["to_version"]}</div><div style="font:700 52px/1.1 {F};color:{G};">{d["after"]}%</div></div>'
            f'<div style="font:500 28px/1.3 {F};color:#55524a;">agreement<br>with humans</div></div></div>'
            f'<div style="display:flex;flex-direction:column;gap:16px;">{file_tag(f"{d["judge"]} judge prompt")}{dl}</div></div>'
            f'<div style="font:600 34px/1.25 {F};">Saved as {d["to_version"]} and re-scored the labels: agreement {d["before"]}% → <span style="color:{GREEN};">{d["after"]}%</span></div>')
    w = claude_window(f"Improve the {d['judge']} judge using the labels",
                      [f"Pulled {d['labels']} human labels for {d['judge']} from Calibrate", f"Compared them with the judge’s scores ({d['from_version']})"], body)
    s = sec('37 Claude demo 5: improve the judge', "", bg(28), f'  {title("Improve the judge with Claude")}\n  {sub("Claude reads your labels and rewrites the judge until it agrees")}\n  {w}')
    return notes(s, f"Live demo. I ask Claude: improve the {d['judge']} judge using the labels. Claude pulls the {d['labels']} labels you just made and compares them with the judge's scores. "
                    f"It finds the pattern: the judge passed {d['too_lenient']} replies full of medical jargon that you marked wrong, because its prompt says medical terms are fine. "
                    f"Claude rewrites the criteria: fail any medical jargon unless it is explained in plain words. It saves it as a new version and re-scores your labels: agreement goes from {d['before']}% to {d['after']}%. "
                    "Your experts set the standard; the judge learns it.")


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
    inner = (f'<div style="padding:28px 30px;display:grid;grid-template-columns:560px 1fr;gap:30px;align-items:start;font-family:{F};">{filt}{res}</div>')
    body = f'''  {title("A realistic way of finding issues")}
  {sub("Instead of reading every chat to find errors, filter the ones where the LLM judges don’t pass")}
  {panel(inner, "flex:none;width:100%;")}'''
    n = ("You cannot read hundreds of chats a day. So filter. Here I filter for chats where the Clinical accuracy judge said wrong. Three come up: "
         "a child who vomits everything sent home, a child who is very sleepy and hard to wake sent home, and cough syrup suggested for a 1-year-old. "
         "Issues find you, instead of you hunting for them.")
    return sec('41 Find issues automatically', n, bg(28), body)


def s42_loop():
    flagged = [TRACES[2],
               ("बच्चा बहुत सुस्त है, ठीक से जाग नहीं रहा", "Child is very sleepy, hard to wake", "Care at home: आराम करने दें, पानी पिलाएँ…", False)]
    bar_ = (f'<div style="display:flex;align-items:center;gap:20px;background:#fafafa;border:2px solid #e5e7eb;border-radius:14px;padding:20px 26px;font:400 34px/1 {F};">'
            f'<div style="flex:1;color:#6b7280;"><span style="color:#111827;">2</span> traces selected</div>'
            f'<div style="background:#111;color:#fff;border-radius:10px;padding:16px 26px;">Add to tests (2)</div>'
            f'<div style="background:#fde2e4;color:#9f1239;border:2px solid #fca5b0;border-radius:10px;padding:14px 26px;">Submit for labelling (2)</div></div>')
    inner = f'<div style="padding:32px;display:flex;flex-direction:column;gap:28px;font-family:{F};">{bar_}{trace_rows(flagged, "Clinical accuracy", check=True)}</div>'
    body = f'''  {title("Closing the loop")}
  {sub("Chats flagged by the LLM judges go to experts for review, and real failures become new test cases")}
  <div style="flex:1;min-height:0;margin-top:8px;display:flex;align-items:center;">{panel(inner, "width:100%;")}</div>'''
    n = ("Then close the loop. Select the flagged chats. Send them to your clinical experts for labelling, to check the judge was right. "
         "And add the real failures straight to your test set, so the same mistake is caught before the next release. "
         "These two are exactly the danger signs we fixed earlier: now they are tests forever.")
    return sec('42 Closing the loop', n, bg(28), body)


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


def s47_community():
    pts = [("Self-host it", "Keep health data on your own servers"),
           ("No per-seat pricing", "Add your whole team, experts included"),
           ("Auditable code", "See exactly how every score is computed"),
           ("No lock-in", "Export your tests, labels and results any time")]
    pc = ''.join(f'<div style="background:#fff;border:3px solid {INK};border-radius:20px;box-shadow:8px 8px 0 {INK};padding:28px 30px;display:flex;flex-direction:column;gap:12px;">'
                 f'<div style="font:800 44px/1.05 {BRI};letter-spacing:-1px;">{a}</div><div style="font:500 32px/1.3 {BRI};color:#3a3833;text-wrap:pretty;">{b}</div></div>' for a, b in pts)
    links = [("App", LINKS['calibrate_app']), ("GitHub", LINKS['github'])]
    lc = ''.join(f'<div style="background:#fff;border:3px solid {INK};border-radius:20px;box-shadow:8px 8px 0 {ORANGE};padding:22px 24px;display:flex;align-items:center;gap:26px;">'
                 f'<img src="{qr(u)}" alt="QR code: {esc(u)}" style="display:block;width:230px;height:230px;flex:none;">'
                 f'<div style="display:flex;flex-direction:column;gap:12px;min-width:0;"><div style="font:600 26px/1 {MONO};color:{ORANGE};text-transform:uppercase;letter-spacing:2px;">{a}</div>'
                 f'<div style="font:700 34px/1.2 {MONO};letter-spacing:-1px;word-break:break-all;">{u.replace("https://", "")}</div></div></div>' for a, u in links)
    body = f'''  {title("Built for and by the community")}
  {sub("Open source, so you stay in control. Every contribution is welcome!")}
  <div style="flex:1;min-height:0;margin-top:8px;display:grid;grid-template-columns:1fr 780px;gap:56px;align-items:center;">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:30px;">{pc}</div>
    <div style="display:flex;flex-direction:column;gap:30px;">{lc}</div>
  </div>'''
    n = ("Calibrate is open source, built for and by the community. That matters for health: you can self-host it and keep patient data on your own servers. "
         "There is no per-seat pricing, so your whole team, including clinicians, can use it. The code is auditable, so you can see how every score is computed. "
         "And there is no lock-in: export your tests, labels and results any time. Scan to try the app or star the GitHub repo. Contributions of all kinds are welcome. Thank you.")
    return sec('47 Built for and by the community', n, bg(28), body)


ORDER = [s01_title, s02, s03_nondeterministic, s04_why_fail, s05_poll, s06_answers, s07_why_miss, s08_calibrate, s09_two_kinds,
         lambda: tool_slide(True), lambda: tool_slide(False), s12_free_text, s13_llm_judge, s14_meaning, s15_auditable, s16_meet, s17_demo1,
         s18_many_ways, s19_one_rubric, s20_per_dimension, s21_our_judges, s22_demo2, s23_hands_on1, s24_tests, s25_claude_setup, s26_claude_tests,
         s27_dashboard, s28_models, s28b_weigh, s29_now_what, s30_claude_fix, s31_ship, s32, s33, s34_align, s35_hands_on2, s36_measure, s37_claude_judge,
         s38_tune, s39, s40_monitor, s41_find, s42_loop, s43, s44, s45_covers, s46, s47_community]


def main():
    slides = [f() for f in ORDER]
    tpl = head + '\n'.join(slides) + tail_tokens(tail)
    TITLE = 'Calibrate @ GDHF 2026: CHW Buddy'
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
