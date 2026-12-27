# Inside the Observatory

The profile is a small static build. Python generates one Markdown file and 24 SVGs from repository-local inputs. GitHub serves the committed files. The viewer’s SVG renderer handles motion. Opening the profile makes no requests to an application server, a statistics service or a logo CDN.

The design separates two concerns. Project descriptions and links stay in Markdown so they remain searchable and selectable. The diagrams and terminal windows use SVG because they need exact geometry and animation within GitHub’s image rendering model.

## Trace a change through the build

[The build entry point](scripts/build.py) reads the profile data and introduction, validates layout constraints, and renders an in-memory map from relative paths to UTF-8 bytes. Both the writer and the verifier consume that same map.

| Input | Renderer | Output |
| --- | --- | --- |
| Profile fields, project records and introduction | Markdown assembly | README.md |
| Handle, color palette, four interests and four pipeline stages | [Geometry](scripts/figures.py) | Signature and two diagrams |
| Introduction, PNG portrait and two pixel grids | [Terminal renderer](scripts/terminal.py) | About and contact windows |
| Toolkit groups and 19 local marks | Badge renderer | 19 labeled SVGs |

For example, changing only the introduction in `data/about.md` changes exactly two outputs. The terminal embeds the wrapped text alongside the portrait. The Markdown disclosure contains the original text for small screens, copying and assistive technology. A change to the orbital sampling function leaves both of those files untouched.

The Astro-Telemetry diagram describes a separate research project. This build renders its four configured stages without running Airflow or accessing astronomical data.

## How the orbit moves

A local pseudorandom generator seeded with the profile handle produces the star positions, twinkle delays and shared phase φ. The order of those draws matters. Changing the number of stars also changes the phase. The handle is a reproducibility input, not a unique identifier for the resulting geometry.

For each curve index *j* from 0 through 15, the renderer samples 180 angles at two-degree intervals.

```text
θ = 2πi / 180
r = 76 + 4.7j + 26 sin(3θ + φ + 0.29j)
(x, y) = (r cos θ, r sin θ)
```

The factor of three creates three lobes. The radial offset separates adjacent curves, while the phase offset rotates the lobes relative to one another. Coordinates are serialized to one decimal place. Repeating the first point closes the polyline exactly, avoiding a second calculation at 2π.

**Transform order matters.** An inner group rotates once every 36 seconds. Its parent compresses the vertical axis to 53%, then the outer group tilts the result by −19° and positions it in the banner. Rotating after compression would turn the entire flattened silhouette like a wheel.

Every third curve also supplies a particle track. SVG normalizes each track to 100 units. A 0.3-unit dash plus a 24.7-unit gap creates four rounded marks per track. Animating the dash offset by 100 units loops the pattern without recalculating coordinates or shipping raster frames. Six tracks run at different periods. When reduced motion is requested, the static geometry remains visible.

## Verification and failure modes

The build and tests use the Python 3.12 standard library. From a clean checkout, the same commands run locally and in GitHub Actions.

```sh
python scripts/build.py --check
python -m unittest discover -s tests -v
```

- **Before writing**, the generator checks layout cardinality, palette syntax and badge key collisions. It parses every generated SVG as XML. Missing source icons fail the render before any outputs are written.
- **During verification**, the checker compares expected bytes with the checkout and reports missing, changed and unexpected SVGs in the generated directories. It exits nonzero on drift. A Git diff alone can miss untracked files.
- **The tests** check repeatability, closed paths, particle track alignment, local link targets, the text fallback, and failure cases using a temporary directory. External URLs are checked structurally. Their availability is outside the offline test suite.

An intentional change is regenerated with `python scripts/build.py`. The writer leaves unexpected files in place and reports them for review. Rendering finishes before the first write, but the multi-file write itself is not atomic. A subsequent check detects an interrupted update. CI has read-only repository permissions and never commits generated output.

## Rendering trade-offs

The portrait travels inside the About SVG as a base64 PNG so it renders without a second relative image lookup. That adds roughly one third to the PNG’s byte count before transport compression and makes the About SVG the largest artifact. Review changes in the original portrait, text and renderer rather than the encoded payload.

The layout assumes a 960-unit canvas and a monospace font. XML validation cannot detect text clipping, font substitutions or viewer-specific animation behavior. Changes to copy or geometry warrant a visual check at desktop and phone widths. Repository-authored Markdown and SVG inputs are trusted. This generator is not a sanitizer for arbitrary uploads.

## Artwork and attribution

The portrait is pixel illustration made by me. The SQL badge uses a custom database symbol. The Apache Spark mark represents PySpark. Tableau and BigQuery use [Simple Icons](https://github.com/simple-icons/simple-icons) versions 11 and 13 respectively. The other marks come from [Devicon v2.16.0](https://github.com/devicons/devicon/tree/v2.16.0) under the [MIT license](assets/icons/LICENSE). Trademarks belong to their respective owners.
