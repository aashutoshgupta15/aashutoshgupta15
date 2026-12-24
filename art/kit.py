"""Shared parts of the pictures: colours, type, and an SVG that carries its own fonts."""
import base64
import io
import math
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
INK, PANEL, LINE = "#0A0806", "#15110D", "#33291F"
CREAM, SOFT, DIM = "#FFF6EA", "#CDBFAF", "#8F8172"
ORANGE, DEEP, EMBER = "#FF7A1A", "#B8480A", "#5A2408"

# name: file, fixed axes
FONTS = {
    "sans": ("dm-sans", {"wght": 640, "opsz": 40}),
    "text": ("dm-sans", {"wght": 420, "opsz": 14}),
    "mono": ("geist-mono", {"wght": 480}),
    "serif": ("instrument-serif-italic", None),
}


@lru_cache
def font(name):
    file, axes = FONTS[name]
    f = TTFont(HERE / "fonts" / f"{file}.woff2")
    return instantiateVariableFont(f, axes) if axes else f


def width(words, name, size, spacing=0):
    f = font(name)
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in words) * size / f["head"].unitsPerEm + spacing * len(words)


def embed(name, letters):
    file = io.BytesIO()
    font(name).save(file)
    file.seek(0)
    f = TTFont(file)
    options = subset.Options(flavor="woff2", layout_features=["kern", "mark"], hinting=False, notdef_outline=False)
    s = subset.Subsetter(options)
    s.populate(text="".join(sorted(letters)))
    s.subset(f)
    out = io.BytesIO()
    f.flavor = "woff2"
    f.save(out)
    return (
        f"@font-face{{font-family:ag-{name};src:url(data:font/woff2;base64,"
        f"{base64.b64encode(out.getvalue()).decode()}) format('woff2')}}"
    )


def n(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def noise(i):
    x = math.sin(i * 127.1 + 3.7) * 43758.5453
    return x - math.floor(x)


class Picture:
    """`css` holds only motion. Without it everything stands as it does at the end."""

    def __init__(self, w, h, label, radius=16):
        self.w, self.h, self.label, self.radius = w, h, label, radius
        self.css, self.defs, self.body, self.letters = [], [], [], {}

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, words, x, y, size, name="text", fill=CREAM, anchor="", more="", spacing=0):
        self.letters.setdefault(name, set()).update(words)
        a = f' text-anchor="{anchor}"' if anchor else ""
        s = f' letter-spacing="{n(spacing)}"' if spacing else ""
        return (
            f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" font-family="ag-{name}" '
            f'fill="{fill}"{a}{s} {more}>{escape(words)}</text>'
        )

    def save(self, file):
        w, h = self.w, self.h
        fonts = "".join(embed(name, letters) for name, letters in sorted(self.letters.items()))
        (HERE / file).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(self.label)}">\n<style>{fonts}\ntext{{white-space:pre}}\n'
            + "\n".join(self.css)
            + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>\n"
            f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{self.radius}"/></clipPath>{"".join(self.defs)}</defs>\n'
            f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{INK}"/>\n'
            + "\n".join(self.body)
            + "\n</g></svg>\n"
        )


def dots(p, step=16):
    """The dotted paper of a design canvas."""
    p.defs.append(
        f'<pattern id="dots" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<rect x="{step // 2}" y="{step // 2}" width="1.4" height="1.4" fill="#fff" opacity=".11"/></pattern>'
    )
    p.add(f'<rect width="{p.w}" height="{p.h}" fill="url(#dots)"/>')


def pointer(p, words, fill=ORANGE, ink=INK):
    """A cursor with a name on it, as in a shared design file. Its tip is at 0, 0."""
    long = width(words, "text", 13) + 16
    return (
        f'<path d="M0 0l4.600 16.500 3.700-7 7.400-3z" fill="{fill}" stroke="{INK}" stroke-width="1.500" stroke-linejoin="round"/>'
        f'<rect x="13" y="15" width="{n(long)}" height="22" rx="6" fill="{fill}"/>' + p.text(words, 21, 30.5, 13, "text", ink)
    )
