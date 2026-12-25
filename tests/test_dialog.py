from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from presentacion.dialog import TypographyDialog
from presentacion.fonts import list_fonts
from presentacion.store import Library, TextStyle


def _gtk_available() -> bool:
    try:
        return Gtk.init_check()[0]
    except Exception:
        return False


@unittest.skipUnless(_gtk_available(), "No hay entorno gráfico para GTK.")
class DialogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(
            os.environ,
            {"PRESENTACIONES_CONFIG_DIR": self.temp.name},
            clear=False,
        )
        self.env.start()
        self.library = Library(
            styles=[
                TextStyle(
                    id="sty_test",
                    name="Prueba",
                    font_family="sans-serif",
                    font_size=32,
                )
            ]
        )
        self.applied = []

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def _dialog(self):
        return TypographyDialog(
            library=self.library,
            fonts=list_fonts(),
            apply_callback=lambda style: self.applied.append(style) or 1,
            update_callback=lambda style: 0,
            has_selection_callback=lambda: True,
            smoke_test=False,
        )

    def test_apply_saves_and_calls_callback(self):
        dialog = self._dialog()
        responses = []
        dialog.connect("response", lambda _dialog, response: responses.append(response))
        try:
            self.assertEqual(dialog.current_style_id, "sty_test")
            dialog._on_apply_clicked(None)
            self.assertEqual(len(self.applied), 1)
            self.assertEqual(self.applied[0].id, "sty_test")
            self.assertEqual(responses, [Gtk.ResponseType.OK])
        finally:
            dialog.destroy()

    def test_new_style_is_not_saved_until_save(self):
        dialog = self._dialog()
        try:
            before = len(self.library.styles)
            dialog._new_style(font_family="serif")
            self.assertTrue(dialog.current_is_new)
            self.assertEqual(len(self.library.styles), before)
            saved = dialog._save_current(update_existing=False, show_status=False)
            self.assertIsNotNone(saved)
            self.assertFalse(dialog.current_is_new)
            self.assertEqual(len(self.library.styles), before + 1)
        finally:
            dialog.destroy()


if __name__ == "__main__":
    unittest.main()
