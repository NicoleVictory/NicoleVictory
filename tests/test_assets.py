"""Check build boundaries and semantic invariants separately from byte equality."""

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import figures
from scripts.build import ROOT, differences, render, validate


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = render()
        cls.md = cls.files["README.md"].decode()
        cls.profile = json.loads(
            (ROOT / "data/profile.json").read_text(encoding="utf8")
        )

    def test_repeatability(self):
        self.assertEqual(self.files, render())
        self.assertEqual(list(differences(ROOT, self.files)), [])

    def test_inventory(self):
        refs = re.findall(r'<img [^>]*src="([^"]+)"', self.md)
        self.assertEqual(set(refs), set(self.files) - {"README.md"})
        self.assertEqual(len(refs), len(set(refs)))
        for ref in refs:
            self.assertEqual(
                ET.fromstring(self.files[ref]).tag, "{http://www.w3.org/2000/svg}svg"
            )

    def test_public_links(self):
        for link in re.findall(r"\]\(([^)]+)\)", self.md):
            self.assertTrue(
                link.startswith(("https://", "mailto:")) or (ROOT / link).is_file(),
                link,
            )
        self.assertIn("mailto:" + self.profile["email"], self.md)

    def test_profile_structure(self):
        self.assertNotIn("work", self.profile)
        self.assertNotIn("Research & experience", self.md)
        projects = self.md.split("## Selected Experiments & Projects")[1].split(
            "## Technical toolkit"
        )[0]
        for entry in self.profile["projects"]:
            self.assertIn(entry["title"], projects)
            if entry["url"]:
                self.assertIn(entry["url"], projects)

    def test_orbit_geometry(self):
        svg = self.files["assets/dark/signature.svg"]
        root = ET.fromstring(svg)
        paths = root.findall(".//{*}polyline")
        base = [p.get("points") for p in paths if not p.get("class")]
        trails = [p.get("points") for p in paths if p.get("class") == "trail"]
        self.assertEqual(len(base), 16)
        self.assertEqual(trails, base[::3])
        for path in base:
            points = path.split()
            self.assertEqual(len(points), 181)
            self.assertEqual(points[0], points[-1])
        changed = figures.signature(dict(self.profile, handle="alternate"))
        self.assertNotEqual(svg, changed.encode())

    def test_accessible_fallback(self):
        bio = (ROOT / "data/about.md").read_text(encoding="utf8").strip()
        self.assertIn(bio, self.md)
        for name in ["about", "signature", "connect"]:
            self.assertIn(
                b"prefers-reduced-motion:no-preference",
                self.files[f"assets/dark/{name}.svg"],
            )
        self.assertIn(b"data:image/png;base64,", self.files["assets/dark/about.svg"])

    def test_layout_constraints(self):
        for change in (
            {"interests": []},
            {"current": {"stages": []}},
            {"palette": ["red"]},
            {"tools": {"group": ["scikit-learn", "ScikitLearn"]}},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(dict(self.profile, **change))

    def test_inventory_check_does_not_repair_drift(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets/dark").mkdir(parents=True)
            extra = root / "assets/dark/stale.svg"
            extra.write_bytes(b"old")
            md = root / "README.md"
            md.write_bytes(b"wrong")
            expected = {"README.md": b"new", "assets/dark/missing.svg": b"svg"}
            self.assertCountEqual(
                differences(root, expected),
                [
                    "Changed: README.md",
                    "Missing: assets/dark/missing.svg",
                    "Unexpected: assets/dark/stale.svg",
                ],
            )
            self.assertEqual(md.read_bytes(), b"wrong")
            self.assertTrue(extra.exists())
            self.assertFalse((root / "assets/dark/missing.svg").exists())

    def test_bio_change_is_local(self):
        from shutil import copytree

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ["assets/icons", "data"]:
                copytree(ROOT / folder, root / folder)
            (root / "assets/nicole.png").write_bytes(
                (ROOT / "assets/nicole.png").read_bytes()
            )
            with (root / "data/about.md").open("a", encoding="utf8") as f:
                f.write("\n\nA different introduction.\n")
            changed = render(root)
            self.assertEqual(
                {name for name in changed if self.files[name] != changed[name]},
                {"README.md", "assets/dark/about.svg"},
            )
