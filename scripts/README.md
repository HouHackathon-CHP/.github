<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->

# Architecture artwork

The Vietnamese and English organization profiles share one scene definition in
`render_architecture.py`. `diagram_scene.py` renders that scene as an accessible
SVG poster and a looping GIF. Edit the translations and coordinates, then run:

```sh
python -m pip install -r scripts/requirements-diagrams.txt
python scripts/render_architecture.py
python scripts/render_architecture.py --check
```

Optional PNG previews can be saved outside the repository:

```sh
python scripts/render_architecture.py --preview-dir ../artifacts/org-profile
```

The render font is Segoe UI on Windows or DejaVu Sans on Linux; Arial is a macOS
fallback. Fonts are supplied by the author's OS and are not redistributed.
Pillow 11.3.0 is a build-time dependency under
[MIT-CMU](https://github.com/python-pillow/Pillow/blob/11.3.0/LICENSE).
No browser, external rendering service or runtime dependency is required.

Both languages use a 1600 × 1104 canvas. GIFs have 64 frames at 100 ms each and
loop every 6.4 seconds. Only dots along connectors move; text and boxes remain
still. The profile also links an SVG for readers who prefer a static diagram.
The motion is illustrative and is not a live monitoring feed.

CI checks exact SVG/source consistency, the GIF source fingerprint, dimensions,
all frames, loop metadata and a 5 MB size limit per GIF. The fingerprint covers
the scene and both Python files, including animation logic. It does not compare
raster bytes across operating systems, whose installed fonts may differ.

The pastel grouping, gateway column and animated connector style take visual
inspiration from [HaUI-ImplSolution/DX-OS](https://github.com/HaUI-ImplSolution/DX-OS).
The artwork, rendering code and component layout here are our own. Components
and connections describe HouHackathon-CHP's implementations, not that project's
technology choices.
