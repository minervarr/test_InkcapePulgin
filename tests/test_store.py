import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from presentacion.store import (
    Library,
    TextStyle,
    default_library,
    load_library,
    save_library,
)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "tipografia.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_default_library_has_styles(self):
        library = default_library()
        self.assertTrue(library.styles)
        self.assertIn("Título", [style.name for style in library.styles])

    def test_load_creates_file_with_defaults(self):
        library = load_library(self.path)
        self.assertTrue(self.path.is_file())
        self.assertTrue(library.styles)
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(payload["version"], 1)

    def test_groups_are_persisted(self):
        library = load_library(self.path)
        group = library.add_group("Mis serif")
        self.assertEqual(library.add_fonts_to_group(group.id, ["Fira Sans"]), 1)
        self.assertEqual(library.add_fonts_to_group(group.id, ["Fira Sans"]), 0)
        save_library(library, self.path)

        reloaded = load_library(self.path)
        self.assertEqual(len(reloaded.font_groups), 1)
        self.assertEqual(reloaded.font_groups[0].name, "Mis serif")
        self.assertEqual(reloaded.font_groups[0].fonts, ["Fira Sans"])

    def test_group_rename_collision(self):
        library = Library()
        first = library.add_group("Proyecto")
        second = library.add_group("Proyecto")
        self.assertNotEqual(first.name, second.name)
        library.rename_group(second.id, "Proyecto")
        self.assertEqual(second.name, "Proyecto (2)")

    def test_font_remove(self):
        library = Library()
        group = library.add_group("Grupo")
        library.add_fonts_to_group(group.id, ["A", "B", "C"])
        self.assertEqual(
            library.remove_fonts_from_group(group.id, ["B"]),
            1,
        )
        self.assertEqual(group.fonts, ["A", "C"])

    def test_style_upsert_and_unique_name(self):
        library = Library()
        style = TextStyle.create("Cuerpo")
        library.upsert_style(style)
        another = TextStyle.create("Cuerpo")
        library.upsert_style(another)
        self.assertEqual(style.name, "Cuerpo")
        self.assertEqual(another.name, "Cuerpo (2)")

        style.font_size = 40
        library.upsert_style(style)
        self.assertEqual(len(library.styles), 2)
        self.assertEqual(library.find_style(style.id).font_size, 40)

    def test_style_delete_and_duplicate(self):
        library = Library()
        style = TextStyle.create("Original")
        library.upsert_style(style)
        duplicate = library.dup_style(style)
        self.assertNotEqual(duplicate.id, style.id)
        self.assertIn("Copia", duplicate.name)
        self.assertTrue(library.delete_style(style.id))
        self.assertIsNone(library.find_style(style.id))


if __name__ == "__main__":
    unittest.main()
