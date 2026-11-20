#!/usr/bin/env python3
"""Generates Teleflow's built-in sticker packs.

Every sticker is drawn here as plain SVG (original artwork, no third-party
assets) and rendered to a 512x512 transparent PNG with `rsvg-convert`
(`brew install librsvg`).

    python3 tool/stickers/generate_stickers.py      # run from frontend/

Output: assets/stickers/<pack>/<id>.png
The pack/id list must match lib/features/chat/domain/stickers/sticker_catalog.dart.
"""

import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "stickers"))
SIZE = 512

LINE = "#4a3530"   # soft dark-brown line used by the cozy pack
FACE = "#3b2a1e"   # facial features on the blob pack
PINK = "#ff9eb0"
RED = "#ff4d6d"
TEAR = "#7cc8ff"
FONT = "'Arial Rounded MT Bold', 'Nunito', 'Arial Black', sans-serif"


# ───────────────────────── shared drawing helpers ─────────────────────────

def svg_doc(body, defs="", outline=11):
    """Wraps a drawing in the sticker frame: white die-cut edge + soft shadow."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">
<defs>
  <filter id="die" x="-15%" y="-15%" width="130%" height="130%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="{outline}" result="fat"/>
    <feFlood flood-color="#ffffff"/>
    <feComposite in2="fat" operator="in" result="edge"/>
    <feGaussianBlur in="fat" stdDeviation="7" result="blur"/>
    <feOffset in="blur" dy="6" result="drop"/>
    <feFlood flood-color="#000000" flood-opacity="0.22"/>
    <feComposite in2="drop" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="edge"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  {defs}
</defs>
<g filter="url(#die)">
{body}
</g>
</svg>"""


def g(content, x=0, y=0, s=1.0, rot=0, flip=False):
    sx = -s if flip else s
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sx},{s})">{content}</g>'


def heart(cx, cy, size, color=RED, rot=0, stroke=None):
    st = f' stroke="{stroke}" stroke-width="{7/size:.3f}"' if stroke else ""
    return (f'<path transform="translate({cx},{cy}) rotate({rot}) scale({size})" '
            f'd="M0 -0.25 C-0.25 -0.62 -0.78 -0.48 -0.78 -0.05 C-0.78 0.32 -0.32 0.56 0 0.82 '
            f'C0.32 0.56 0.78 0.32 0.78 -0.05 C0.78 -0.48 0.25 -0.62 0 -0.25Z" fill="{color}"{st}/>')


def sparkle(cx, cy, r, color="#ffd23f"):
    k = r * 0.28
    return (f'<path d="M{cx} {cy-r} Q{cx+k} {cy-k} {cx+r} {cy} Q{cx+k} {cy+k} {cx} {cy+r} '
            f'Q{cx-k} {cy+k} {cx-r} {cy} Q{cx-k} {cy-k} {cx} {cy-r}Z" fill="{color}"/>')


def text(t, x, y, size, color, rot=0, stroke="#ffffff"):
    return (f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" text-anchor="middle" '
            f'font-family="{FONT}" font-weight="900" font-size="{size}" fill="{color}" '
            f'stroke="{stroke}" stroke-width="{size*0.22:.1f}" stroke-linejoin="round" '
            f'paint-order="stroke">{t}</text>')


def confetti(seed, n, box, colors=("#ff6b6b", "#ffd23f", "#4dabf7", "#69db7c", "#b197fc", "#ff9eb0")):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        c = colors[i % len(colors)]
        rot = rnd.uniform(0, 180)
        if i % 3 == 0:
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(6,9):.1f}" fill="{c}"/>')
        else:
            out.append(f'<rect x="{x-9:.0f}" y="{y-4:.0f}" width="18" height="8" rx="3" fill="{c}" '
                       f'transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
    return "".join(out)


def zzz(x, y, color="#7b8cde"):
    return (text("z", x, y, 44, color, -12) + text("z", x + 34, y - 36, 58, color, -12)
            + text("Z", x + 76, y - 84, 76, color, -12))


def anger(cx, cy, r=26, color="#ff3b3b"):
    parts = []
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        parts.append(f'<path d="M{px - r*0.45*math.cos(a+1.57):.1f} {py - r*0.45*math.sin(a+1.57):.1f} '
                     f'Q{cx + math.cos(a)*r*0.12:.1f} {cy + math.sin(a)*r*0.12:.1f} '
                     f'{px + r*0.45*math.cos(a+1.57):.1f} {py + r*0.45*math.sin(a+1.57):.1f}" '
                     f'fill="none" stroke="{color}" stroke-width="{r*0.28:.1f}" stroke-linecap="round"/>')
    return "".join(parts)


def sweat(cx, cy, s=1.0):
    return (f'<path transform="translate({cx},{cy}) scale({s})" d="M0 -26 C10 -10 18 2 18 12 '
            f'A18 18 0 0 1 -18 12 C-18 2 -10 -10 0 -26Z" fill="{TEAR}"/>'
            f'<ellipse cx="{cx-6*s}" cy="{cy+8*s}" rx="{4*s}" ry="{7*s}" fill="#fff" opacity=".7"/>')


def motion(cx, cy, ang, color=LINE):
    out = []
    for i, off in enumerate((-20, 0, 20)):
        a = math.radians(ang + off)
        r0, r1 = 0, 26 - abs(off) * 0.3
        out.append(f'<line x1="{cx + math.cos(a)*r0:.1f}" y1="{cy + math.sin(a)*r0:.1f}" '
                   f'x2="{cx + math.cos(a)*r1:.1f}" y2="{cy + math.sin(a)*r1:.1f}" stroke="{color}" '
                   f'stroke-width="6" stroke-linecap="round"/>')
    return "".join(out)


# ───────────────────────── faces (shared by all packs) ─────────────────────────

def eyes(kind, gap, y, ink, s=1.0):
    out = []
    for side in (-1, 1):
        x = side * gap
        if kind == "dot":
            out.append(f'<ellipse cx="{x}" cy="{y}" rx="{9*s}" ry="{11*s}" fill="{ink}"/>'
                       f'<circle cx="{x+3*s}" cy="{y-4*s}" r="{3*s}" fill="#fff"/>')
        elif kind == "big":
            out.append(f'<ellipse cx="{x}" cy="{y}" rx="{15*s}" ry="{18*s}" fill="{ink}"/>'
                       f'<circle cx="{x+5*s}" cy="{y-7*s}" r="{6*s}" fill="#fff"/>'
                       f'<circle cx="{x-5*s}" cy="{y+7*s}" r="{3*s}" fill="#fff"/>')
        elif kind == "happy":
            out.append(f'<path d="M{x-13*s} {y+5*s} Q{x} {y-12*s} {x+13*s} {y+5*s}" fill="none" '
                       f'stroke="{ink}" stroke-width="{7*s}" stroke-linecap="round"/>')
        elif kind == "closed":
            out.append(f'<path d="M{x-13*s} {y-2*s} Q{x} {y+9*s} {x+13*s} {y-2*s}" fill="none" '
                       f'stroke="{ink}" stroke-width="{7*s}" stroke-linecap="round"/>')
        elif kind == "squeeze":
            d = side * -1
            out.append(f'<path d="M{x+d*12*s} {y-10*s} L{x-d*10*s} {y} L{x+d*12*s} {y+10*s}" fill="none" '
                       f'stroke="{ink}" stroke-width="{7*s}" stroke-linecap="round" stroke-linejoin="round"/>')
        elif kind == "heart":
            out.append(heart(x, y - 2 * s, 24 * s, RED))
        elif kind == "wide":
            out.append(f'<circle cx="{x}" cy="{y}" r="{17*s}" fill="#fff" stroke="{ink}" stroke-width="{5*s}"/>'
                       f'<circle cx="{x}" cy="{y}" r="{6*s}" fill="{ink}"/>')
        elif kind == "angry":
            out.append(f'<ellipse cx="{x}" cy="{y+3*s}" rx="{8*s}" ry="{9*s}" fill="{ink}"/>'
                       f'<line x1="{x - side*14*s}" y1="{y-10*s}" x2="{x + side*12*s}" y2="{y-24*s}" '
                       f'stroke="{ink}" stroke-width="{7*s}" stroke-linecap="round"/>')
        elif kind == "sad":
            out.append(f'<ellipse cx="{x}" cy="{y+2*s}" rx="{9*s}" ry="{11*s}" fill="{ink}"/>'
                       f'<circle cx="{x+3*s}" cy="{y-2*s}" r="{3*s}" fill="#fff"/>'
                       f'<line x1="{x - side*12*s}" y1="{y-26*s}" x2="{x + side*10*s}" y2="{y-15*s}" '
                       f'stroke="{ink}" stroke-width="{6*s}" stroke-linecap="round"/>')
        elif kind == "wink":
            if side < 0:
                out.append(f'<ellipse cx="{x}" cy="{y}" rx="{9*s}" ry="{11*s}" fill="{ink}"/>'
                           f'<circle cx="{x+3*s}" cy="{y-4*s}" r="{3*s}" fill="#fff"/>')
            else:
                out.append(f'<path d="M{x-13*s} {y+3*s} Q{x} {y-10*s} {x+13*s} {y+3*s}" fill="none" '
                           f'stroke="{ink}" stroke-width="{7*s}" stroke-linecap="round"/>')
    return "".join(out)


def mouth(kind, y, ink, s=1.0):
    if kind == "w":
        return (f'<path d="M{-14*s} {y} Q{-7*s} {y+10*s} 0 {y} Q{7*s} {y+10*s} {14*s} {y}" fill="none" '
                f'stroke="{ink}" stroke-width="{6*s}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "smile":
        return (f'<path d="M{-13*s} {y} Q0 {y+14*s} {13*s} {y}" fill="none" stroke="{ink}" '
                f'stroke-width="{6*s}" stroke-linecap="round"/>')
    if kind == "open":
        return (f'<path d="M{-18*s} {y-2*s} Q0 {y+34*s} {18*s} {y-2*s}Z" fill="#8a3b3b" stroke="{ink}" '
                f'stroke-width="{5*s}" stroke-linejoin="round"/>'
                f'<ellipse cx="0" cy="{y+13*s}" rx="{8*s}" ry="{5*s}" fill="#ff8f9f"/>')
    if kind == "o":
        return f'<ellipse cx="0" cy="{y+4*s}" rx="{7*s}" ry="{9*s}" fill="{ink}"/>'
    if kind == "O":
        return (f'<ellipse cx="0" cy="{y+8*s}" rx="{14*s}" ry="{19*s}" fill="#8a3b3b" stroke="{ink}" '
                f'stroke-width="{5*s}"/>')
    if kind == "frown":
        return (f'<path d="M{-13*s} {y+8*s} Q0 {y-6*s} {13*s} {y+8*s}" fill="none" stroke="{ink}" '
                f'stroke-width="{6*s}" stroke-linecap="round"/>')
    if kind == "wobble":
        return (f'<path d="M{-18*s} {y+6*s} q{4.5*s} {-8*s} {9*s} 0 t{9*s} 0 t{9*s} 0 t{9*s} 0" fill="none" '
                f'stroke="{ink}" stroke-width="{6*s}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "flat":
        return (f'<line x1="{-10*s}" y1="{y+4*s}" x2="{12*s}" y2="{y}" stroke="{ink}" '
                f'stroke-width="{6*s}" stroke-linecap="round"/>')
    if kind == "kiss":
        return (f'<path d="M{-4*s} {y-6*s} q{12*s} {4*s} 0 {8*s} q{12*s} {4*s} 0 {9*s}" fill="none" '
                f'stroke="{ink}" stroke-width="{6*s}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "grin":
        return (f'<path d="M{-24*s} {y-4*s} Q0 {y+36*s} {24*s} {y-4*s}Z" fill="#fff" stroke="{ink}" '
                f'stroke-width="{5*s}" stroke-linejoin="round"/>')
    if kind == "smirk":
        return (f'<path d="M{-14*s} {y+4*s} Q{4*s} {y+12*s} {16*s} {y-4*s}" fill="none" stroke="{ink}" '
                f'stroke-width="{6*s}" stroke-linecap="round"/>')
    return ""


def tears(gap, y, s=1.0, length=70):
    out = []
    for side in (-1, 1):
        x = side * gap
        out.append(f'<path d="M{x-9*s} {y} Q{x-12*s} {y+length*s*0.6} {x-6*s} {y+length*s} '
                   f'L{x+6*s} {y+length*s} Q{x+12*s} {y+length*s*0.6} {x+9*s} {y}Z" fill="{TEAR}" opacity=".95"/>')
    return "".join(out)


def joy_tears(gap, y, s=1.0):
    out = []
    for side in (-1, 1):
        x = side * (gap + 24 * s)
        out.append(f'<path transform="translate({x},{y}) rotate({side*-35}) scale({s})" '
                   f'd="M0 -18 C8 -6 14 2 14 10 A14 14 0 0 1 -14 10 C-14 2 -8 -6 0 -18Z" fill="{TEAR}"/>')
    return "".join(out)


# ───────────────────────── Pack 1 · Mochi & Bao (cozy duo) ─────────────────────────

def bun_body(fill, rx=118, ry=104):
    return (f'<path d="M{-rx} {ry*0.3} C{-rx} {-ry*1.08} {rx} {-ry*1.08} {rx} {ry*0.3} '
            f'C{rx} {ry*0.98} {-rx} {ry*0.98} {-rx} {ry*0.3}Z" fill="{fill}" stroke="{LINE}" '
            f'stroke-width="7" stroke-linejoin="round"/>')


def nub(x, y, rot, fill):
    return (f'<ellipse cx="{x}" cy="{y}" rx="22" ry="30" transform="rotate({rot} {x} {y})" fill="{fill}" '
            f'stroke="{LINE}" stroke-width="7"/>')


def arms_for(pose, fill):
    if pose == "down":
        return nub(-104, 52, 25, fill) + nub(104, 52, -25, fill)
    if pose == "wave":
        return nub(-104, 52, 25, fill) + nub(128, -38, -35, fill) + motion(150, -92, -60)
    if pose == "up":
        return nub(-124, -40, 30, fill) + nub(124, -40, -30, fill)
    if pose == "front":
        return nub(-42, 62, 60, fill) + nub(42, 62, -60, fill)
    if pose == "cheeks":
        return nub(-82, 22, 15, fill) + nub(82, 22, -15, fill)
    return ""


def mochi(eye="dot", mo="w", pose="down", blush=True, extra=""):
    fill = "#fffaf3"
    ears = (f'<g transform="rotate(-14 -46 -80)"><ellipse cx="-46" cy="-128" rx="30" ry="62" fill="{fill}" '
            f'stroke="{LINE}" stroke-width="7"/><ellipse cx="-46" cy="-124" rx="13" ry="40" fill="{PINK}"/></g>'
            f'<g transform="rotate(14 46 -80)"><ellipse cx="46" cy="-128" rx="30" ry="62" fill="{fill}" '
            f'stroke="{LINE}" stroke-width="7"/><ellipse cx="46" cy="-124" rx="13" ry="40" fill="{PINK}"/></g>')
    feet = (f'<ellipse cx="-50" cy="100" rx="30" ry="16" fill="{fill}" stroke="{LINE}" stroke-width="7"/>'
            f'<ellipse cx="50" cy="100" rx="30" ry="16" fill="{fill}" stroke="{LINE}" stroke-width="7"/>')
    cheeks = (f'<ellipse cx="-72" cy="26" rx="20" ry="12" fill="{PINK}" opacity=".75"/>'
              f'<ellipse cx="72" cy="26" rx="20" ry="12" fill="{PINK}" opacity=".75"/>') if blush else ""
    return (ears + feet + bun_body(fill) + cheeks + eyes(eye, 40, -2, LINE) + mouth(mo, 22, LINE)
            + arms_for(pose, fill) + extra)


def bao(eye="dot", mo="w", pose="down", blush=True, extra=""):
    fill, inner, muzzle = "#dcae86", "#b98258", "#f6e2cc"
    ears = "".join(f'<circle cx="{sx*78}" cy="-84" r="34" fill="{fill}" stroke="{LINE}" stroke-width="7"/>'
                   f'<circle cx="{sx*78}" cy="-84" r="17" fill="{inner}"/>' for sx in (-1, 1))
    feet = (f'<ellipse cx="-50" cy="100" rx="30" ry="16" fill="{fill}" stroke="{LINE}" stroke-width="7"/>'
            f'<ellipse cx="50" cy="100" rx="30" ry="16" fill="{fill}" stroke="{LINE}" stroke-width="7"/>')
    cheeks = (f'<ellipse cx="-76" cy="24" rx="18" ry="11" fill="#ff8c8c" opacity=".55"/>'
              f'<ellipse cx="76" cy="24" rx="18" ry="11" fill="#ff8c8c" opacity=".55"/>') if blush else ""
    snout = (f'<ellipse cx="0" cy="26" rx="40" ry="28" fill="{muzzle}"/>'
             f'<ellipse cx="0" cy="12" rx="10" ry="7" fill="{LINE}"/>')
    return (ears + feet + bun_body(fill) + cheeks + snout + eyes(eye, 44, -12, LINE)
            + mouth(mo, 26, LINE) + arms_for(pose, fill) + extra)


def pack_mochi():
    s = {}
    s["hi"] = svg_doc(g(mochi("dot", "open", "wave"), 250, 300, 1.25) + text("Hi!", 120, 120, 92, "#ff7a9a", -10))
    s["love"] = svg_doc(
        g(bao("closed", "w", "front"), 318, 318, 0.95, 8)
        + g(mochi("closed", "w", "front"), 196, 330, 0.95, -8)
        + heart(256, 112, 70, RED, -6) + heart(150, 150, 30, "#ff8fab", -20) + heart(372, 140, 26, "#ff8fab", 18))
    s["lol"] = svg_doc(
        g(bao("squeeze", "open", "cheeks"), 330, 310, 0.92, 10)
        + g(mochi("squeeze", "open", "cheeks"), 190, 320, 0.92, -10)
        + g(joy_tears(40, 0), 190, 318, 0.92, -10) + g(joy_tears(44, -10), 330, 308, 0.92, 10)
        + text("LOL", 256, 112, 80, "#ffb300", -4))
    s["sleepy"] = svg_doc(
        g(bao("closed", "o", "down", extra=f'<path d="M30 40 q8 22 0 30 q-8 -8 0 -30Z" fill="{TEAR}"/>'),
          240, 320, 1.15, -6) + zzz(330, 170))
    s["cry"] = svg_doc(g(mochi("sad", "wobble", "cheeks") + tears(40, 8, 1.0, 90), 256, 300, 1.25))
    s["angry"] = svg_doc(
        g(bao("angry", "frown", "down", blush=False,
              extra=f'<ellipse cx="-76" cy="24" rx="20" ry="12" fill="#ff5252" opacity=".55"/>'
                    f'<ellipse cx="76" cy="24" rx="20" ry="12" fill="#ff5252" opacity=".55"/>'), 256, 300, 1.22)
        + anger(380, 120, 34))
    s["yay"] = svg_doc(
        confetti(7, 26, (60, 50, 452, 260)) + g(mochi("happy", "open", "up"), 256, 320, 1.15)
        + text("Yay!", 256, 118, 90, "#4dabf7", 0))
    s["thanks"] = svg_doc(
        g(mochi("closed", "smile", "front", extra=heart(0, 66, 30, RED)), 256, 300, 1.2, 0)
        + text("Thank you", 256, 466, 62, "#ff7a9a", 0)
        + sparkle(110, 140, 22) + sparkle(400, 150, 16) + sparkle(420, 100, 10))
    onigiri = ('<g transform="translate(0,60)"><path d="M0 -42 C18 -42 46 18 40 30 C34 40 -34 40 -40 30 '
               'C-46 18 -18 -42 0 -42Z" fill="#fff" stroke="#4a3530" stroke-width="6" stroke-linejoin="round"/>'
               '<rect x="-24" y="8" width="48" height="30" rx="5" fill="#2f3e46"/></g>')
    s["yum"] = svg_doc(
        g(bao("heart", "open", "front", extra=onigiri), 256, 300, 1.2) + text("Yum!", 400, 120, 70, "#ff9f1c", 12))
    moon = ('<path d="M0 -50 A50 50 0 1 0 50 10 A40 40 0 1 1 0 -50Z" fill="#ffd23f"/>')
    s["night"] = svg_doc(
        g(moon, 400, 110, 1.0, 20) + sparkle(320, 70, 14, "#ffe066") + sparkle(460, 200, 10, "#ffe066")
        + g(mochi("closed", "smile", "down") + zzz(110, -90, "#9aa7ff"), 220, 320, 1.1)
        + text("Good night", 256, 474, 58, "#6c7ae0", 0))
    return s


# ───────────────────────── Pack 2 · Pip the Penguin (Telegram style) ─────────────────────────

PIP_DEFS = """
<linearGradient id="pipBody" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#3a5591"/><stop offset="1" stop-color="#1b2647"/>
</linearGradient>
<radialGradient id="pipBelly" cx=".5" cy=".35" r=".7">
  <stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e3ebf7"/>
</radialGradient>
<linearGradient id="pipBeak" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ffc24a"/><stop offset="1" stop-color="#ff8a1f"/>
</linearGradient>
"""


def pip(eye="big", beak="closed", wings="down", extra_back="", extra=""):
    ink = "#14182b"
    wing = lambda x, y, rot: (f'<ellipse cx="{x}" cy="{y}" rx="34" ry="70" transform="rotate({rot} {x} {y})" '
                              f'fill="url(#pipBody)"/>')
    w = {"down": wing(-112, 40, 18) + wing(112, 40, -18),
         "wave": wing(-112, 40, 18)
                + '<ellipse cx="128" cy="-36" rx="30" ry="54" transform="rotate(-145 128 -36)" fill="url(#pipBody)"/>'
                + motion(168, -100, -55, "#9fb4e0"),
         "up": wing(-128, -50, 150) + wing(128, -50, -150),
         "hold": wing(-62, 74, 65) + wing(62, 74, -65),
         "face": wing(-86, 6, 20) + wing(86, 6, -20)}[wings]
    if beak == "open":
        bk = ('<path d="M-26 6 Q0 -10 26 6 Q0 18 -26 6Z" fill="url(#pipBeak)"/>'
              '<path d="M-22 12 Q0 44 22 12Z" fill="#c2410c"/><ellipse cx="0" cy="26" rx="9" ry="6" fill="#ff8f9f"/>')
    elif beak == "wide":
        bk = ('<path d="M-24 -2 Q0 -18 24 -2 Q0 8 -24 -2Z" fill="url(#pipBeak)"/>'
              '<ellipse cx="0" cy="30" rx="20" ry="26" fill="#c2410c"/><path d="M-20 22 Q0 10 20 22 Q0 4 -20 22Z" fill="#ffb347"/>')
    else:
        bk = '<path d="M-26 0 Q0 -14 26 0 Q4 28 0 28 Q-4 28 -26 0Z" fill="url(#pipBeak)"/>'
    feet = ('<ellipse cx="-44" cy="150" rx="34" ry="16" fill="#ff9a2e"/>'
            '<ellipse cx="44" cy="150" rx="34" ry="16" fill="#ff9a2e"/>')
    body = '<ellipse cx="0" cy="18" rx="122" ry="140" fill="url(#pipBody)"/>'
    mask = ('<circle cx="-40" cy="-30" r="56" fill="url(#pipBelly)"/><circle cx="40" cy="-30" r="56" fill="url(#pipBelly)"/>'
            '<ellipse cx="0" cy="48" rx="88" ry="100" fill="url(#pipBelly)"/>')
    gloss = '<ellipse cx="-56" cy="-92" rx="34" ry="18" fill="#fff" opacity=".22" transform="rotate(-25 -56 -92)"/>'
    cheeks = ('<ellipse cx="-70" cy="10" rx="18" ry="11" fill="#ff8fab" opacity=".8"/>'
              '<ellipse cx="70" cy="10" rx="18" ry="11" fill="#ff8fab" opacity=".8"/>')
    return (extra_back + feet + body + mask + gloss + cheeks + eyes(eye, 40, -30, ink, 1.1) + bk + w + extra)


def pack_pip():
    s = {}
    d = PIP_DEFS
    s["hello"] = svg_doc(g(pip("big", "open", "wave"), 236, 290, 1.25), d)
    s["love"] = svg_doc(
        g(pip("heart", "closed", "face"), 256, 300, 1.25)
        + heart(110, 120, 40, RED, -18) + heart(410, 100, 52, RED, 15) + heart(430, 220, 24, "#ff8fab", 25), d)
    s["lol"] = svg_doc(
        g(pip("squeeze", "open", "face", extra=joy_tears(40, -30, 1.2)), 256, 300, 1.25, -6), d)
    thumbs = ('<g transform="translate(150,-60) rotate(-10)"><rect x="-26" y="-10" width="52" height="56" rx="18" fill="#ffc24a"/>'
              '<rect x="-14" y="-56" width="26" height="56" rx="13" fill="#ffc24a"/></g>')
    s["ok"] = svg_doc(
        g(pip("wink", "open", "wave", extra=thumbs), 230, 300, 1.2) + sparkle(420, 80, 22) + sparkle(90, 140, 14), d)
    s["shock"] = svg_doc(
        g(pip("wide", "wide", "face", extra=sweat(100, -90, 1.2)), 256, 300, 1.25)
        + text("!!", 420, 140, 110, "#ff4d4d", 12), d)
    s["sad"] = svg_doc(g(pip("sad", "closed", "down", extra=tears(40, -18, 1.1, 80)), 256, 300, 1.22), d)
    hat = ('<g transform="translate(20,-150) rotate(14)"><path d="M0 -90 L46 20 L-46 20Z" fill="#b197fc"/>'
           '<path d="M-26 -30 L28 -30 M-38 -2 L38 -2" stroke="#ffd23f" stroke-width="10"/>'
           '<circle cx="0" cy="-92" r="14" fill="#ff6b6b"/></g>')
    s["party"] = svg_doc(confetti(11, 30, (40, 40, 472, 300)) + g(pip("happy", "open", "up", extra=hat), 256, 320, 1.1), d)
    mug = ('<g transform="translate(0,78)"><rect x="-34" y="-30" width="68" height="62" rx="12" fill="#ff8fab"/>'
           '<path d="M34 -14 q30 0 30 18 q0 18 -30 18" fill="none" stroke="#ff8fab" stroke-width="10"/>'
           '<rect x="-34" y="-30" width="68" height="16" rx="8" fill="#8d5a3b"/>'
           '</g>')
    s["coffee"] = svg_doc(g(pip("closed", "closed", "hold", extra=mug), 256, 278, 1.18)
                          + text("5 more min", 256, 474, 56, "#3a5591", 0), d)
    return s


# ───────────────────────── Pack 3 · Blobs (expressive emoji) ─────────────────────────

BLOB_DEFS = """
<radialGradient id="blobY" cx=".42" cy=".32" r=".75">
  <stop offset="0" stop-color="#fff1a8"/><stop offset=".55" stop-color="#ffd23f"/><stop offset="1" stop-color="#f59f00"/>
</radialGradient>
<radialGradient id="blobR" cx=".42" cy=".32" r=".75">
  <stop offset="0" stop-color="#ffb199"/><stop offset=".6" stop-color="#ff6b4a"/><stop offset="1" stop-color="#d9381e"/>
</radialGradient>
<radialGradient id="blobB" cx=".42" cy=".32" r=".75">
  <stop offset="0" stop-color="#fff1a8"/><stop offset=".6" stop-color="#ffd23f"/><stop offset="1" stop-color="#7fb2ff"/>
</radialGradient>
"""


def blob(fill="url(#blobY)", eye="dot", mo="smile", extra_back="", extra="", squish=1.0):
    body = f'<ellipse cx="0" cy="0" rx="{168*squish:.0f}" ry="{160/squish:.0f}" fill="{fill}"/>'
    gloss = '<ellipse cx="-62" cy="-96" rx="48" ry="24" fill="#fff" opacity=".45" transform="rotate(-28 -62 -96)"/>'
    return extra_back + body + gloss + eyes(eye, 58, -24, FACE, 1.55) + mouth(mo, 44, FACE, 1.8) + extra


def pack_blobs():
    s = {}
    d = BLOB_DEFS
    blush = ('<ellipse cx="-100" cy="30" rx="26" ry="15" fill="#ff7b9c" opacity=".55"/>'
             '<ellipse cx="100" cy="30" rx="26" ry="15" fill="#ff7b9c" opacity=".55"/>')
    s["love"] = svg_doc(g(blob(eye="heart", mo="smile", extra=blush), 256, 266)
                        + heart(420, 420, 40, RED, 18) + heart(90, 430, 28, "#ff8fab", -20), d)
    s["lol"] = svg_doc(g(blob(eye="squeeze", mo="grin", extra=joy_tears(58, -24, 1.7)), 256, 266, 1, -12), d)
    s["wow"] = svg_doc(g(blob(eye="wide", mo="O", squish=0.95), 256, 266)
                       + sparkle(440, 100, 30) + sparkle(76, 130, 18), d)
    s["cry"] = svg_doc(g(blob(fill="url(#blobB)", eye="sad", mo="frown", extra=tears(58, -10, 1.5, 120)), 256, 266), d)
    s["angry"] = svg_doc(g(blob(fill="url(#blobR)", eye="angry", mo="frown"), 256, 266)
                         + anger(420, 100, 40, "#c92a2a"), d)
    glasses = ('<g transform="translate(0,-24)"><path d="M-128 -18 H128 V-6 H-128Z" fill="#111"/>'
               '<path d="M-118 -14 H-14 Q-12 40 -66 40 Q-120 40 -118 -14Z" fill="#111"/>'
               '<path d="M14 -14 H118 Q120 40 66 40 Q12 40 14 -14Z" fill="#111"/>'
               '<path d="M-96 -4 L-70 -4 L-96 20Z M36 -4 L62 -4 L36 20Z" fill="#fff" opacity=".35"/></g>')
    s["cool"] = svg_doc(g(blob(eye="none", mo="smirk", extra=glasses), 256, 266) + sparkle(430, 110, 24, "#ffffff"), d)
    hand = ('<g transform="translate(70,130) rotate(-20)"><ellipse cx="0" cy="0" rx="46" ry="34" fill="#ffc533"/>'
            '<rect x="-14" y="-80" width="28" height="70" rx="14" fill="#ffc533"/></g>')
    brow = '<path d="M30 -84 Q58 -104 90 -88" stroke="#3b2a1e" stroke-width="10" fill="none" stroke-linecap="round"/>'
    s["think"] = svg_doc(g(blob(eye="dot", mo="flat", extra=brow + hand), 236, 280)
                         + '<circle cx="410" cy="110" r="14" fill="#cfd8e6"/><circle cx="442" cy="70" r="20" fill="#cfd8e6"/>'
                         + text("?", 450, 210, 110, "#7c8cff", 10), d)
    hat = ('<g transform="translate(40,-176) rotate(16)"><path d="M0 -100 L56 24 L-56 24Z" fill="#4dabf7"/>'
           '<path d="M-30 -34 L32 -34 M-44 -2 L44 -2" stroke="#ff6b6b" stroke-width="12"/>'
           '<circle cx="0" cy="-102" r="16" fill="#ffd23f"/></g>')
    s["party"] = svg_doc(confetti(3, 34, (30, 30, 482, 482)) + g(blob(eye="happy", mo="open", extra=hat + blush), 256, 290, 0.92), d)
    return s


PACKS = {
    "mochi": (pack_mochi, ["hi", "love", "lol", "sleepy", "cry", "angry", "yay", "thanks", "yum", "night"]),
    "pip": (pack_pip, ["hello", "love", "lol", "ok", "shock", "sad", "party", "coffee"]),
    "blobs": (pack_blobs, ["love", "lol", "wow", "cry", "angry", "cool", "think", "party"]),
}


def render(svg, dest, px=SIZE):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg)
        tmp = f.name
    try:
        subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), "-o", dest, tmp], check=True)
    finally:
        os.unlink(tmp)


def main():
    if not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert not found — install it with: brew install librsvg")
    keep_svg = "--svg" in sys.argv
    for pack, (build, order) in PACKS.items():
        art = build()
        assert list(art) == order, f"{pack}: catalog order mismatch {list(art)}"
        folder = os.path.join(OUT, pack)
        os.makedirs(folder, exist_ok=True)
        for sid, svg in art.items():
            render(svg, os.path.join(folder, f"{sid}.png"))
            if keep_svg:
                with open(os.path.join(folder, f"{sid}.svg"), "w") as f:
                    f.write(svg)
        print(f"{pack}: {len(art)} stickers -> {folder}")


if __name__ == "__main__":
    main()
