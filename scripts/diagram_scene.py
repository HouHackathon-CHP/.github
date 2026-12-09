# SPDX-FileCopyrightText: 2026 HouHackathon-CHP
# SPDX-License-Identifier: Apache-2.0
"""Small drawing primitives shared by the SVG poster and animated GIF."""

from functools import lru_cache
from html import escape
import math
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

INK = "#20314b"
MUTED = "#61718a"


@lru_cache(maxsize=None)
def font(size, bold=False, scale=1):
    candidates = [
        Path("C:/Windows/Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental") / ("Arial Bold.ttf" if bold else "Arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), round(size * scale))
    raise RuntimeError("Install Segoe UI or DejaVu Sans to render diagram text")


class Scene:
    def __init__(self, width, height, title, description, language):
        self.width, self.height = width, height
        self.title, self.description, self.language = title, description, language
        self.shapes = []
        self.routes = []

    def rect(self, x, y, w, h, fill, stroke=None, radius=12, dash=False, width=1.5):
        self.shapes.append(("rect", (x, y, w, h, fill, stroke, radius, dash, width)))

    def ellipse(self, x, y, w, h, fill, stroke=None, width=1.5):
        self.shapes.append(("ellipse", (x, y, w, h, fill, stroke, width)))

    def text(self, x, y, value, size=17, bold=False, color=INK, anchor="start", max_width=None):
        # Fail during authoring if either translation spills outside its allocated space.
        if max_width is not None and font(size, bold).getlength(value) > max_width:
            raise ValueError(f"Text exceeds {max_width}px: {value!r}")
        self.shapes.append(("text", (x, y, value, size, bold, color, anchor)))

    def lines(self, x, y, values, size=17, gap=26, color=MUTED, max_width=None):
        for index, value in enumerate(values):
            self.text(x, y + index * gap, value, size, color=color, max_width=max_width)

    def line(self, points, color=MUTED, width=1.6, dash=False, arrow=False, animate=False):
        points = tuple(points)
        self.shapes.append(("line", (points, color, width, dash)))
        if arrow:
            a, b = points[-2:]
            angle = math.atan2(b[1] - a[1], b[0] - a[0])
            triangle = (b, (b[0] - 8 * math.cos(angle - .45), b[1] - 8 * math.sin(angle - .45)),
                        (b[0] - 8 * math.cos(angle + .45), b[1] - 8 * math.sin(angle + .45)))
            self.shapes.append(("polygon", (triangle, color)))
        if animate:
            self.routes.append((points, color))

    def cylinder(self, x, y, w, h, title, body, fill, stroke):
        self.rect(x, y + 13, w, h - 26, fill, radius=0)
        self.ellipse(x, y + h - 26, w, 26, fill, stroke)
        self.rect(x + 1, y + 15, w - 2, h - 29, fill, radius=0)
        self.line(((x, y + 13), (x, y + h - 13)), stroke)
        self.line(((x + w, y + 13), (x + w, y + h - 13)), stroke)
        self.ellipse(x, y, w, 26, fill, stroke)
        self.text(x + w / 2, y + 46, title, 20, True, anchor="middle", max_width=w - 30)
        self.lines(x + 18, y + 69, body, 15, 22, max_width=w - 36)

    def svg(self):
        # Ignore the generated SVG header while licensing this Python source.
        # REUSE-IgnoreStart
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" aria-labelledby="title desc" lang="{self.language}">',
                 '<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP\n     SPDX-License-Identifier: Apache-2.0 -->',
                 f'<title id="title">{escape(self.title)}</title><desc id="desc">{escape(self.description)}</desc>',
                 '<style>text{font-family:"Segoe UI","DejaVu Sans",Arial,sans-serif}</style>']
        # REUSE-IgnoreEnd
        for kind, values in self.shapes:
            if kind == "rect":
                x, y, w, h, fill, stroke, radius, dash, width = values
                parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"' +
                             (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') +
                             (' stroke-dasharray="6 5"' if dash else '') + '/>')
            elif kind == "ellipse":
                x, y, w, h, fill, stroke, width = values
                parts.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" fill="{fill}"' +
                             (f' stroke="{stroke}" stroke-width="{width}"' if stroke else '') + '/>')
            elif kind == "text":
                x, y, value, size, bold, color, anchor = values
                parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(value)}</text>')
            elif kind == "line":
                points, color, width, dash = values
                parts.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in points)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"' +
                             (' stroke-dasharray="5 5"' if dash else '') + '/>')
            elif kind == "polygon":
                points, color = values
                parts.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in points)}" fill="{color}"/>')
        return "\n".join(parts) + "\n</svg>\n"

    def raster(self, scale=2):
        image = Image.new("RGB", (self.width * scale, self.height * scale), "white")
        draw = ImageDraw.Draw(image)
        for kind, values in self.shapes:
            if kind == "rect":
                x, y, w, h, fill, stroke, radius, dash, width = values
                box = (x * scale, y * scale, (x + w) * scale, (y + h) * scale)
                draw.rounded_rectangle(box, radius * scale, fill=None if fill == "none" else fill,
                                       outline=stroke if not dash else None, width=round(width * scale))
                if dash and stroke:
                    # Rounded corners are cosmetic; dashed boundaries use an inset polyline.
                    points = ((x+radius, y), (x+w-radius, y), (x+w, y+radius), (x+w, y+h-radius),
                              (x+w-radius, y+h), (x+radius, y+h), (x, y+h-radius), (x, y+radius), (x+radius, y))
                    self._stroke(draw, points, stroke, width, True, scale)
            elif kind == "ellipse":
                x, y, w, h, fill, stroke, width = values
                draw.ellipse((x*scale, y*scale, (x+w)*scale, (y+h)*scale), fill, stroke, round(width*scale))
            elif kind == "text":
                x, y, value, size, bold, color, anchor = values
                draw.text((x*scale, y*scale), value, font=font(size, bold, scale), fill=color,
                          anchor={"start": "ls", "middle": "ms", "end": "rs"}[anchor])
            elif kind == "line":
                self._stroke(draw, *values, scale)
            elif kind == "polygon":
                points, color = values
                draw.polygon([(x*scale, y*scale) for x,y in points], color)
        return image

    @staticmethod
    def _stroke(draw, points, color, width, dash, scale):
        if not dash:
            draw.line([(x*scale, y*scale) for x,y in points], color, round(width*scale), joint="curve")
            return
        for a, b in zip(points, points[1:]):
            distance = math.dist(a, b)
            for start in range(0, math.ceil(distance), 10):
                end = min(start + 5, distance)
                coords = [(scale*(a[0]+(b[0]-a[0])*v/distance), scale*(a[1]+(b[1]-a[1])*v/distance)) for v in (start,end)]
                draw.line(coords, color, round(width*scale))


def point_on_route(points, fraction):
    lengths = [math.dist(a, b) for a,b in zip(points, points[1:])]
    offset = fraction * sum(lengths)
    for index, length in enumerate(lengths):
        if offset <= length:
            a, b = points[index:index+2]
            return a[0]+(b[0]-a[0])*offset/length, a[1]+(b[1]-a[1])*offset/length
        offset -= length
    return points[-1]


def save_animation(scene, path, source_hash, frame_count=64):
    """Animate only connector dots; text and boxes stay completely still."""
    scale = 2
    base = scene.raster(scale)
    preview = base.resize((scene.width, scene.height), Image.Resampling.LANCZOS)
    palette = preview.quantize(colors=224)
    colors = palette.getpalette()
    # Ensure the marker colors are also in the shared palette (stable delta frames).
    for index, color in enumerate(dict.fromkeys(color for _,color in scene.routes)):
        colors[3*(224+index):3*(225+index)] = ImageColor.getrgb(color)
    palette.putpalette(colors)
    frames = []
    for frame in range(frame_count):
        image = base.copy()
        draw = ImageDraw.Draw(image)
        for index, (points, color) in enumerate(scene.routes):
            x, y = point_on_route(points, (frame/frame_count + index*.173) % 1)
            # A white rim keeps a moving dot legible over both lines and pastel boxes.
            draw.ellipse(((x-5)*scale, (y-5)*scale, (x+5)*scale, (y+5)*scale), "white")
            draw.ellipse(((x-3.3)*scale, (y-3.3)*scale, (x+3.3)*scale, (y+3.3)*scale), color)
        small = image.resize((scene.width, scene.height), Image.Resampling.LANCZOS)
        frames.append(small.quantize(palette=palette, dither=Image.Dither.NONE))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0,
                   disposal=1, optimize=True, comment=f"DX-OS source sha256:{source_hash}".encode("ascii"))
    return preview
