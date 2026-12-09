"""Tests for the NEXORA GROWTH KIT build. Run: npm run test:kit (python3 -m unittest discover -s tests -p 'test_*.py')"""
import importlib
import os
import sys
import tempfile
import unittest

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
PRODUCT = os.path.join(os.path.dirname(HERE), "product")
sys.path.insert(0, PRODUCT)
sys.path.insert(0, os.path.join(PRODUCT, "content"))
import build_kit  # noqa: E402

LANGS = ("es", "en")


class KitContentTest(unittest.TestCase):
    def setUp(self):
        self.K = {l: importlib.import_module(f"kit_{l}") for l in LANGS}

    def test_twenty_unique_prompts_per_language(self):
        for l, K in self.K.items():
            ids = [p["id"] for p in K.PROMPTS]
            self.assertEqual(len(ids), 20, l)
            self.assertEqual(len(set(ids)), 20, l)
            for p in K.PROMPTS:
                for field in ("module", "title", "when", "prompt", "example"):
                    self.assertTrue(p[field].strip(), f"{l} {p['id']} {field}")
                self.assertIn("[", p["prompt"], f"{l} {p['id']} should have [variables]")

    def test_prompts_cover_six_modules_and_match_across_languages(self):
        mods = lambda K: [p["module"] for p in K.PROMPTS]  # noqa: E731
        self.assertEqual(mods(self.K["es"]), mods(self.K["en"]))
        self.assertEqual(len(set(mods(self.K["es"]))), 6)

    def test_language_parity(self):
        es, en = self.K["es"], self.K["en"]
        for name in ("CALENDAR", "IDEAS", "SCRIPTS", "CAMPAIGNS", "RESULTS", "LEADS", "METRICS"):
            a, b = getattr(es, name), getattr(en, name)
            self.assertEqual(len(a["headers"]), len(b["headers"]), name)
            self.assertEqual(len(a["examples"]), len(b["examples"]), name)
        self.assertEqual(len(es.POSTS["rows"]), len(en.POSTS["rows"]))
        self.assertEqual(len(es.MESSAGES["rows"]), len(en.MESSAGES["rows"]))
        self.assertEqual(len(es.ICP), len(en.ICP))
        self.assertEqual(len(es.OFFER), len(en.OFFER))
        for key in build_kit.LIST_KEYS:
            self.assertEqual(len(es.LISTS[key]), len(en.LISTS[key]), key)

    def test_example_values_are_valid_list_options(self):
        for l, K in self.K.items():
            L = K.LISTS
            for row in K.LEADS["examples"]:
                self.assertIn(row[5], L["sources"], l)
                self.assertIn(row[8], L["lead_status"], l)
            for row in K.CALENDAR["examples"]:
                self.assertIn(row[0], L["channels"], l)
                self.assertIn(row[1], L["formats"], l)
                self.assertIn(row[2], L["pillars"], l)
                self.assertIn(row[7], L["content_status"], l)
            for row in K.IDEAS["examples"]:
                self.assertIn(row[1], L["pillars"])
                self.assertIn(row[2], L["formats"])
                self.assertIn(row[3], L["channels"])
                self.assertIn(row[4], L["priority"])
            for row in K.CAMPAIGNS["examples"]:
                self.assertIn(row[11], L["campaign_status"])
            self.assertIn(L["won"], L["lead_status"])
            self.assertIn(L["lost"], L["lead_status"])
            self.assertEqual(len(K.MESSAGES["rows"]), 16)
            self.assertEqual(len(K.POSTS["rows"]), 8)
            self.assertEqual(len(K.ICP), 14)


class KitWorkbookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.files = {}
        for l in LANGS:
            K = build_kit.load(l)
            full = os.path.join(cls.tmp.name, f"full-{l}.xlsx")
            demo = os.path.join(cls.tmp.name, f"demo-{l}.xlsx")
            build_kit.build_full(K, full)
            build_kit.build_demo(K, demo)
            cls.files[l] = (K, full, demo)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_full_workbook_has_14_visible_sheets_and_hidden_lists(self):
        for l, (K, full, _) in self.files.items():
            wb = load_workbook(full)
            visible = [ws.title for ws in wb.worksheets if ws.sheet_state == "visible"]
            self.assertEqual(len(visible), 14, (l, visible))
            self.assertEqual(wb[K.SHEETS["lists"]].sheet_state, "hidden")
            self.assertEqual(wb.sheetnames[0], K.SHEETS["start"])
            self.assertEqual(wb.sheetnames[-1], K.SHEETS["lists"])

    def test_prompts_sheet_contains_20_prompts(self):
        for l, (K, full, _) in self.files.items():
            ws = load_workbook(full)[K.SHEETS["prompts"]]
            ids = [ws.cell(row=r, column=1).value for r in range(build_kit.FIRST, build_kit.FIRST + 25)]
            self.assertEqual([i for i in ids if i], [p["id"] for p in K.PROMPTS])

    def test_dashboard_and_leads_have_formulas_and_validations(self):
        for l, (K, full, _) in self.files.items():
            wb = load_workbook(full)
            dash = wb[K.SHEETS["dashboard"]]
            formulas = [c.value for row in dash.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=")]
            self.assertGreaterEqual(len(formulas), 12 + len(K.LISTS["lead_status"]) + len(K.LISTS["sources"]))
            self.assertTrue(any("COUNTIFS" in f for f in formulas))
            self.assertEqual(len(dash._charts), 1)
            leads = wb[K.SHEETS["leads"]]
            self.assertTrue(str(leads.cell(row=build_kit.FIRST, column=12).value).startswith("=IF("))
            self.assertGreaterEqual(len(leads.data_validations.dataValidation), 2)

    def test_start_sheet_links_point_to_existing_sheets(self):
        for l, (K, full, demo) in self.files.items():
            for path in (full, demo):
                wb = load_workbook(path)
                links = [c.hyperlink.location or c.hyperlink.target for row in wb[K.SHEETS["start"]].iter_rows() for c in row if c.hyperlink]
                self.assertTrue(links)
                for link in links:
                    name = link.lstrip("#").rsplit("!", 1)[0].strip("'")
                    self.assertIn(name, wb.sheetnames, (l, path, link))

    def test_demo_is_limited(self):
        for l, (K, _, demo) in self.files.items():
            wb = load_workbook(demo)
            visible = [ws.title for ws in wb.worksheets if ws.sheet_state == "visible"]
            self.assertEqual(visible, [K.SHEETS[k] for k in ("start", "calendar", "leads", "prompts")])
            ws = wb[K.SHEETS["prompts"]]
            ids = [ws.cell(row=r, column=1).value for r in range(build_kit.FIRST, build_kit.FIRST + 10) if ws.cell(row=r, column=1).value]
            self.assertEqual(ids, K.DEMO_PROMPT_IDS)

    def test_markdown_converter(self):
        out = build_kit.md_to_html("# T\n\n- a **b**\n- c\n\n| x | y |\n| --- | --- |\n| 1 | 2 |\n\n> q")
        self.assertIn("<h1>T</h1>", out)
        self.assertIn("<li>a <strong>b</strong></li>", out)
        self.assertIn("<td>1</td>", out)
        self.assertIn("<blockquote>q</blockquote>", out)


if __name__ == "__main__":
    unittest.main()
