#!/usr/bin/env python3
"""Render every DrOS brand asset from branding/palette.env and branding/logo.py.

Outputs (all committed, so ISO builds don't need Python):
  packages/dros-branding/files/
      dros.svg, dros-mono-white.svg, dros-mono-dark.svg, dros-app-icon.svg   logo files
      wallpaper/3840x2160.png, wallpaper/1920x1080.png                       space wallpaper
      DrOS.colors                                                            KDE color scheme
  packages/dros-plymouth/theme/*.png                                         boot animation layers
  iso/syslinux/splash.png                                                    BIOS boot menu background
  packages/dros-installer/calamares/branding/dros/*.png                      installer logo, banner, slideshow
  packages/dros-grub-theme/theme/*.png                                       GRUB menu (fonts: see its PKGBUILD)

Needs: pip install cairocffi cairosvg shapely
Font:  branding/fonts/Outfit-Bold.ttf must be installed (e.g. copy to ~/.fonts and run fc-cache).
"""
import io
import math
import pathlib
import random
import re
import sys

import cairocffi as cairo
import cairosvg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import logo  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRAND = ROOT / "packages" / "dros-branding" / "files"
PLY = ROOT / "packages" / "dros-plymouth" / "theme"
INST = ROOT / "packages" / "dros-installer" / "calamares" / "branding" / "dros"
GRUB = ROOT / "packages" / "dros-grub-theme" / "theme"
WELCOME = ROOT / "packages" / "dros-welcome" / "app"
WORDMARK_FONT = "Outfit"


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


def svg_surface(svg, size):
    """Rasterise an SVG string to a cairo ImageSurface of size x size."""
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return cairo.ImageSurface.create_from_png(io.BytesIO(png))


# ---------------------------------------------------------------- space ---
def space(ctx, w, h, p, seed=11, star_density=1.0):
    """Deep-space backdrop: gradient, nebula glows, starfield."""
    g = cairo.RadialGradient(0.28 * w, 0.18 * h, 0, 0.5 * w, 0.5 * h, 0.95 * max(w, h))
    g.add_color_stop_rgb(0, *rgb(mix(p["DRO_NEBULA"], p["DRO_INK"], 0.35)))
    g.add_color_stop_rgb(0.45, *rgb(p["DRO_INK"]))
    g.add_color_stop_rgb(1, *rgb(mix(p["DRO_INK"], "#000000", 0.55)))
    ctx.set_source(g)
    ctx.paint()
    for cx, cy, r, col, a in (
        (0.18, 0.22, 0.55, p["DRO_NEBULA"], 0.55),
        (0.82, 0.86, 0.50, p["DRO_ACCENT_2"], 0.16),
        (0.62, 0.30, 0.38, p["DRO_ACCENT"], 0.16),
        (0.05, 0.95, 0.40, p["DRO_ACCENT"], 0.12),
    ):
        rg = cairo.RadialGradient(cx * w, cy * h, 0, cx * w, cy * h, r * w)
        rg.add_color_stop_rgba(0, *rgb(col), a)
        rg.add_color_stop_rgba(1, *rgb(col), 0)
        ctx.set_source(rg)
        ctx.paint()
    rnd = random.Random(seed)
    scale = w / 1920
    n = int(1100 * (w * h) / (1920 * 1080) * star_density / max(1, scale))
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice((0.5, 0.6, 0.7, 0.8, 1.0, 1.2)) * scale
        a = rnd.uniform(0.25, 0.9)
        tint = rnd.choice(("#FFFFFF", "#FFFFFF", "#FFFFFF", p["DRO_ICE"], "#FFE9C7"))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(tint), a)
        ctx.fill()
    for _ in range(int(9 * star_density)):   # a few bright stars with glints
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        s = rnd.uniform(2.5, 5.5) * scale
        glow = cairo.RadialGradient(x, y, 0, x, y, s * 2.2)
        glow.add_color_stop_rgba(0, 1, 1, 1, 0.55)
        glow.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(glow)
        ctx.arc(x, y, s * 2.2, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.set_line_width(0.8 * scale)
        ctx.move_to(x - s, y); ctx.line_to(x + s, y)
        ctx.move_to(x, y - s); ctx.line_to(x, y + s)
        ctx.stroke()


def orbit_motif(ctx, w, h, p):
    """A huge, faint orbit with a glowing moon: the logo's ring, scaled up to the sky."""
    cx, cy, rx, ry, rot = 0.66 * w, 0.62 * h, 0.62 * w, 0.17 * w, math.radians(-16)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    lg = cairo.LinearGradient(cx - rx, 0, cx + rx, 0)
    lg.add_color_stop_rgba(0, *rgb(p["DRO_COMET"]), 0.10)
    lg.add_color_stop_rgba(0.5, *rgb(p["DRO_ACCENT_2"]), 0.32)
    lg.add_color_stop_rgba(1, *rgb(p["DRO_ACCENT"]), 0.30)
    ctx.set_source(lg)
    ctx.set_line_width(3 * w / 3840)
    ctx.stroke()
    t = math.radians(232)
    mx, my = rx * math.cos(t), ry * math.sin(t)
    x = cx + mx * math.cos(rot) - my * math.sin(rot)
    y = cy + mx * math.sin(rot) + my * math.cos(rot)
    r = 9 * w / 3840
    glow = cairo.RadialGradient(x, y, 0, x, y, r * 6)
    glow.add_color_stop_rgba(0, *rgb(p["DRO_COMET"]), 0.5)
    glow.add_color_stop_rgba(1, *rgb(p["DRO_COMET"]), 0)
    ctx.set_source(glow)
    ctx.arc(x, y, r * 6, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*rgb("#EFFFD9"))
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def wallpaper(w, h, p, path):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    space(ctx, w, h, p)
    orbit_motif(ctx, w, h, p)
    path.parent.mkdir(parents=True, exist_ok=True)
    s.write_to_png(str(path))


def wordmark(ctx, text, x, y, size, color):
    ctx.select_font_face(WORDMARK_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.set_source_rgb(*rgb(color))
    ctx.move_to(x, y)
    ctx.show_text(text)


def splash(p, path):
    """syslinux (BIOS) menu background, 640x480. The menu text sits in the lower half."""
    w, h = 640, 480
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    space(ctx, w, h, p, seed=3, star_density=0.7)
    ctx.set_source_surface(svg_surface(logo.mark_color("sp"), 96), 34, 22)
    ctx.paint()
    wordmark(ctx, p["DRO_NAME"], 138, 86, 44, p["DRO_TEXT"])
    s.write_to_png(str(path))


# --------------------------------------------------------------- plymouth --
def capsule(c, x, y, w, h):
    r = h / 2
    c.new_path()
    c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2)
    c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2)
    c.close_path()


def plymouth(p):
    """Layers for the boot animation, drawn at 2x (the script scales them to the screen)."""
    PLY.mkdir(parents=True, exist_ok=True)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1920, 1080)
    space(cairo.Context(s), 1920, 1080, p, seed=5, star_density=0.8)
    s.write_to_png(str(PLY / "background.png"))

    for name, svg in logo.pieces().items():
        if name != "moon":
            svg_surface(svg, 480).write_to_png(str(PLY / f"{name}.png"))

    # moon: a small glowing body (2x); the script moves it along the orbit
    ms = cairo.ImageSurface(cairo.FORMAT_ARGB32, 72, 72)
    c = cairo.Context(ms)
    glow = cairo.RadialGradient(36, 36, 0, 36, 36, 36)
    glow.add_color_stop_rgba(0, *rgb(p["DRO_COMET"]), 0.6)
    glow.add_color_stop_rgba(1, *rgb(p["DRO_COMET"]), 0)
    c.set_source(glow); c.arc(36, 36, 36, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb("#E9FFD0")); c.arc(36, 36, 17, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(31.5, 31, 6, 0, 2 * math.pi); c.fill()
    ms.write_to_png(str(PLY / "moon.png"))

    # twinkling star (2x): soft glow with a bright core and a faint cross glint
    ss = cairo.ImageSurface(cairo.FORMAT_ARGB32, 32, 32)
    c = cairo.Context(ss)
    glow = cairo.RadialGradient(16, 16, 0, 16, 16, 16)
    glow.add_color_stop_rgba(0, 1, 1, 1, 0.6)
    glow.add_color_stop_rgba(0.25, *rgb(p["DRO_ICE"]), 0.25)
    glow.add_color_stop_rgba(1, *rgb(p["DRO_ICE"]), 0)
    c.set_source(glow); c.arc(16, 16, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(1)
    c.move_to(4, 16); c.line_to(28, 16); c.move_to(16, 4); c.line_to(16, 28); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(16, 16, 2.2, 0, 2 * math.pi); c.fill()
    ss.write_to_png(str(PLY / "star.png"))

    # shooting star (2x), already tilted (Plymouth's Rotate() keeps the original canvas
    # size, which would crop a rotated streak): a fading tail and a bright head
    ang, length, pad = 0.42, 360, 12
    sw = int(length * math.cos(ang) + 2 * pad)
    sh = int(length * math.sin(ang) + 2 * pad)
    st = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    c = cairo.Context(st)
    c.translate(pad, pad)
    c.rotate(ang)
    tail = cairo.LinearGradient(0, 0, length, 0)
    tail.add_color_stop_rgba(0, *rgb(p["DRO_ICE"]), 0)
    tail.add_color_stop_rgba(0.85, *rgb(p["DRO_ICE"]), 0.55)
    tail.add_color_stop_rgba(1, 1, 1, 1, 0.95)
    c.set_source(tail)
    c.move_to(0, 0); c.line_to(length - 8, -2.2); c.line_to(length - 8, 2.2); c.close_path(); c.fill()
    head = cairo.RadialGradient(length - 8, 0, 0, length - 8, 0, 8)
    head.add_color_stop_rgba(0, 1, 1, 1, 1)
    head.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(head); c.arc(length - 8, 0, 8, 0, 2 * math.pi); c.fill()
    st.write_to_png(str(PLY / "shooting-star.png"))

    # wordmark (2x)
    ws = cairo.ImageSurface(cairo.FORMAT_ARGB32, 360, 120)
    c = cairo.Context(ws)
    c.select_font_face(WORDMARK_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(104)
    ext = c.text_extents(p["DRO_NAME"])
    wordmark(c, p["DRO_NAME"], (360 - ext[2]) / 2 - ext[0], 92, 104, p["DRO_TEXT"])
    ws.write_to_png(str(PLY / "wordmark.png"))

    # XP/7-style progress track: a glossy glass capsule (2x)
    tw, th = 440, 44
    ts = cairo.ImageSurface(cairo.FORMAT_ARGB32, tw, th)
    c = cairo.Context(ts)
    capsule(c, 1, 1, tw - 2, th - 2)
    bg = cairo.LinearGradient(0, 0, 0, th)
    bg.add_color_stop_rgba(0, *rgb("#1A2550"), 0.95)
    bg.add_color_stop_rgba(1, *rgb("#070C22"), 0.95)
    c.set_source(bg); c.fill_preserve()
    c.set_source_rgba(*rgb("#9AA9E8"), 0.55); c.set_line_width(2); c.stroke()
    capsule(c, 6, 4, tw - 12, th / 2 - 4)
    gl = cairo.LinearGradient(0, 4, 0, th / 2)
    gl.add_color_stop_rgba(0, 1, 1, 1, 0.18)
    gl.add_color_stop_rgba(1, 1, 1, 1, 0.02)
    c.set_source(gl); c.fill()
    ts.write_to_png(str(PLY / "bar-track.png"))

    # one glowing block (2x); three of them travel through the track, like XP's loader
    bw, bh, r = 36, 26, 6
    bs = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    c = cairo.Context(bs)
    c.new_path()
    c.arc(r, r, r, math.pi, 1.5 * math.pi); c.arc(bw - r, r, r, 1.5 * math.pi, 0)
    c.arc(bw - r, bh - r, r, 0, 0.5 * math.pi); c.arc(r, bh - r, r, 0.5 * math.pi, math.pi)
    c.close_path()
    fg = cairo.LinearGradient(0, 0, 0, bh)
    fg.add_color_stop_rgb(0, *rgb(p["DRO_ICE"]))
    fg.add_color_stop_rgb(0.5, *rgb(p["DRO_ACCENT_2"]))
    fg.add_color_stop_rgb(1, *rgb(p["DRO_ACCENT"]))
    c.set_source(fg); c.fill()
    c.rectangle(3, 3, bw - 6, bh / 2 - 3)
    c.set_source_rgba(1, 1, 1, 0.45); c.fill()
    bs.write_to_png(str(PLY / "bar-block.png"))


# -------------------------------------------------------------- installer --
def text_block(ctx, text, x, y, width, size, color, font="Inter", weight=cairo.FONT_WEIGHT_NORMAL, leading=1.4):
    """Draw word-wrapped text; returns the y below the last line."""
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ctx.set_source_rgb(*rgb(color))
    line, lines = "", []
    for word in text.split():
        trial = (line + " " + word).strip()
        if ctx.text_extents(trial)[4] > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    lines.append(line)
    for ln in lines:
        y += size * leading
        ctx.move_to(x, y)
        ctx.show_text(ln)
    return y


def slide(p, path, title, body, art):
    w, h = 800, 450
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    space(ctx, w, h, p, seed=hash(title) % 1000, star_density=0.7)
    art(ctx, 470, 75, 300)                      # illustration on the right, centered
    ctx.select_font_face(WORDMARK_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(40)
    ctx.set_source_rgb(*rgb(p["DRO_TEXT"]))
    ctx.move_to(48, 205)
    ctx.show_text(title)
    text_block(ctx, body, 48, 220, 380, 19, p["DRO_TEXT_DIM"])
    s.write_to_png(str(path))


def installer(p):
    INST.mkdir(parents=True, exist_ok=True)
    svg_surface(logo.mark_color("il"), 256).write_to_png(str(INST / "logo.png"))

    # welcome banner: the mark and the name on a starfield
    w, h = 800, 280
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(s)
    ctx.new_path(); r = 24
    ctx.arc(r, r, r, math.pi, 1.5 * math.pi); ctx.arc(w - r, r, r, 1.5 * math.pi, 0)
    ctx.arc(w - r, h - r, r, 0, 0.5 * math.pi); ctx.arc(r, h - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path(); ctx.clip()
    space(ctx, w, h, p, seed=21, star_density=0.8)
    ctx.set_source_surface(svg_surface(logo.mark_color("iw"), 200), 150, 40)
    ctx.paint()
    wordmark(ctx, p["DRO_NAME"], 372, 168, 104, p["DRO_TEXT"])
    s.write_to_png(str(INST / "welcome.png"))

    def mark_art(ctx, x, y, size):
        ctx.set_source_surface(svg_surface(logo.mark_color("sa"), size), x, y); ctx.paint()

    def png_art(png):
        def draw(ctx, x, y, size):
            img = cairo.ImageSurface.create_from_png(str(png))
            k = (size * 0.78) / img.get_width()
            ctx.save(); ctx.translate(x + size * 0.11, y + size * 0.11); ctx.scale(k, k)
            ctx.set_source_surface(img, 0, 0); ctx.paint(); ctx.restore()
        return draw

    def palette_art(ctx, x, y, size):
        cols = [p["DRO_NEBULA"], p["DRO_ACCENT"], p["DRO_ICE"], p["DRO_ACCENT_2"], p["DRO_COMET"]]
        cx, cy = x + size / 2, y + size / 2
        for i, c in enumerate(cols):
            a = -math.pi / 2 + i * 2 * math.pi / len(cols)
            ctx.arc(cx + 0.33 * size * math.cos(a), cy + 0.33 * size * math.sin(a), 0.11 * size, 0, 2 * math.pi)
            ctx.set_source_rgba(*rgb(c), 0.92); ctx.fill()
        ctx.set_source_surface(svg_surface(logo.mark_color("pa"), int(size * 0.40)), cx - size * 0.20, cy - size * 0.20)
        ctx.paint()

    def apps_art(ctx, x, y, size):
        cols = [p["DRO_ACCENT"], p["DRO_ACCENT_2"], p["DRO_NEBULA"], p["DRO_ICE"], p["DRO_COMET"],
                "#F05A6E", "#F5B84A", p["DRO_ACCENT"], p["DRO_ACCENT_2"]]
        t, g = size * 0.25, size * 0.06
        for i, c in enumerate(cols):
            tx, ty = x + size * 0.09 + (i % 3) * (t + g), y + size * 0.09 + (i // 3) * (t + g)
            rr = t * 0.24
            ctx.new_path()
            ctx.arc(tx + rr, ty + rr, rr, math.pi, 1.5 * math.pi); ctx.arc(tx + t - rr, ty + rr, rr, 1.5 * math.pi, 0)
            ctx.arc(tx + t - rr, ty + t - rr, rr, 0, 0.5 * math.pi); ctx.arc(tx + rr, ty + t - rr, rr, 0.5 * math.pi, math.pi)
            ctx.close_path()
            ctx.set_source_rgba(*rgb(c), 0.9); ctx.fill()

    def orbit_art(ctx, x, y, size):
        cx, cy = x + size / 2, y + size / 2
        for k, (rx, ry, a) in enumerate(((0.46, 0.16, 0.5), (0.34, 0.12, 0.35))):
            ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(-16)); ctx.scale(rx * size, ry * size)
            ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(*rgb(p["DRO_ACCENT_2"]), a); ctx.set_line_width(2.5); ctx.stroke()
        glow = cairo.RadialGradient(cx, cy, 0, cx, cy, size * 0.2)
        glow.add_color_stop_rgba(0, *rgb(p["DRO_ICE"]), 0.9); glow.add_color_stop_rgba(1, *rgb(p["DRO_ICE"]), 0)
        ctx.set_source(glow); ctx.arc(cx, cy, size * 0.2, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*rgb("#EFFFD9")); ctx.arc(cx + size * 0.40, cy - size * 0.10, size * 0.035, 0, 2 * math.pi); ctx.fill()

    slides = [
        ("Welcome to DrOS", "A new era for your PC. DrOS is installing now, so sit back while we get everything in place.", mark_art),
        ("Create with DRO-BS", "Stream, record and capture your screen. DRO-BS is pinned to your taskbar, ready to go live.", png_art(ROOT / "packages" / "dro-bs" / "dro-bs.png")),
        ("Make it yours", "DrOS runs KDE Plasma. Change colors, wallpaper, panels and widgets in System Settings.", palette_art),
        ("Apps for everything", "Discover installs thousands of apps, Flatpaks included, in a couple of clicks.", apps_art),
        ("Almost there", "When DrOS finishes, restart, remove the install media and log in with the account you just made.", orbit_art),
    ]
    for i, (title, body, art) in enumerate(slides, 1):
        slide(p, INST / f"slide{i}.png", title, body, art)


# ------------------------------------------------------------------- GRUB --
def grub(p):
    """GRUB menu theme art: background with the logo up top, selection pill, entry icon."""
    GRUB.mkdir(parents=True, exist_ok=True)
    (GRUB / "icons").mkdir(exist_ok=True)
    w, h = 1920, 1080
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(s)
    space(ctx, w, h, p, seed=31, star_density=0.9)
    mark = 220
    ctx.select_font_face(WORDMARK_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(120)
    tw = ctx.text_extents(p["DRO_NAME"])[4]
    x0 = (w - (mark + 24 + tw)) / 2
    ctx.set_source_surface(svg_surface(logo.mark_color("gb"), mark), x0, 150)
    ctx.paint()
    wordmark(ctx, p["DRO_NAME"], x0 + mark + 24, 150 + mark * 0.66, 120, p["DRO_TEXT"])
    # a faint glass panel behind the menu (menu sits at 33%..67% x, 46%..72% y)
    px, py, pw, ph, r = 0.31 * w, 0.43 * h, 0.38 * w, 0.30 * h, 28
    ctx.new_path()
    ctx.arc(px + r, py + r, r, math.pi, 1.5 * math.pi); ctx.arc(px + pw - r, py + r, r, 1.5 * math.pi, 0)
    ctx.arc(px + pw - r, py + ph - r, r, 0, 0.5 * math.pi); ctx.arc(px + r, py + ph - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(p["DRO_SURFACE"]), 0.55); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.10); ctx.set_line_width(1.5); ctx.stroke()
    s.write_to_png(str(GRUB / "background.png"))

    # selected entry: a cobalt pill in three slices (GRUB stretches the middle)
    hh = 56
    for part, ww in (("w", 28), ("c", 8), ("e", 28)):
        ps = cairo.ImageSurface(cairo.FORMAT_ARGB32, ww, hh)
        c = cairo.Context(ps)
        if part == "c":
            c.rectangle(0, 0, ww, hh)
        else:
            cx = hh / 2 if part == "w" else ww - hh / 2
            c.arc(cx, hh / 2, hh / 2, 0, 2 * math.pi)
            c.rectangle(hh / 2 if part == "w" else 0, 0, ww - hh / 2, hh)
        g = cairo.LinearGradient(0, 0, 0, hh)
        g.add_color_stop_rgba(0, *rgb(mix(p["DRO_ACCENT"], "#FFFFFF", 0.12)), 0.95)
        g.add_color_stop_rgba(1, *rgb(mix(p["DRO_ACCENT"], p["DRO_NEBULA"], 0.35)), 0.95)
        c.set_source(g); c.fill()
        ps.write_to_png(str(GRUB / f"select_{part}.png"))

    svg_surface(logo.mark_color("gi"), 64).write_to_png(str(GRUB / "icons" / "dros.png"))


# ---------------------------------------------------------------- welcome --
def welcome_app(p):
    WELCOME.mkdir(parents=True, exist_ok=True)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1400, 940)
    space(cairo.Context(s), 1400, 940, p, seed=41, star_density=0.7)
    s.write_to_png(str(WELCOME / "welcome-bg.png"))
    svg_surface(logo.mark_color("wl"), 192).write_to_png(str(WELCOME / "logo.png"))


# ------------------------------------------------------------------ KDE ----
def kde_colors(p):
    ink, surf, surf2 = p["DRO_INK"], p["DRO_SURFACE"], p["DRO_SURFACE_2"]
    text, dim, acc, acc2 = p["DRO_TEXT"], p["DRO_TEXT_DIM"], p["DRO_ACCENT"], p["DRO_ACCENT_2"]
    common_fg = {
        "ForegroundActive": acc2, "ForegroundInactive": dim, "ForegroundLink": mix(acc, p["DRO_ICE"], 0.5),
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
    BRAND.mkdir(parents=True, exist_ok=True)
    (BRAND / "dros.svg").write_text(logo.mark_color("x"))
    (BRAND / "dros-mono-white.svg").write_text(logo.mark_mono("#FFFFFF", "w"))
    (BRAND / "dros-mono-dark.svg").write_text(logo.mark_mono(p["DRO_INK"], "b"))
    (BRAND / "dros-app-icon.svg").write_text(logo.app_icon(512))
    (BRAND / "DrOS.colors").write_text(kde_colors(p))
    for w, h in ((3840, 2160), (1920, 1080)):
        wallpaper(w, h, p, BRAND / "wallpaper" / f"{w}x{h}.png")
    splash(p, ROOT / "iso" / "syslinux" / "splash.png")
    plymouth(p)
    installer(p)
    grub(p)
    welcome_app(p)
    print("rendered brand assets")


if __name__ == "__main__":
    main()
