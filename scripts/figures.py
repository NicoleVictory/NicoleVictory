"""Deterministic vector artwork for the profile."""

import math
import random
from html import escape

if __package__:
    from .terminal import STYLE
else:
    from terminal import STYLE


def canvas(height, bg):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" '
        f'font-family="monospace"><rect width="960" height="{height}" rx="22" fill="{bg}"/>'
    )


def label(x, y, value, size, color, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(value)}</text>'


def signature(profile):
    bg, ink, rose, violet, mint = profile["palette"]
    colors = [rose, violet, mint]
    rng = random.Random(profile["handle"])
    header = canvas(286, bg)
    edge = "#42173b"
    header += f'<defs><radialGradient id="bloom"><stop stop-color="{edge}"/><stop offset="1" stop-color="{bg}"/></radialGradient></defs><rect width="960" height="286" rx="22" fill="url(#bloom)"/>'
    header += STYLE
    for _ in range(80):
        header += f'<circle class="twinkle" style="animation-delay:-{rng.random() * 4:.2f}s" cx="{rng.randrange(550, 930)}" cy="{rng.randrange(15, 250)}" r="1.5" fill="{violet}"/>'
    header += label(40, 52, "✦  THE CURIOSITY OBSERVATORY", 21, violet)
    header += label(37, 136, profile["name"], 57, ink) + label(520, 130, "_", 57, rose)
    header += label(40, 178, "Machine Learning · Data Science", 23, ink)
    header += label(40, 210, "Software Engineering", 23, ink)
    header += label(40, 250, "Recife, Brazil", 19, mint)
    # A seeded family of eccentric orbits. Each point follows the same polar curve.
    phase = rng.random() * math.tau
    header += '<g transform="translate(744 132) rotate(-19)"><g transform="scale(1 .53)"><g class="spin">'
    for j in range(16):
        points = []
        for i in range(180):
            t = math.tau * i / 180
            r = 76 + 4.7 * j + 26 * math.sin(3 * t + phase + j * 0.29)
            points.append(f"{r * math.cos(t):.1f},{r * math.sin(t):.1f}")
        points.append(points[0])  # Close exactly, including the sign of rounded zero.
        curve = " ".join(points)
        header += f'<polyline points="{curve}" stroke="{colors[j % 3]}" stroke-width="1.6" fill="none" opacity=".67"/>'
        if j % 3 == 0:
            header += (
                f'<polyline class="trail" points="{curve}" pathLength="100" stroke="{colors[(j + 1) % 3]}" '
                f'style="animation-duration:{6 + j * 0.55}s" stroke-width="6" stroke-linecap="round" stroke-dasharray=".3 24.7" fill="none"/>'
            )
    header += "</g></g>"
    header += f'<path class="spark" d="M0 -25 Q2 -2 20 0 Q2 2 0 25 Q-2 2 -20 0 Q-2 -2 0 -25" fill="{rose}"/></g>'
    header += label(932, 266, "FIG. 01 / ORBITAL STUDY", 15, violet, "end")
    return header + "</svg>"


def interests(profile):
    bg, ink, rose, violet, mint = profile["palette"]
    chart = canvas(264, bg)
    chart += label(26, 34, "FIG. 02 / FIELDS OF EXPLORATION", 18, violet)
    for i, (field, topic) in enumerate(profile["interests"]):
        left = i < 2
        y = 95 if i % 2 == 0 else 202
        x = 369 if left else 591
        cx = 190 if left else 770
        chart += f'<path d="M{x} {y} Q480 {y} 480 149" fill="none" stroke="{rose}" stroke-width="2" stroke-dasharray="3 5"/>'
        chart += f'<circle cx="{x}" cy="{y}" r="5" fill="{mint}"/>'
        chart += f'<rect x="{cx - 166}" y="{y - 40}" width="332" height="80" rx="21" stroke="{rose}" fill="none"/>'
        chart += label(cx, y - 6, field, 22, ink, "middle")
        chart += label(cx, y + 22, topic, 16, mint, "middle")
    for angle in [-42, 42]:
        chart += f'<ellipse cx="480" cy="149" rx="100" ry="36" transform="rotate({angle} 480 149)" fill="none" stroke="{violet}" stroke-dasharray="3 4"/>'
    chart += label(480, 166, "✦", 50, rose, "middle")
    return chart + "</svg>"


def pipeline(profile):
    bg, ink, rose, violet, mint = profile["palette"]
    current = profile["current"]
    pipeline = canvas(152, bg)
    pipeline += label(26, 32, "FIG. 03 / ASTRO-TELEMETRY", 17, violet)
    pipeline += label(
        933, 32, "Orchestrated with " + current["orchestrator"], 18, mint, "end"
    )
    for i, (name, role) in enumerate(current["stages"]):
        x = 122 + 238 * i
        pipeline += f'<rect x="{x - 101}" y="54" width="202" height="78" rx="14" fill="none" stroke="{violet}"/>'
        pipeline += label(x, 86, name, 22, ink, "middle") + label(
            x, 114, role, 18, rose, "middle"
        )
        if i < 3:
            pipeline += label(x + 119, 101, "→", 26, mint, "middle")
    return pipeline + "</svg>"
