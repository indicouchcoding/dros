"""DrOS logo geometry: Crystal Orbit.

Single source for every logo file. Imported by render.py.
mark_color()  full-color mark          mark_mono()  one-color mark (plain shapes, no masks)
app_icon()    mark on a space tile     pieces()     separate layers for the boot animation
"""
import math

def hexpts(r, cx=50, cy=50): return [(cx+r*math.sin(math.radians(60*i)), cy-r*math.cos(math.radians(60*i))) for i in range(6)]
f = lambda pts: " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
CX, CY, R = 50, 49, 29
O, I = hexpts(R, CX, CY), hexpts(R*0.48, CX, CY)
ROT, ECX, ECY, RX, RY = -16, 50, 53, 44, 13
FACE = ["#8FEBFF", "#33CFFF", "#4B5CFF", "#2A1F8F", "#7C6CFF", "#C4F3FF"]

def ell(t):  # point on the rotated orbit
    x, y = ECX + RX*math.cos(t), ECY + RY*math.sin(t)
    a = math.radians(ROT); dx, dy = x-ECX, y-ECY
    return ECX + dx*math.cos(a) - dy*math.sin(a), ECY + dx*math.sin(a) + dy*math.cos(a)
moon = ell(math.radians(38))
star = lambda x, y, s, fill="#ffffff": f'<path transform="translate({x} {y}) scale({s})" d="M0 -7L1.7 -1.7L7 0L1.7 1.7L0 7L-1.7 1.7L-7 0L-1.7 -1.7Z" fill="{fill}"/>'
back  = f'M{ECX-RX} {ECY}A{RX} {RY} 0 0 1 {ECX+RX} {ECY}'
front = f'M{ECX+RX} {ECY}A{RX} {RY} 0 0 1 {ECX-RX} {ECY}'

def mark_color(p="o", size=None, label="DrOS logo"):
    wh = f' width="{size}" height="{size}"' if size else ""
    faces = "".join(f'<polygon points="{f([O[i],O[(i+1)%6],I[(i+1)%6],I[i]])}" fill="{FACE[i]}"/>' for i in range(6))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"{wh} role="img" aria-label="{label}" style="display: block; flex: none">'
      f'<defs><linearGradient id="{p}R" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A6F04A"/><stop offset="0.45" stop-color="#14C7A8"/><stop offset="1" stop-color="#3B6BFF"/></linearGradient>'
      f'<linearGradient id="{p}T" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#BDEFFF"/></linearGradient>'
      f'<linearGradient id="{p}G" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.5"/><stop offset="0.6" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>'
      f'<g transform="rotate({ROT} {ECX} {ECY})"><path d="{back}" fill="none" stroke="url(#{p}R)" stroke-width="5" stroke-linecap="round" stroke-opacity="0.5"/></g>'
      f'{faces}<polygon points="{f(I)}" fill="url(#{p}T)"/><polygon points="{f(O)}" fill="url(#{p}G)"/>'
      f'<polygon points="{f(O)}" fill="none" stroke="#ffffff" stroke-opacity="0.5" stroke-width="0.8" stroke-linejoin="round"/>'
      f'<g transform="rotate({ROT} {ECX} {ECY})"><path d="{front}" fill="none" stroke="url(#{p}R)" stroke-width="5.5" stroke-linecap="round"/>'
      f'<path d="M{ECX+RX-5} {ECY+3}A{RX-4} {RY-3.5} 0 0 1 {ECX-RX+5} {ECY+3}" fill="none" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" stroke-opacity="0.55"/></g>'
      f'<circle cx="{moon[0]:.2f}" cy="{moon[1]:.2f}" r="3.6" fill="#E9FFD0"/><circle cx="{moon[0]-0.9:.2f}" cy="{moon[1]-1:.2f}" r="1.3" fill="#ffffff"/>'
      f'{star(68,22,0.75)}</svg>')

def mark_mono(color, p="m", size=None, label="DrOS logo, one color"):
    from shapely.geometry import Polygon, LineString, Point
    from shapely.ops import unary_union
    from shapely import affinity
    wh = f' width="{size}" height="{size}"' if size else ""
    def arc(t0, t1, n=80):
        pts=[(ECX+RX*math.cos(t0+(t1-t0)*k/n), ECY+RY*math.sin(t0+(t1-t0)*k/n)) for k in range(n+1)]
        return affinity.rotate(LineString(pts), ROT, origin=(ECX,ECY))
    front_l = arc(0, math.pi); back_l = arc(math.pi, 2*math.pi)
    front = front_l.buffer(2.75, cap_style=1); back = back_l.buffer(2.5, cap_style=1)
    moon_p = Point(*moon).buffer(3.6, 32)
    gap = front_l.buffer(5.3, cap_style=1).union(Point(*moon).buffer(6.2, 32))
    facets = [Polygon([O[i],O[(i+1)%6],I[(i+1)%6],I[i]]).buffer(-0.9, join_style=2) for i in range(6)]
    table = Polygon(I).buffer(-0.9, join_style=2)
    gem = unary_union(facets+[table]).difference(gap)
    back = back.difference(Polygon(O).buffer(2.2, join_style=2)).difference(gap)
    shapes = unary_union([gem, back, front, moon_p])
    def d(g):
        polys = getattr(g, "geoms", [g]); out=""
        for poly in polys:
            for ring in [poly.exterior, *poly.interiors]:
                c=list(ring.coords); out += "M" + "L".join(f"{x:.2f} {y:.2f}" for x,y in c) + "Z"
        return out
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"{wh} role="img" aria-label="{label}" style="display: block; flex: none">'
      f'<path fill="{color}" fill-rule="evenodd" d="{d(shapes)}"/>{star(68,22,0.75,color)}</svg>')



def app_icon(size, p="ai"):
    # nested <svg> isn't supported by Qt's SVG renderer, so place the mark with a transform
    inner = mark_color(p)
    inner = inner[inner.index(">") + 1:inner.rindex("</svg>")]
    m = f'<g transform="translate(12 12) scale(0.76)">{inner}</g>'
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity="{o}"/>' for x, y, r, o in
                    [(16,18,0.7,0.8),(84,14,0.5,0.6),(88,70,0.8,0.7),(12,80,0.5,0.5),(30,90,0.6,0.6),(74,90,0.4,0.6),(52,8,0.4,0.5)])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="{size}" height="{size}" role="img" aria-label="DrOS app icon" style="display: block; flex: none">'
      f'<defs><radialGradient id="{p}S" cx="0.3" cy="0.2" r="1"><stop offset="0" stop-color="#2A2A7A"/><stop offset="0.55" stop-color="#121A45"/><stop offset="1" stop-color="#070B1E"/></radialGradient>'
      f'<radialGradient id="{p}N" cx="0.75" cy="0.85" r="0.5"><stop offset="0" stop-color="#14C7A8" stop-opacity="0.35"/><stop offset="1" stop-color="#14C7A8" stop-opacity="0"/></radialGradient></defs>'
      f'<rect width="100" height="100" rx="22" fill="url(#{p}S)"/><rect width="100" height="100" rx="22" fill="url(#{p}N)"/>{stars}{m}'
      f'<rect x="0.5" y="0.5" width="99" height="99" rx="21.5" fill="none" stroke="#ffffff" stroke-opacity="0.12"/></svg>')


def pieces():
    """Layers for the boot animation, each a full 100x100 SVG at the same position."""
    full = mark_color("p")
    head, rest = full.split("</defs>", 1)
    defs = head + "</defs>"
    back_end = rest.index("</g>") + 4
    back_g = rest[:back_end]
    front_start = rest.index("<g transform", back_end)
    crystal = rest[back_end:front_start]
    front_end = rest.index("</g>", front_start) + 4
    front_g = rest[front_start:front_end]
    after = rest[front_end:].replace("</svg>", "")
    moon_svg, star_svg = after.split("<path transform", 1)
    wrap = lambda inner: defs + inner + "</svg>"
    return {
        "ring-back": wrap(back_g),
        "crystal": wrap(crystal + "<path transform" + star_svg),
        "ring-front": wrap(front_g),
        "moon": wrap(moon_svg),
    }
