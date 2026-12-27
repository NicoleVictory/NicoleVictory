"""Self-contained SVG windows for renderers without page-level CSS."""

import base64
import textwrap
from html import escape

STYLE = """<style>
@media (prefers-reduced-motion:no-preference){
.spin{animation:orbit 36s linear infinite}
.trail{animation:travel 7s linear infinite}
.spark{animation:breathe 2s ease-in-out infinite alternate}
.blink{animation:blink 1.3s steps(1) infinite}
.float{animation:float 3s ease-in-out infinite alternate}
.bounce{animation:float 1.6s ease-in-out infinite alternate-reverse}
.twinkle{animation:blink 4s ease-in-out infinite}
.eyes{animation:eyes 5s infinite;transform-box:fill-box;transform-origin:center}
}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes travel{to{stroke-dashoffset:-100}}
@keyframes breathe{to{transform:scale(.7)}}
@keyframes blink{50%{opacity:.12}}
@keyframes float{from{transform:translateY(-6px)}to{transform:translateY(6px)}}
@keyframes eyes{0%,92%,98%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
</style>"""


def sprite(star):
    rows = (
        [
            ".....p.....",
            "....ppp....",
            "....ppp....",
            "ppppppppppp",
            ".ppppppppp.",
            "..pepppep..",
            "..ppppppp..",
            "..ppnnnpp..",
            ".ppppppppp.",
            ".ppp...ppp.",
            ".p.......p.",
        ]
        if star
        else [
            "...vvvvv...",
            "..vvvvvvv..",
            ".vvnnnnnvv.",
            "vvnwwwwwnvv",
            "vvnwewewnvv",
            "vvnwewewnvv",
            ".vnwwwwwnv.",
            "..vnnnnnv..",
            "..vvvvvvv..",
            "...vv.vv...",
            "..vv...vv..",
        ]
    )
    colors = {
        "p": "#fa9ac3",
        "v": "#cbacf8",
        "n": "#351936",
        "e": "#351936",
        "w": "#fff9fd",
    }
    blocks, eyes = [], []
    for y, row in enumerate(rows):
        for x, k in enumerate(row):
            if k != ".":
                if k == "e":
                    blocks.append(
                        f'<rect x="{x}" y="{y}" width="1" height="1" fill="{colors["p" if star else "w"]}"/>'
                    )
                (eyes if k == "e" else blocks).append(
                    f'<rect x="{x}" y="{y}" width="1" height="1" fill="{colors[k]}"/>'
                )
    motion = "bounce" if star else "float"
    return f'<g class="{motion}"><g transform="translate({850 if star else 768} 58) scale(5)">{"".join(blocks)}<g class="eyes">{"".join(eyes)}</g></g></g>'


def window(palette, command, about=None, portrait=None):
    bg, ink, pink, lilac, mint = palette
    parts = []

    def write(x, y, s, color, size=21):
        parts.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{escape(s)}</text>'
        )

    parts.append('<path d="M1 44 H959" stroke="currentColor" opacity=".24"/>')
    for i, color in enumerate((pink, lilac, mint)):
        parts.append(f'<circle cx="{30 + i * 23}" cy="23" r="7" fill="{color}"/>')
    write(342, 29, "nicole@observatory  ~/lab", lilac, 18)
    write(874, 29, "—  □", lilac, 18)
    write(30, 89, "❯", pink, 25)
    write(60, 89, command, mint, 24)
    y = 90
    if about:
        title, *paras = about.strip().split("\n\n")
        write(30, 144, title.removeprefix("## "), pink, 34)
        data = base64.b64encode(portrait).decode()
        parts.append(
            f'<image x="633" y="81" width="305" height="305" href="data:image/png;base64,{data}"/>'
        )
        y = 183
        for para in paras:
            lines = textwrap.wrap(para, 46 if y < 416 else 70)
            for line in lines:
                write(30, y, line, ink)
                y += 30
            y += 15
        write(30, y, "❯", pink, 24)
        x = 60
    else:
        x = 65 + len(command) * 14.5
        parts.extend([sprite(False), sprite(True)])
    parts.append(
        f'<rect class="blink" x="{x}" y="{y - 19}" width="12" height="23" fill="{mint}"/>'
    )
    h = y + 34
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {h}" font-family="monospace" color="{lilac}">'
        f'{STYLE}<rect x="1" y="1" width="958" height="{h - 2}" rx="17" fill="{bg}" stroke="{lilac}" stroke-opacity=".55"/>'
        f'<path d="M1 44 V18 Q1 1 18 1 H942 Q959 1 959 18 V44Z" fill="{lilac}" opacity=".13"/>'
        + "".join(parts)
        + "</svg>"
    )
