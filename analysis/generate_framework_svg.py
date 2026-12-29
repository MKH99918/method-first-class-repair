"""Generate unified-style Overall Framework & Scope-Controlled Repair Workflow (Figure 1).

Visual idioms synthesized from the top reference papers:
- Color-coded modular pipeline zones & decision diamond (CodeSim Fig. 1, SEIDR Fig. 1)
- Explicit START / END anchors & feedback loop (SEIDR Fig. 1)
- Concrete class/method edit-scope micro-illustration (AgentCoder Fig. 1, CodeSim Fig. 2)
- Exact IST-Repair typography (DejaVu Sans) and colorblind-safe palette.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import re
import subprocess, shutil, os
import tempfile
import matplotlib
import pymupdf as fitz

ROOT_DIR = Path(__file__).resolve().parent.parent / "output" / "figures"
CHROME = os.environ.get('CHROME_PATH') or next((shutil.which(k) for k in ('google-chrome','chromium','chromium-browser','chrome','msedge') if shutil.which(k)),None)
if not CHROME:
    CHROME=next((str(p) for p in [Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Google/Chrome/Application/chrome.exe',Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')] if p.is_file()),None)

W, H = 980, 488
WIDTH_IN = 7.25
HEIGHT_IN = round(WIDTH_IN * H / W, 4)

# Exact palette shared across all 6 figures
INK = "#193851"
TEXT = "#172f46"
SUB = "#32465a"
GREY = "#607789"
BORDER_SOFT = "#cfd9e2"
ZONE_BG = "#f8fafc"
NEUTRAL_BG = "#f1f5f8"
ACCENT_BG = "#e6edf3"
BLUE = "#345e98"
BLUE_BG = "#eef3fb"
TEAL = "#00786c"
TEAL_BG = "#e4f5ef"
RUST = "#b34b24"
RUST_BG = "#fdf1ec"
PLUM = "#77568c"
PLUM_BG = "#f3eff7"


def render_inline_markup(s: str) -> str:
    out = []
    pos = 0
    for m in re.finditer(r"_\{([^}]+)\}", s):
        if m.start() > pos:
            out.append(escape(s[pos:m.start()]))
        sub = escape(m.group(1))
        out.append(f'<tspan dy="2.4" font-size="7.8" font-style="italic">{sub}</tspan><tspan dy="-2.4">&#8203;</tspan>')
        pos = m.end()
    if pos < len(s):
        out.append(escape(s[pos:]))
    return "".join(out)


def svg_text(x, y, text, size=11.0, color=TEXT, weight="normal", anchor="middle", style="normal", font="DejaVu Sans"):
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-family="{font}"',
        f'font-size="{size}"',
        f'fill="{color}"',
        f'text-anchor="{anchor}"',
    ]
    if weight != "normal":
        attrs.append(f'font-weight="{weight}"')
    if style != "normal":
        attrs.append(f'font-style="{style}"')
    return f'<text {" ".join(attrs)}>{render_inline_markup(text)}</text>'


def multiline_text(x, y_start, lines, line_h=14.0, size=10.0, color=SUB, weight="normal", anchor="middle"):
    out = []
    for idx, line in enumerate(lines):
        if isinstance(line, tuple):
            txt, col, st = line
            out.append(svg_text(x, y_start + idx * line_h, txt, size=size, color=col, weight=weight, anchor=anchor, style=st))
        else:
            out.append(svg_text(x, y_start + idx * line_h, line, size=size, color=color, weight=weight, anchor=anchor))
    return "\n    ".join(out)


def card(x, y, w, h, title, body_lines, stroke=INK, fill=NEUTRAL_BG, title_color=None,
         lw=1.15, dashed=False, badge=None, badge_bg=None, line_h=13.8, body_size=9.9):
    tc = title_color or stroke
    dash_attr = ' stroke-dasharray="5 3.5"' if dashed else ""
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" ry="6" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"{dash_attr}/>'
    ]
    if badge:
        bw = max(50, len(badge) * 5.2 + 13)
        bx = x + w - bw - 7
        by = y + 6.0
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="15.0" rx="3.5" fill="{badge_bg or stroke}"/>')
        parts.append(svg_text(bx + bw / 2, by + 10.6, badge, size=8.2, color="#ffffff", weight="bold"))
        parts.append(svg_text(x + 9, y + 18.2, title, size=11.0, color=tc, weight="bold", anchor="start"))
        parts.append(f'<line x1="{x+8}" y1="{y+25}" x2="{x+w-8}" y2="{y+25}" stroke="{stroke}" stroke-opacity="0.22" stroke-width="0.8"/>')
        parts.append(multiline_text(x + 9, y + 39.2, body_lines, line_h=line_h, size=body_size, color=SUB, anchor="start"))
    else:
        parts.append(svg_text(x + w / 2, y + 18.2, title, size=11.0, color=tc, weight="bold", anchor="middle"))
        parts.append(f'<line x1="{x+10}" y1="{y+24.8}" x2="{x+w-10}" y2="{y+24.8}" stroke="{stroke}" stroke-opacity="0.22" stroke-width="0.8"/>')
        parts.append(multiline_text(x + w / 2, y + 38.8, body_lines, line_h=line_h, size=body_size, color=SUB, anchor="middle"))
    return "  <g>\n    " + "\n    ".join(parts) + "\n  </g>"


def diamond(cx, cy, rx, ry, lines, stroke=INK, fill="#ffffff", lw=1.25):
    pts = f"{cx:.1f},{cy-ry:.1f} {cx+rx:.1f},{cy:.1f} {cx:.1f},{cy+ry:.1f} {cx-rx:.1f},{cy:.1f}"
    parts = [f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"/>']
    if len(lines) == 1:
        parts.append(svg_text(cx, cy + 3.4, lines[0], size=9.6, color=stroke, weight="bold"))
    else:
        parts.append(svg_text(cx, cy - 2.2, lines[0], size=9.4, color=stroke, weight="bold"))
        parts.append(svg_text(cx, cy + 9.4, lines[1], size=9.4, color=stroke, weight="bold"))
    return "  <g>\n    " + "\n    ".join(parts) + "\n  </g>"


def arrow_head(x, y, direction, color=GREY, size=6.2):
    half_w = size * 0.52
    if direction == "right":
        pts = f"{x:.1f},{y:.1f} {x-size:.1f},{y-half_w:.1f} {x-size:.1f},{y+half_w:.1f}"
    elif direction == "left":
        pts = f"{x:.1f},{y:.1f} {x+size:.1f},{y-half_w:.1f} {x+size:.1f},{y+half_w:.1f}"
    elif direction == "down":
        pts = f"{x:.1f},{y:.1f} {x-half_w:.1f},{y-size:.1f} {x+half_w:.1f},{y-size:.1f}"
    elif direction == "up":
        pts = f"{x:.1f},{y:.1f} {x-half_w:.1f},{y+size:.1f} {x+half_w:.1f},{y+size:.1f}"
    else:
        raise ValueError(direction)
    return f'    <polygon points="{pts}" fill="{color}"/>'


def ortho_arrow(points, direction, color=GREY, lw=1.25, dashed=False, head_size=6.2):
    pts = list(points)
    x_end, y_end = pts[-1]
    trim = head_size * 0.72
    if direction == "right":
        pts[-1] = (x_end - trim, y_end)
    elif direction == "left":
        pts[-1] = (x_end + trim, y_end)
    elif direction == "down":
        pts[-1] = (x_end, y_end - trim)
    elif direction == "up":
        pts[-1] = (x_end, y_end + trim)
    d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    dash_attr = ' stroke-dasharray="5 3.5"' if dashed else ""
    return (
        f'  <g>\n'
        f'    <path d="{d}" fill="none" stroke="{color}" stroke-width="{lw}" stroke-linejoin="round" stroke-linecap="butt"{dash_attr}/>\n'
        f'{arrow_head(x_end, y_end, direction, color=color, size=head_size)}\n'
        f'  </g>'
    )


def pill_label(cx, cy, text, color=GREY, bg="#ffffff", border=None, size=9.1, weight="normal", pad_x=14):
    pw = len(text) * 5.2 + pad_x
    ph = 16.0
    b_attr = f' stroke="{border}" stroke-width="0.75"' if border else ' stroke="none"'
    return (
        f'  <g>\n'
        f'    <rect x="{cx - pw/2:.1f}" y="{cy - ph/2:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="3.5" fill="{bg}"{b_attr}/>\n'
        f'    {svg_text(cx, cy + 3.1, text, size=size, color=color, weight=weight)}\n'
        f'  </g>'
    )


def build_svg():
    elems = []

    # 1. Stage Zone Containers
    zones = [
        (10, 58, 166, 344, "1. Draft Generation", INK, ZONE_BG, BORDER_SOFT),
        (190, 58, 180, 344, "2. Execution & Diagnosis", INK, ZONE_BG, BORDER_SOFT),
        (384, 58, 404, 344, "3. Scope-Controlled Repair Loop (Public Tests Only)", TEAL, "#f7fbfa", "#bdd8d3"),
        (816, 58, 154, 344, "4. Isolated Scoring", BLUE, "#f6f9fd", "#c5d4e8"),
    ]
    elems.append('  <g id="stage-zones">')
    for x, y, w, h, title, col, bg, bc in zones:
        elems.append(f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{bg}" stroke="{bc}" stroke-width="0.9"/>')
        elems.append("    " + svg_text(x + w / 2, 22, title, size=12.0, color=col, weight="bold"))
    elems.append('  </g>')

    # SEIDR-style START / END anchor pills
    elems.append('  <g id="start-end-anchors">')
    elems.append(f'    <rect x="65" y="65" width="56" height="15.5" rx="7.5" fill="{INK}"/>')
    elems.append("    " + svg_text(93, 76.0, "START", size=8.4, color="#ffffff", weight="bold"))
    elems.append(f'    <rect x="868" y="376" width="50" height="15.5" rx="7.5" fill="{BLUE}"/>')
    elems.append("    " + svg_text(893, 387.0, "END", size=8.4, color="#ffffff", weight="bold"))
    elems.append('  </g>')

    # Vertical dashed isolation boundary
    elems.append('  <g id="isolation-boundary">')
    elems.append(f'    <line x1="802" y1="8" x2="802" y2="462" stroke="{BLUE}" stroke-width="1.35" stroke-dasharray="5.5 4"/>')
    elems.append(pill_label(802, 470, "Public | Private boundary", color=BLUE, bg="#ffffff", border="#c5d4e8", size=8.9, weight="bold", pad_x=18))
    elems.append('  </g>')

    # 2. Stage 1: Draft Generation (x=20..166)
    elems.append('  <g id="stage-1-draft">')
    elems.append(card(
        20, 92, 146, 72,
        "Class Specification",
        [
            "Skeleton & docstrings",
            "Public test suite",
            ("RQ4: compact spec", GREY, "italic"),
        ],
        stroke=INK, fill=NEUTRAL_BG
    ))
    elems.append(card(
        20, 184, 146, 108,
        "Initial Draft A",
        [
            "LLM gen (≤2,048 tok)",
            "Retry 3,072 on limit",
            "Auto missing-import fix",
            "SHA-256 frozen (RQ1–3)",
            ("Incumbent (round 0)", GREY, "italic"),
        ],
        stroke=INK, fill=ACCENT_BG, lw=1.35
    ))
    elems.append(card(
        20, 314, 146, 74,
        "Token Baseline",
        [
            "Log draft cost T_{A}",
            "Repair cost R = T − T_{A}",
            ("Zero repair on pass", GREY, "italic"),
        ],
        stroke=GREY, fill="#ffffff", title_color=SUB, lw=1.0, dashed=True, line_h=14.2
    ))
    elems.append('  </g>')

    # 3. Stage 2: Execution & Diagnosis (x=200..360, w=160)
    elems.append('  <g id="stage-2-diagnosis">')
    elems.append(card(
        200, 68, 160, 56,
        "Public Test Runner",
        [
            "Isolated temp dir (60 s)",
            "Run public unit tests",
        ],
        stroke=INK, fill=NEUTRAL_BG, line_h=13.5
    ))
    # CodeSim / SEIDR-style decision diamond!
    elems.append(diamond(280, 158, 54, 21, ["All public", "tests pass?"], stroke=TEAL, fill="#ffffff", lw=1.3))
    elems.append(card(
        200, 198, 160, 82,
        "AST & Failure Diagnosis",
        [
            "Parse test names & trace",
            "Map failing method set F",
            "Parse Python class AST",
            "Compute scope |F|",
        ],
        stroke=INK, fill=NEUTRAL_BG, line_h=13.5
    ))
    elems.append(card(
        200, 300, 160, 88,
        "Continuation Gate",
        [
            "RQ1–3: <2 rds, <3,600 tok",
            "RQ4: + diagnostic stop &",
            "  dynamic repair budget",
            ("Stop → freeze incumbent", RUST, "italic"),
        ],
        stroke=RUST, fill=RUST_BG, lw=1.25, line_h=13.5
    ))
    elems.append('  </g>')

    # 4. Stage 3: Scope-Controlled Repair Loop (x=384..788)
    # Left sub-column: x=396..636 (w=240); Right sub-column: x=658..778 (w=120)
    elems.append('  <g id="stage-3-repair">')
    elems.append(card(
        396, 68, 240, 58,
        "Pre-Repair Plan",
        [
            "E: text plan (260 tok)",
            "F: SysML state + activity (2×220 tok)",
        ],
        stroke=PLUM, fill=PLUM_BG, lw=1.1, dashed=True, badge="RQ3: E / F", badge_bg=PLUM, line_h=13.4
    ))

    # Whole-Class Repair (B) + compact AgentCoder/CodeSim visual scope bar inside card!
    elems.append(card(
        396, 144, 240, 102,
        "Whole-Class Repair",
        [
            "Policy B, or Policy D fallback (|F| ≥ 3 or 0)",
            "Full class + failure summary (≤2,048 tok)",
        ],
        stroke=BLUE, fill=BLUE_BG, lw=1.25, badge="B / Fallback", badge_bg=BLUE, line_h=13.6
    ))
    # Visual code-scope strip inside Whole-Class card (y=210..238): all methods shaded blue = rewritten
    elems.append('    <g id="scope-strip-whole">')
    elems.append(f'      <rect x="405" y="211" width="222" height="26" rx="4" fill="#ffffff" stroke="#b9cbe4" stroke-width="0.8"/>')
    elems.append("      " + svg_text(412, 227, "class C:", size=8.6, color=BLUE, weight="bold", anchor="start"))
    for idx, mname in enumerate(["__init__", "m1()", "m2()", "m3()"]):
        bx = 458 + idx * 41
        elems.append(f'      <rect x="{bx}" y="215" width="37" height="18" rx="3" fill="#d7e4f7" stroke="{BLUE}" stroke-width="0.7"/>')
        elems.append("      " + svg_text(bx + 18.5, 227, mname, size=7.8, color=INK, weight="bold"))
    elems.append('    </g>')

    # Method-First Repair (D) + compact visual AST-splice scope bar inside card!
    elems.append(card(
        396, 262, 240, 128,
        "Method-First Repair",
        [
            "|F| ∈ {1, 2} & parseable AST (or 1 missing)",
            "Priority: __init__ → active → callees → errors",
            "Local prompt (≤520 / RQ4: 420) + AST splice",
        ],
        stroke=TEAL, fill=TEAL_BG, lw=1.45, badge="D / Local", badge_bg=TEAL, line_h=13.5
    ))
    # Visual code-scope strip inside Method-First card (y=354..382): only failing method patched, others frozen!
    elems.append('    <g id="scope-strip-local">')
    elems.append(f'      <rect x="405" y="355" width="222" height="26" rx="4" fill="#ffffff" stroke="#a7d2ca" stroke-width="0.8"/>')
    elems.append("      " + svg_text(412, 371, "class C:", size=8.6, color=TEAL, weight="bold", anchor="start"))
    slots = [("__init__", False), ("m1()", False), ("m2* fix", True), ("m3()", False)]
    for idx, (mname, active) in enumerate(slots):
        bx = 458 + idx * 41
        if active:
            elems.append(f'      <rect x="{bx}" y="359" width="39" height="18" rx="3" fill="{TEAL}" stroke="{TEAL}" stroke-width="0.8"/>')
            elems.append("      " + svg_text(bx + 19.5, 371, mname, size=7.6, color="#ffffff", weight="bold"))
        else:
            elems.append(f'      <rect x="{bx}" y="359" width="37" height="18" rx="3" fill="#f1f5f8" stroke="#bac6cf" stroke-width="0.7" stroke-dasharray="2.5 2"/>')
            elems.append("      " + svg_text(bx + 18.5, 371, mname, size=7.6, color=GREY))
    elems.append('    </g>')

    # Retest & Accept card
    elems.append(card(
        658, 160, 120, 144,
        "Retest & Accept",
        [
            "Run public tests",
            "on full class",
            "No regression on",
            "passed tests",
            "Keep only if",
            "failures drop",
            ("Else mark stalled", GREY, "italic"),
        ],
        stroke=INK, fill=NEUTRAL_BG, lw=1.25, line_h=14.0, body_size=9.8
    ))
    elems.append('  </g>')

    # 5. Stage 4: Isolated Scoring (x=816..970 -> inner x=826..960, w=134)
    elems.append('  <g id="stage-4-scoring">')
    elems.append(card(
        826, 142, 134, 110,
        "Score Once",
        [
            "Freeze final class",
            "Run private method",
            "& class tests once",
            "No feedback path",
            ("RQ4: 11/12 reuse", GREY, "italic"),
        ],
        stroke=BLUE, fill=BLUE_BG, lw=1.35, line_h=13.8, body_size=9.9
    ))
    elems.append(card(
        826, 276, 134, 86,
        "Paired Audit",
        [
            "Private pass Y_{is}",
            "Total & repair",
            "tokens (T_{is}, R_{is})",
            "Outcome & scope",
        ],
        stroke=BLUE, fill="#ffffff", lw=1.05, line_h=14.0, body_size=9.8
    ))
    elems.append('  </g>')

    # 6. Connectors & Highways (ZERO crossings!)
    elems.append('  <g id="connectors">')

    # START -> Spec -> Draft A -> Token Baseline
    elems.append(ortho_arrow([(93, 80.5), (93, 91)], "down", color=INK, lw=1.2, head_size=5.4))
    elems.append(ortho_arrow([(93, 164), (93, 183)], "down", color=GREY, lw=1.25))
    elems.append(ortho_arrow([(93, 292), (93, 313)], "down", color=GREY, lw=1.05, dashed=True))

    # Draft A -> Public Test Runner
    elems.append(ortho_arrow([(166, 232), (183, 232), (183, 96), (199, 96)], "right", color=INK, lw=1.3))

    # Public Test Runner -> Decision Diamond
    elems.append(ortho_arrow([(280, 124), (280, 136.5)], "down", color=INK, lw=1.25, head_size=5.6))

    # Decision Diamond YES (right point x=334, y=158 -> up along gutter x=366 -> top highway y=40 -> Score Once!)
    elems.append(ortho_arrow([(334, 158), (367, 158), (367, 40), (893, 40), (893, 141)], "down", color=TEAL, lw=1.3))
    elems.append(pill_label(350, 146, "Yes", color=TEAL, bg=ZONE_BG, size=8.9, weight="bold", pad_x=5))
    elems.append(pill_label(610, 40, "Public pass / draft timeout → bypass repair (keep incumbent)", color=TEAL, bg="#ffffff", border="#bdd8d3", size=9.1, weight="bold", pad_x=26))

    # Decision Diamond NO -> AST & Failure Diagnosis -> Continuation Gate
    elems.append(ortho_arrow([(280, 179), (280, 197)], "down", color=INK, lw=1.25, head_size=5.6))
    elems.append(pill_label(297, 188, "No", color=RUST, bg=ZONE_BG, size=8.9, weight="bold", pad_x=5))
    elems.append(ortho_arrow([(280, 280), (280, 299)], "down", color=INK, lw=1.25))

    # Gate -> Scope Router split at x=377
    elems.append(ortho_arrow([(360, 340), (395, 340)], "right", color=TEAL, lw=1.45))
    elems.append(ortho_arrow([(377, 340), (377, 195), (395, 195)], "right", color=BLUE, lw=1.25))
    elems.append(ortho_arrow([(377, 195), (377, 97), (395, 97)], "right", color=PLUM, lw=1.15, dashed=True))
    elems.append(ortho_arrow([(516, 126), (516, 143)], "down", color=PLUM, lw=1.15, dashed=True))
    elems.append(f'    <circle cx="377" cy="340" r="2.8" fill="{RUST}"/>')

    # Repair branches -> Retest & Accept
    elems.append(ortho_arrow([(636, 195), (657, 195)], "right", color=BLUE, lw=1.25))
    elems.append(ortho_arrow([(636, 286), (657, 286)], "right", color=TEAL, lw=1.45))

    # Retest & Accept -> Score Once (Pass)
    elems.append(ortho_arrow([(778, 192), (825, 192)], "right", color=TEAL, lw=1.45))
    elems.append(pill_label(802, 174, "Pass", color=TEAL, bg="#ffffff", border="#bdd8d3", size=8.9, weight="bold", pad_x=12))

    # Feedback Loop: Retest bottom (x=718, y=304) -> y=418 -> x=326 -> Gate bottom-right (x=326, y=389)
    elems.append(ortho_arrow([(718, 304), (718, 418), (326, 418), (326, 389)], "up", color=GREY, lw=1.3))
    elems.append(pill_label(522, 418, "Still failing → update diagnostics & stall state (next round)", color=SUB, bg="#ffffff", border=BORDER_SOFT, size=9.0, pad_x=20))

    # Stop / Budget Highway (below feedback loop, zero crossings):
    elems.append(ortho_arrow([(236, 388), (236, 446), (791, 446), (791, 228), (825, 228)], "right", color=RUST, lw=1.25, dashed=True))
    elems.append(pill_label(522, 446, "Max rounds, token budget, or RQ4 early stop → freeze retained incumbent", color=RUST, bg="#ffffff", border="#e9c8ba", size=9.0, pad_x=22))

    # Score Once -> Paired Audit -> END
    elems.append(ortho_arrow([(893, 252), (893, 275)], "down", color=BLUE, lw=1.25))
    elems.append(ortho_arrow([(893, 362), (893, 375)], "down", color=BLUE, lw=1.15, head_size=5.0))

    elems.append('  </g>')

    return f'''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH_IN}in" height="{HEIGHT_IN}in" viewBox="0 0 {W} {H}">
  <title>Overall Framework and Scope-Controlled Iterative Repair Workflow</title>
  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>
{chr(10).join(elems)}
</svg>
'''


def svg_to_pdf_chrome(svg_path: Path, pdf_path: Path):
    ttf_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    reg_uri = (ttf_dir / "DejaVuSans.ttf").as_uri()
    bold_uri = (ttf_dir / "DejaVuSans-Bold.ttf").as_uri()
    obl_uri = (ttf_dir / "DejaVuSans-Oblique.ttf").as_uri()

    svg_content = svg_path.read_text(encoding="utf-8")
    if svg_content.startswith("<?xml"):
        svg_content = svg_content.split("?>", 1)[1].strip()

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
@font-face {{ font-family: 'DejaVu Sans'; src: url('{reg_uri}') format('truetype'); font-weight: 400; font-style: normal; }}
@font-face {{ font-family: 'DejaVu Sans'; src: url('{bold_uri}') format('truetype'); font-weight: 700; font-style: normal; }}
@font-face {{ font-family: 'DejaVu Sans'; src: url('{obl_uri}') format('truetype'); font-weight: 400; font-style: italic; }}
@page {{ size: {WIDTH_IN}in {HEIGHT_IN}in; margin: 0; }}
html, body {{ margin: 0; padding: 0; width: {WIDTH_IN}in; height: {HEIGHT_IN}in; overflow: hidden; background: #ffffff; }}
svg {{ display: block; width: {WIDTH_IN}in; height: {HEIGHT_IN}in; }}
</style></head><body>{svg_content}</body></html>"""

    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "fig.html"
        html_path.write_text(html, encoding="utf-8")
        cmd = [
            str(CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={html_path.parent / 'profile'}", "--disable-background-networking", "--no-first-run",
            "--no-pdf-header-footer", "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path}", html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(f"Chrome PDF export failed: {res.stderr}")


if __name__ == "__main__":
    svg_path = ROOT_DIR / "SVG" / "fig1-framework.svg"
    pdf_path = ROOT_DIR / "PDF" / "fig1-framework.pdf"
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    svg_path.write_text(build_svg(), encoding="utf-8")
    if not CHROME:
        print("Figure 1 SVG rebuilt. Set CHROME_PATH for PDF export. Archived PDF in figures/PDF.")
        raise SystemExit(0)
    svg_to_pdf_chrome(svg_path, pdf_path)
    pdf_doc = fitz.open(str(pdf_path))
    print(f"fig1-framework OK: {pdf_doc[0].rect}, fonts={[f[3] for f in pdf_doc[0].get_fonts()]}")
