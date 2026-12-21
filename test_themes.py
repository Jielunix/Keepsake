import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from keepsake import themes
from keepsake.__main__ import page
from keepsake.collection import database, gallery


class ThemeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, KEEPSAKE_HOME=folder.name)
        env.start()
        self.addCleanup(env.stop)

    def test_catalog_is_data(self):
        catalog = themes.catalog()
        for key, layout in (("classic", "cabinet"), ("library", "list"), ("scrapbook", "album")):
            self.assertEqual(catalog[key]["layout"], layout)
            themes.validate(catalog[key])
        example = dict(catalog["classic"], name="</script><script>foo()")
        with patch("keepsake.__main__.catalog", return_value={"example": example}):
            body = page().split('id="interface-themes">')[1].split("</script>")[0]
        self.assertNotIn("<", body)
        self.assertEqual(json.loads(body)["example"], example)

    def test_new_palette_and_bad_files_do_not_change_other_layouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            base = themes.catalog()["classic"]
            extra = dict(base, name="Sunrise", colors={**base["colors"], "ink": ["#391001", "#ffeeda"]})
            (folder / "classic.json").write_text(json.dumps(base))
            (folder / "sunrise.json").write_text(json.dumps(extra))
            (folder / "bad.json").write_text('{"script": "foo()"}')
            with self.assertLogs(level="WARNING"):
                self.assertEqual(themes._load(folder), {"classic": base, "sunrise": extra})

    def test_theme_format_rejects_unsupported_values(self):
        base = themes.catalog()["classic"]
        for change in ({"version": True}, {"version": 2}, {"css": "body{}"}, {"script": "foo()"},
                       {"layout": "../other"}, {"font": "url(remote)"}, {"name": ""},
                       {"colors": {}}, {"colors": {**base["colors"], "custom": ["#112233"]}},
                       {"colors": {**base["colors"], "ink": ["#123456", "url(remote)"]}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                themes.validate({**base, **change})

    def test_upgrade_and_visual_changes_preserve_discovery(self):
        with database() as db:
            for table in ("preferences", "scans", "reviewed", "live", "links", "excluded", "dismissed", "discovery", "goal_records"):
                db.execute("DROP TABLE "+table)
            db.execute("ALTER TABLE goals DROP COLUMN target")
            db.execute("ALTER TABLE moments DROP COLUMN target")
            db.execute("CREATE TABLE preferences(appearance TEXT, model TEXT, endpoint TEXT, last_input TEXT)")
            db.execute("INSERT INTO preferences VALUES('dark','small','https://example.com/chat','hash')")
            db.execute("INSERT INTO settings VALUES('memory')")
            db.execute("PRAGMA user_version=3")
        state = gallery({})
        self.assertEqual(state["preferences"]["interfaceTheme"], "classic")
        self.assertEqual(state["preferences"]["appearance"], "dark")
        for theme, mode in (("library", "system"), ("scrapbook", "dark"), ("classic", "light")):
            gallery(dict(action="display", interfaceTheme=theme, appearance=mode))
            saved = gallery({})
            self.assertEqual(saved["sources"], ["memory"])
            self.assertEqual(saved["preferences"], dict(interfaceTheme=theme, appearance=mode,
                                                       model="small", endpoint="https://example.com/chat"))
        with database() as db:
            self.assertEqual(db.execute("SELECT last_input FROM preferences").fetchone()[0], "hash")

    def test_combined_save_and_invalid_selection_rollback(self):
        prefs = dict(action="sources", sources=["conversation"], model="", appearance="light")
        gallery(dict(prefs, interfaceTheme="scrapbook"))
        # Older gallery requests can omit the interface choice.
        saved = gallery(prefs)["preferences"]
        self.assertEqual(saved["interfaceTheme"], "scrapbook")
        for key, mode in (("missing", "dark"), ("classic", "invalid"), ([], "system")):
            with self.assertRaises(ValueError):
                gallery(dict(prefs, interfaceTheme=key, appearance=mode, sources=[]))
            self.assertEqual(gallery({})["preferences"], saved)
            self.assertEqual(gallery({})["sources"], ["conversation"])
