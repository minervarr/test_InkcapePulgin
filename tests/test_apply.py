import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import inkex
except ModuleNotFoundError:
    # Inkscape ships inkex outside the normal Python path; try the usual places.
    for _candidate in (
        "/usr/share/inkscape/extensions",
        "/usr/local/share/inkscape/extensions",
        "/app/share/inkscape/extensions",
    ):
        if Path(_candidate, "inkex").is_dir():
            sys.path.append(_candidate)
            break
    try:
        import inkex
    except ModuleNotFoundError:
        raise unittest.SkipTest(
            "inkex not found; install Inkscape or set PYTHONPATH to its extensions folder"
        )

from presentacion.apply import (
    apply_style_to_text,
    collect_selected_text,
    count_tagged_texts,
    update_tagged_texts,
)
from presentacion.store import TextStyle

SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600">
  <text id="title" x="20" y="80"
        style="font-family:sans-serif;font-size:20px;fill:#000000">Título</text>
  <text id="body" x="20" y="140"
        style="font-family:serif;font-size:16px;fill:#000000">
    <tspan id="line1">Primera línea</tspan>
    <tspan id="line2" style="font-weight:700">Segunda línea</tspan>
  </text>
  <g id="group">
    <text id="caption" x="20" y="220">Pie</text>
  </g>
</svg>
"""


class ApplyTests(unittest.TestCase):
    def setUp(self):
        self.svg = inkex.load_svg(io.BytesIO(SVG.encode("utf-8"))).getroot()

    def _style(self, **changes):
        style = TextStyle(
            id="sty_test",
            name="Prueba",
            font_family="Fira Sans",
            font_size=32,
            unit="px",
            font_weight=600,
            font_style="italic",
            line_height=1.4,
            letter_spacing=1.5,
            fill="#123456",
            fill_opacity=0.8,
        )
        for key, value in changes.items():
            setattr(style, key, value)
        return style

    def test_selection_of_text_object(self):
        self.svg.selection.set("body")
        texts = collect_selected_text(self.svg)
        self.assertEqual([text.get("id") for text in texts], ["body"])

    def test_selection_of_group_finds_text(self):
        self.svg.selection.set("group")
        texts = collect_selected_text(self.svg)
        self.assertEqual([text.get("id") for text in texts], ["caption"])

    def test_apply_to_text_and_tspans(self):
        self.svg.selection.set("body")
        text = collect_selected_text(self.svg)[0]
        apply_style_to_text(text, self._style())

        self.assertEqual(text.get("data-tipografia"), "sty_test")
        self.assertEqual(text.style["font-family"], '"Fira Sans"')
        self.assertEqual(text.style["font-size"], "32px")
        self.assertEqual(text.style["font-weight"], "600")
        self.assertEqual(text.style["font-style"], "italic")
        self.assertEqual(text.style["line-height"], "1.4")
        self.assertEqual(text.style["letter-spacing"], "1.5px")
        self.assertEqual(text.style["fill"], "#123456")
        self.assertEqual(text.style["fill-opacity"], "0.8")

        for tspan in text.iter():
            if tspan is text:
                continue
            self.assertEqual(tspan.style["font-weight"], "600")
            self.assertEqual(tspan.style["font-family"], '"Fira Sans"')

    def test_update_tagged_texts(self):
        self.svg.selection.set("title")
        text = collect_selected_text(self.svg)[0]
        style = self._style()
        apply_style_to_text(text, style)
        self.assertEqual(count_tagged_texts(self.svg, style.id), 1)

        style.font_size = 48
        style.fill = "#abcdef"
        updated = update_tagged_texts(self.svg, style)
        self.assertEqual(updated, 1)
        self.assertEqual(text.style["font-size"], "48px")
        self.assertEqual(text.style["fill"], "#abcdef")

    def test_generic_family_is_not_quoted(self):
        self.svg.selection.set("title")
        text = collect_selected_text(self.svg)[0]
        apply_style_to_text(text, self._style(font_family="serif"))
        self.assertEqual(text.style["font-family"], "serif")


if __name__ == "__main__":
    unittest.main()
