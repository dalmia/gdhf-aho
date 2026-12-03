# Shared building blocks for the GDHF CHW Buddy deck, in the Nudge-talk look.
# The Calibrate-UI pieces (chat, chip, evaluator, tool_call, expected, two_col) are calib_ui2.py from the GDHF J-PAL
# repo, adapted to draw at 1:1 on the slide with larger text instead of being scaled down from screenshot size.
# Calibrate-UI panels are drawn 1:1 on the 1920x1080 canvas (no scaling), with large text.
import html as _h

BRI = "'Bricolage Grotesque','Noto Sans Devanagari',sans-serif"
MONO = "'IBM Plex Mono',monospace"
F = "'Geist','Noto Sans','Noto Sans Devanagari',-apple-system,sans-serif"
INK, CREAM, BLUE, ORANGE, GREEN, RED, YELLOW = "#1b1a17", "#f6f3ea", "#1f5fd1", "#b44a06", "#1a7f37", "#c62828", "#ffd84d"
G, R = "#16a34a", "#dc2626"


def bg(gap=28, extra=""):
    return ("box-sizing:border-box;padding:84px 120px 90px;display:flex;flex-direction:column;gap:%dpx;"
            "background-color:#f6f3ea;background-image:linear-gradient(rgba(27,26,23,.07) 2px,transparent 2px),"
            "linear-gradient(90deg,rgba(27,26,23,.07) 2px,transparent 2px);background-size:60px 60px;"
            "color:#1b1a17;font-family:'Bricolage Grotesque',sans-serif;%s" % (gap, extra))


BLUE_BG = ("box-sizing:border-box;padding:96px 120px;display:flex;flex-direction:column;justify-content:center;gap:48px;"
           "background:#1f5fd1;color:#fff;font-family:'Bricolage Grotesque',sans-serif;")


def esc(s):
    return _h.escape(s, quote=True)


def sec(label, notes, style, body):
    return f'<section data-label="{esc(label)}" data-speaker-notes="{esc(notes)}" style="{style}">\n{body}\n</section>'


def title(t, size=96):
    return f'<div style="font:800 {size}px/1.02 {BRI};letter-spacing:-3px;">{t}</div>'


def sub(t):
    return f'<div style="font:500 44px/1.3 {BRI};text-wrap:pretty;">{t}</div>'


def hl(t, bgc=YELLOW, color=INK):
    return f'<span style="background:{bgc};color:{color};padding:0 12px;">{t}</span>'


def panel(inner, extra=""):
    return (f'<div style="background:#fff;border:3px solid {INK};border-radius:18px;box-shadow:8px 8px 0 {INK};'
            f'box-sizing:border-box;overflow:hidden;{extra}">{inner}</div>')


def pill(t, bgc=INK, color="#fff", size=28):
    return (f'<span style="display:inline-block;background:{bgc};color:{color};border-radius:999px;padding:10px 22px;'
            f'font:600 {size}px/1 {MONO};white-space:nowrap;">{t}</span>')


def translation(t, size=28):
    return (f'<div style="display:flex;align-items:baseline;gap:14px;font:500 {size}px/1.3 {F};color:#5b5850;">'
            f'<span style="flex:none;background:{INK};color:{CREAM};border-radius:999px;padding:5px 12px;font:600 {size-8}px/1 {MONO};">EN</span>'
            f'<span style="font-style:italic;">{t}</span></div>')


# ---------- Calibrate UI pieces (1:1) ----------

def ulabel(t, right=False, mark=None, fs=28):
    b = ""
    if mark == "ok":
        b = f'<span style="display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;background:#dcfce7;color:{G};font-size:20px;margin-left:12px;">✓</span>'
    elif mark == "bad":
        b = f'<span style="display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;background:#fde2e4;color:{R};font-size:20px;margin-left:12px;">✕</span>'
    al = "flex-end" if right else "flex-start"
    return f'<div style="align-self:{al};display:flex;align-items:center;font:500 {fs}px/1.2 {F};color:#171717;">{t}{b}</div>'


def bubble(t, user=False, fs=32, tr=None, maxw=None):
    bgc = "#f3f3f3" if user else "#fff"
    al = "flex-end" if user else "flex-start"
    mw = maxw or ("88%" if user else "94%")
    trh = ""
    if tr:
        trh = f'<div style="margin-top:10px;font:italic 400 {fs-6}px/1.35 {F};color:#6b6b6b;">{tr}</div>'
    return (f'<div style="align-self:{al};max-width:{mw};box-sizing:border-box;background:{bgc};border:2px solid #e5e5e5;'
            f'border-radius:22px;padding:16px 24px;font:400 {fs}px/1.4 {F};color:#171717;">{t}{trh}</div>')


def chat(turns, fs=32, gap=12):
    """turns: (role, text, mark, translation)"""
    out = []
    for t in turns:
        role, text, mark = t[0], t[1], t[2]
        tr = t[3] if len(t) > 3 else None
        if role == "user":
            out += [ulabel("User", right=True, fs=fs - 4), bubble(text, user=True, fs=fs, tr=tr)]
        else:
            if mark:
                bar = G if mark == "ok" else R
                out.append(f'<div style="display:flex;flex-direction:column;gap:{gap}px;border-left:7px solid {bar};padding-left:22px;">'
                           f'{ulabel("Agent", mark=mark, fs=fs - 4)}{bubble(text, fs=fs, tr=tr)}</div>')
            else:
                out += [ulabel("Agent", fs=fs - 4), bubble(text, fs=fs, tr=tr)]
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px;">{"".join(out)}</div>'


def chip(kind, text, fs=26):
    st = {"ok": f"background:#dcfce7;color:{G};", "bad": f"background:#fde2e4;color:{R};",
          "hide": "background:#faf5ff;color:#7e22ce;border:2px solid #d8b4fe;",
          "see": "background:#e6f0fa;color:#1e4f80;border:2px solid #a8c6e6;",
          "ver": "background:#fff;color:#333;border:2px solid #e2e2e2;"}[kind]
    if kind == "ver":
        fs = fs - 6
    return f'<span style="display:inline-flex;align-items:center;gap:8px;border-radius:8px;padding:6px 12px;font:500 {fs}px/1.2 {F};white-space:nowrap;{st}">{text}</span>'


def blk(t, fs=22):
    return (f'<span style="align-self:flex-start;background:#171717;color:#fff;border-radius:8px;padding:7px 12px;'
            f'font:700 {fs}px/1 {MONO};letter-spacing:2px;">{t}</span>')


def evaluator(name, ok, desc=None, criteria=None, reasoning=None, word=None, ver="v1", open_=False, fs=30, stretch=False, toggle=True):
    bgc, bd = ("#e9f8ee", "#8fdcaa") if ok else ("#fde6e7", "#f4a4a8")
    w = word or ("Pass" if ok else "Fail")
    res = chip("ok", "✓ " + w) if ok else chip("bad", "✕ " + w)
    tog = (chip("hide", "Hide reasoning ⌃") if open_ else chip("see", "See reasoning ⌄")) if toggle else ""
    body = ""
    if open_:
        body = f'<div style="height:2px;background:{bd};opacity:.6;margin:2px 0;"></div>'
        if criteria:
            body += f'{blk("<span>{</span><span>{</span>criteria<span>}</span><span>}</span>")}<div style="font:400 {fs}px/1.35 {F};">{criteria}</div>'
        if reasoning:
            body += f'{blk("REASONING")}<div style="font:400 {fs}px/1.4 {F};">{reasoning}</div>'
    grow = "flex:1;" if stretch else ""
    d = f'<div style="font:400 {fs-4}px/1.35 {F};color:#4a4a4a;">{desc}</div>' if desc else ""
    return (f'<div style="{grow}background:{bgc};border:2px solid {bd};border-radius:20px;padding:20px 24px;display:flex;flex-direction:column;gap:12px;">'
            f'<div style="display:flex;align-items:center;gap:12px;"><div style="display:flex;align-items:center;gap:12px;flex:1;font:500 {fs+2}px/1.2 {F};">{name}{chip("ver", ver)}</div>'
            f'<div style="display:flex;gap:10px;flex:none;">{res}{tog}</div></div>{d}{body}</div>')


def box(ok):
    c = G if ok else R
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:7px;background:{c};color:#fff;font-size:22px;flex:none;">{"✓" if ok else "✕"}</span>'


def tool_call(name, js, ok, fs=28):
    bar = G if ok else R
    return (f'<div style="display:flex;flex-direction:column;gap:12px;border-left:7px solid {bar};padding-left:22px;">'
            f'{ulabel("Agent Tool Call", mark="ok" if ok else "bad", fs=fs)}'
            f'<div style="background:#f3f3f3;border:2px solid #ebebeb;border-radius:22px;padding:18px 22px;display:flex;flex-direction:column;gap:14px;">'
            f'<div style="font:500 {fs+2}px/1 {F};">{name}</div>'
            f'<div style="background:#fff;border:2px solid #e5e5e5;border-radius:14px;padding:14px 20px;font:400 {fs}px/1.45 {MONO};white-space:pre;">{js}</div></div></div>')


def expected(name, fields, fs=28):
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:16px;"><div style="flex:none;width:120px;font:400 {fs}px/1 {F};">{k}</div>'
        f'<div style="flex:1;background:#fff;border:2px solid #e5e5e5;border-radius:12px;padding:12px 18px;font:400 {fs}px/1.2 {F};">{v}</div></div>'
        for k, v in fields)
    return (f'<div style="font:500 {fs}px/1.2 {F};">Expected Tool Calls</div>'
            f'<div style="background:#f3f3f3;border:2px solid #ebebeb;border-radius:22px;padding:18px 22px;display:flex;flex-direction:column;gap:14px;">'
            f'<div style="font:500 {fs+2}px/1 {F};">{name}</div>{rows}</div>')


def two_col(left, right, split="1fr 1fr", height=None, lpad="28px 36px", rpad="28px 32px"):
    h = f"height:{height}px;" if height else ""
    return (f'<div style="display:grid;grid-template-columns:{split};{h}box-sizing:border-box;">'
            f'<div style="padding:{lpad};display:flex;flex-direction:column;gap:16px;border-right:4px solid #ececec;overflow:hidden;min-width:0;">{left}</div>'
            f'<div style="padding:{rpad};display:flex;flex-direction:column;gap:18px;overflow:hidden;min-width:0;">{right}</div></div>')


def bar(frac, color="#5bc466", h=12):
    return (f'<div style="flex:1;height:{h}px;border-radius:{h//2}px;background:#eee;overflow:hidden;">'
            f'<div style="width:{frac*100:.1f}%;height:100%;background:{color};border-radius:{h//2}px;"></div></div>')


INFO = '<span style="display:inline-flex;width:28px;height:28px;border:2.5px solid #888;border-radius:50%;align-items:center;justify-content:center;font:600 17px/1 sans-serif;color:#888;margin-left:12px;flex:none;">i</span>'


# ---------- Claude Code style window ----------

CLAUDE = "#d97757"


def claude_window(prompt, steps, body, subtitle="chw-buddy"):
    dots = "".join(f'<span style="width:18px;height:18px;border-radius:50%;background:{c};"></span>' for c in ("#ff5f57", "#febc2e", "#28c840"))
    st = "".join(f'<div style="display:flex;align-items:center;gap:16px;font:400 28px/1.2 {F};color:#8a877e;">'
                 f'<span style="color:#b9b5aa;font-size:22px;">●</span>{s}<span style="color:#b9b5aa;">›</span></div>' for s in steps)
    return (f'<div style="flex:1;min-height:0;background:#fff;border:3px solid {INK};border-radius:22px;box-shadow:8px 8px 0 {INK};'
            f'display:flex;flex-direction:column;overflow:hidden;">'
            f'<div style="flex:none;height:60px;background:#f0eee6;border-bottom:2px solid #e2ded3;display:flex;align-items:center;gap:12px;padding:0 26px;">{dots}'
            f'<span style="flex:1;text-align:center;font:500 24px/1 {MONO};color:#6f6c63;margin-right:80px;"><span style="color:{CLAUDE};">✻</span> Claude Code · {subtitle}</span></div>'
            f'<div style="flex:1;min-height:0;padding:24px 44px 26px;display:flex;flex-direction:column;gap:18px;font:400 32px/1.35 {F};color:#1f1e1b;">'
            f'<div style="display:flex;align-items:center;gap:18px;background:#f4f2ec;border:2px solid #e6e2d8;border-radius:16px;padding:16px 24px;">'
            f'<span style="font:600 34px/1 {MONO};color:#9a968c;">&gt;</span><span style="font:500 36px/1.3 {F};">{prompt}</span></div>'
            f'<div style="display:flex;flex-direction:column;gap:8px;padding-left:6px;">{st}</div>'
            f'{body}</div></div>')


def file_tag(t):
    return (f'<span style="display:inline-block;background:#f4f2ec;border:2px solid #dcd7ca;border-radius:10px;padding:6px 14px;'
            f'font:500 26px/1.2 {MONO};color:#3d3b35;white-space:nowrap;">{t}</span>')


def diff(lines, fs=26):
    """lines: (kind, lineno, text) with kind in '-', '+', ' ' """
    out = []
    for k, n, t in lines:
        bgc, c = {"-": ("#fdecec", "#a4262c"), "+": ("#e7f6ea", "#17692e"), " ": ("#fff", "#55524a")}[k]
        out.append(f'<div style="display:grid;grid-template-columns:48px 28px 1fr;gap:8px;background:{bgc};padding:5px 14px;font:500 {fs}px/1.35 {MONO};color:{c};">'
                   f'<span style="color:#9a968c;text-align:right;">{n}</span><span>{"" if k == " " else k}</span><span style="white-space:pre-wrap;">{t}</span></div>')
    return f'<div style="border:2px solid #e2ded3;border-radius:14px;overflow:hidden;display:flex;flex-direction:column;">{"".join(out)}</div>'
