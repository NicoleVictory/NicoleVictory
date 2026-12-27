"""Generate and verify the profile with Python 3.12. No network access required."""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

if __package__:
    from . import figures, terminal
else:
    import figures
    import terminal

ROOT = Path(__file__).resolve().parents[1]


def validate(profile):
    if len(profile["interests"]) != 4 or len(profile["current"]["stages"]) != 4:
        raise ValueError(
            "The diagrams require four interests and four pipeline stages."
        )
    if len(profile["palette"]) != 5 or not all(
        re.fullmatch(r"#[a-fA-F0-9]{6}", c) for c in profile["palette"]
    ):
        raise ValueError("Expected five six-digit hex colors.")
    seen = set()
    for group in profile["tools"].values():
        for name in group:
            key = icon_key(name)
            if not re.fullmatch("[a-z0-9]+", key) or key in seen:
                raise ValueError(f"Invalid or duplicate badge key: {key}")
            seen.add(key)


def icon_key(name):
    return "amazonwebservices" if name == "AWS" else name.lower().replace("-", "")


def badges(profile, root):
    for names in profile["tools"].values():
        for name in names:
            key = icon_key(name)
            icon = (root / f"assets/icons/{key}.svg").read_text(encoding="utf8")
            icon = icon.replace("<svg ", '<svg x="26" y="6" width="48" height="48" ', 1)
            yield (
                name,
                key,
                (
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 80">'
                    f'<rect width="100" height="80" rx="12" fill="{profile["palette"][0]}"/>{icon}'
                    f'<text x="50" y="72" text-anchor="middle" font-family="sans-serif" font-size="14" fill="{profile["palette"][1]}">{escape(name)}</text></svg>'
                ),
            )


def picture(key, alt):
    return f'<img width="100%" src="assets/dark/{key}.svg" alt="{escape(alt)}">'


def readme(profile, bio):
    topics = " · ".join(" / ".join(pair) for pair in profile["interests"])
    current = profile["current"]
    lines = [
        picture(
            "signature",
            profile["name"]
            + " · Machine Learning · Data Science · Software Engineering · Recife, Brazil",
        ),
        picture(
            "about",
            "Nicole with LUMI and Stardust. Expand the text version below to read the introduction.",
        ),
        "<details>\n<summary>About me · text version</summary>",
        bio,
        "</details>",
        picture("interests", topics),
        "## Currently building",
        f"**{current['name']}**",
        current["description"],
        picture(
            "pipeline",
            current["orchestrator"]
            + " · "
            + " → ".join(f"{name} ({role})" for name, role in current["stages"]),
        ),
        current["focus"],
        "## Selected Experiments & Projects",
    ]
    for project in profile["projects"]:
        title = project["title"]
        if project["url"]:
            title = f"[{title}]({project['url']})"
        lines.extend([f"**{title}** · *{project['type']}*", project["description"]])
    lines.append("## Technical toolkit")
    for group, names in profile["tools"].items():
        lines.extend(
            [
                f"**{group}**",
                " ".join(
                    f'<img src="assets/badges/{icon_key(n)}.svg" width="92" alt="{escape(n)}" title="{escape(n)}">'
                    for n in names
                ),
            ]
        )
    lines.extend(
        [
            "## Behind the Observatory",
            "My GitHub username seeds the star field and the phase of 16 polar curves. Python samples the curves once. CSS rotates them inside the SVG and moves the particles along six of the paths. The profile runs without a backend.",
            "[Build notes](BUILD.md) · [Orbital geometry](scripts/figures.py) · [Generator](scripts/build.py) · [Tests](tests/test_assets.py)",
            picture("connect", "Let's connect"),
            "I'd love to hear about research collaborations and open-source projects in applied AI.",
            f"[LinkedIn]({profile['linkedin']}) · [{profile['email']}](mailto:{profile['email']})",
        ]
    )
    return "\n\n".join(lines) + "\n"


def render(root=ROOT):
    """Read inputs once and return a complete, validated in-memory build."""
    profile = json.loads((root / "data/profile.json").read_text(encoding="utf-8"))
    validate(profile)
    bio = (root / "data/about.md").read_text(encoding="utf-8").strip()
    palette = profile["palette"]
    files = {
        "README.md": readme(profile, bio),
        "assets/dark/signature.svg": figures.signature(profile),
        "assets/dark/interests.svg": figures.interests(profile),
        "assets/dark/pipeline.svg": figures.pipeline(profile),
        "assets/dark/about.svg": terminal.window(
            palette, "cat about_me.md", bio, (root / "assets/nicole.png").read_bytes()
        ),
        "assets/dark/connect.svg": terminal.window(palette, "connect --nicole"),
    }
    for _, key, svg in badges(profile, root):
        files[f"assets/badges/{key}.svg"] = svg
    for path, content in files.items():
        if path.endswith(".svg"):
            ET.fromstring(content)
    return {name: text.encode("utf-8") for name, text in files.items()}


def differences(root, files):
    """Compare bytes and inventory. Only the two generated SVG directories are owned."""
    for name, content in files.items():
        path = root / name
        if not path.is_file():
            yield f"Missing: {name}"
        elif path.read_bytes() != content:
            yield f"Changed: {name}"
    for folder in ("assets/badges", "assets/dark"):
        for path in sorted((root / folder).glob("*.svg")):
            name = path.relative_to(root).as_posix()
            if name not in files:
                yield f"Unexpected: {name}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Compare without writing files"
    )
    args = parser.parse_args()
    files = render()
    if not args.check:
        for name, content in files.items():
            path = ROOT / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    problems = list(differences(ROOT, files))
    if problems:
        print(*problems, sep="\n", file=sys.stderr)
        return 1
    print(f"Verified {len(files)} generated files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
