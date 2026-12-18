#!/usr/bin/env python3
"""Render every DrOS brand asset from branding/palette.env.

Outputs (all committed, so builds don't need Python):
  packages/dros-branding/files/dros.svg            app/distro logo (square mark)
  packages/dros-branding/files/dros-wordmark.svg   mark + "DrOS" wordmark
  packages/dros-branding/files/wallpaper/*.png     Plasma + SDDM wallpaper
  packages/dros-branding/files/DrOS.colors         KDE Plasma color scheme
  iso/syslinux/splash.png                          BIOS boot menu background

Placeholder mark: a geometric "D" with an "O" dot in its counter.
Swap in the real DRO logo by replacing MARK_SVG_PATH / draw_mark().

Needs: pip install cairocffi
"""
import math
import pathlib
import re

import cairocffi as cairo

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "packages" / "dros-branding" / "files"


def load_palette():
    pal = {}
    for line in (ROOT / "branding" / "palette.env").read_text().splitlines():
        m = re.match(r'\s*(DRO_\w+)="([^"]*)"', line)
        if m:
            pal[m.group(1)] = m.group(2)
    return pal


def rgb(hex_):
    h = hex_.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb255(hex_):
    return ",".join(str(round(c * 255)) for c in rgb(hex_))


def mix(a, b, t):
    ra, rb = rgb(a), rgb(b)
    return "#" + "".join(f"{round((x + (y - x) * t) * 255):02X}" for x, y in zip(ra, rb))


# ---- the mark, in a 0..1 unit box ---------------------------------------
# Outer D: bar on the left, semicircular bowl (centre .5,.5 r .38).
# Counter: inner semicircle r .18. Dot: r .075 in the counter.
MARK_SVG_PATH = (
    "M0.16 0.12 H0.5 A0.38 0.38 0 0 1 0.5 0.88 H0.16 Z "
    "M0.36 0.32 H0.5 A0.18 0.18 0 0 1 0.5 0.68 H0.36 Z"
)


def draw_mark(ctx, x, y, size, c1, c2, alpha=1.0, dot=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(size, size)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.move_to(0.16, 0.12)
    ctx.line_to(0.5, 0.12)
    ctx.arc(0.5, 0.5, 0.38, -math.pi / 2, math.pi / 2)
    ctx.line_to(0.16, 0.88)
    ctx.close_path()
    ctx.move_to(0.36, 0.32)
    ctx.line_to(0.5, 0.32)
    ctx.arc(0.5, 0.5, 0.18, -math.pi / 2, math.pi / 2)
    ctx.line_to(0.36, 0.68)
    ctx.close_path()
    g = cairo.LinearGradient(0.16, 0.12, 0.88, 0.88)
    g.add_color_stop_rgba(0, *rgb(c1), alpha)
    g.add_color_stop_rgba(1, *rgb(c2), alpha)
    ctx.set_source(g)
    ctx.fill()
    if dot:
        ctx.arc(0.5, 0.5, 0.075, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(c2), alpha)
        ctx.fill()
    ctx.restore()


def svg_mark(p):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" width="256" height="256">
  <defs>
    <linearGradient id="g" x1="0.16" y1="0.12" x2="0.88" y2="0.88" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{p['DRO_ACCENT']}"/><stop offset="1" stop-color="{p['DRO_ACCENT_2']}"/>
    </linearGradient>
  </defs>
  <path fill="url(#g)" fill-rule="evenodd" d="{MARK_SVG_PATH}"/>
  <circle cx="0.5" cy="0.5" r="0.075" fill="{p['DRO_ACCENT_2']}"/>
</svg>
"""


def svg_wordmark(p):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 1" width="640" height="160">
  <defs>
    <linearGradient id="g" x1="0.16" y1="0.12" x2="0.88" y2="0.88" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{p['DRO_ACCENT']}"/><stop offset="1" stop-color="{p['DRO_ACCENT_2']}"/>
    </linearGradient>
  </defs>
  <path fill="url(#g)" fill-rule="evenodd" d="{MARK_SVG_PATH}"/>
  <circle cx="0.5" cy="0.5" r="0.075" fill="{p['DRO_ACCENT_2']}"/>
  <text x="1.08" y="0.74" font-family="Inter, 'Noto Sans', sans-serif" font-weight="700"
        font-size="0.62" letter-spacing="-0.02" fill="{p['DRO_TEXT']}">{p['DRO_NAME']}</text>
</svg>
"""


def backdrop(ctx, w, h, p):
    ctx.set_source_rgb(*rgb(p["DRO_INK"]))
    ctx.paint()
    for cx, cy, r, col, a in (
        (0.12 * w, 1.05 * h, 0.75 * w, p["DRO_ACCENT"], 0.55),
        (0.95 * w, -0.1 * h, 0.6 * w, p["DRO_ACCENT_2"], 0.30),
        (0.70 * w, 0.85 * h, 0.35 * w, p["DRO_ACCENT"], 0.18),
    ):
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
        g.add_color_stop_rgba(0, *rgb(col), a)
        g.add_color_stop_rgba(1, *rgb(col), 0)
        ctx.set_source(g)
        ctx.paint()


def wallpaper(w, h, p, path):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    backdrop(ctx, w, h, p)
    size = 0.9 * h
    draw_mark(ctx, w - 1.0 * size, 0.5 * h - 0.5 * size, size,
              p["DRO_ACCENT"], p["DRO_ACCENT_2"], alpha=0.10, dot=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    s.write_to_png(str(path))


def splash(p, path):
    w, h = 640, 480
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    backdrop(ctx, w, h, p)
    draw_mark(ctx, 40, 28, 64, p["DRO_ACCENT"], p["DRO_ACCENT_2"])
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34)
    ctx.set_source_rgb(*rgb(p["DRO_TEXT"]))
    ctx.move_to(112, 72)
    ctx.show_text(p["DRO_NAME"])
    s.write_to_png(str(path))


def kde_colors(p):
    ink, surf, surf2 = p["DRO_INK"], p["DRO_SURFACE"], p["DRO_SURFACE_2"]
    text, dim, acc, acc2 = p["DRO_TEXT"], p["DRO_TEXT_DIM"], p["DRO_ACCENT"], p["DRO_ACCENT_2"]
    common_fg = {
        "ForegroundActive": acc2, "ForegroundInactive": dim, "ForegroundLink": acc2,
        "ForegroundNegative": "#F05A6E", "ForegroundNeutral": "#F5B84A",
        "ForegroundNormal": text, "ForegroundPositive": "#3DD68C", "ForegroundVisited": mix(acc, text, 0.35),
        "DecorationFocus": acc, "DecorationHover": mix(acc, acc2, 0.5),
    }
    groups = {
        "Window": (surf, ink), "View": (ink, surf), "Button": (surf2, surf),
        "Header": (ink, surf), "Tooltip": (surf2, surf), "Complementary": (ink, surf),
    }
    out = []
    for name, (bg, alt) in groups.items():
        out.append(f"[Colors:{name}]")
        out.append(f"BackgroundAlternate={rgb255(alt)}")
        out.append(f"BackgroundNormal={rgb255(bg)}")
        out += [f"{k}={rgb255(v)}" for k, v in common_fg.items()]
        out.append("")
    out.append("[Colors:Selection]")
    out.append(f"BackgroundAlternate={rgb255(mix(acc, ink, 0.3))}")
    out.append(f"BackgroundNormal={rgb255(acc)}")
    sel = dict(common_fg, ForegroundNormal="#FFFFFF", ForegroundInactive=mix(text, acc, 0.3), ForegroundActive="#FFFFFF")
    out += [f"{k}={rgb255(v)}" for k, v in sel.items()]
    out += ["", "[General]", "ColorScheme=DrOS", "Name=DrOS", "shadeSortColumn=true", "",
            "[KDE]", "contrast=4", "",
            "[WM]",
            f"activeBackground={rgb255(ink)}", f"activeForeground={rgb255(text)}",
            f"inactiveBackground={rgb255(ink)}", f"inactiveForeground={rgb255(dim)}",
            f"activeBlend={rgb255(acc)}", f"inactiveBlend={rgb255(surf)}", ""]
    return "\n".join(out)


def main():
    p = load_palette()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dros.svg").write_text(svg_mark(p))
    (OUT / "dros-wordmark.svg").write_text(svg_wordmark(p))
    (OUT / "DrOS.colors").write_text(kde_colors(p))
    for w, h in ((3840, 2160), (1920, 1080)):
        wallpaper(w, h, p, OUT / "wallpaper" / f"{w}x{h}.png")
    splash(p, ROOT / "iso" / "syslinux" / "splash.png")
    print("rendered brand assets into", OUT)


if __name__ == "__main__":
    main()
