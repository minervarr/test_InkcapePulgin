from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from presentacion.fonts import (
    GENERIC_FAMILIES,
    family_from_file,
    import_font_file,
    list_fonts,
    normalize,
)


def _system_font() -> Path | None:
    fc_match = shutil.which("fc-match")
    if not fc_match:
        return None
    try:
        result = subprocess.run(
            [fc_match, "Fira Sans", "-f", "%{file}"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    path = Path(result.stdout.strip())
    if path.is_file() and path.suffix.lower() in {".ttf", ".otf", ".ttc"}:
        return path
    return None


class FontTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Árbol"), "arbol")
        self.assertEqual(normalize("FIRA SANS"), "fira sans")

    def test_list_fonts_has_entries_and_generics(self):
        fonts = list_fonts(refresh=True)
        self.assertTrue(fonts)
        names = {font.family for font in fonts}
        for generic in GENERIC_FAMILIES:
            self.assertIn(generic, names)

    def test_import_font_into_temp_dir(self):
        source = _system_font()
        if source is None:
            self.skipTest("No hay una fuente del sistema para probar.")

        with tempfile.TemporaryDirectory() as temp:
            env = {
                "PRESENTACIONES_FONT_DIR": temp,
                "PRESENTACIONES_SKIP_FC_CACHE": "1",
            }
            with patch.dict(os.environ, env, clear=False):
                result = import_font_file(source)
                self.assertTrue(result.destination.is_file())
                self.assertEqual(result.destination.parent, Path(temp))
                self.assertTrue(result.family)
                self.assertEqual(result.family, family_from_file(result.destination))

                with self.assertRaises(FileExistsError):
                    import_font_file(source)

                result2 = import_font_file(source, overwrite=True)
                self.assertTrue(result2.destination.is_file())


if __name__ == "__main__":
    unittest.main()
