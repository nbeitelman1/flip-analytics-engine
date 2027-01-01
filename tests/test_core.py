import unittest

from flip_analytics import (
    category_summary,
    classify_title,
    detect_age,
    detect_brand,
    margin,
    parse_price,
    selling_margin,
)
from flip_analytics.adapters.base import StubSource, load_listings_json
from flip_analytics.listings import Listing
from flip_analytics.refresh import dedupe_by_title_price, diff_new


class TestParsing(unittest.TestCase):
    def test_price(self):
        self.assertEqual(parse_price("$1,250"), 1250.0)
        self.assertEqual(parse_price("Free"), 0.0)
        self.assertIsNone(parse_price("make offer"))


class TestClassify(unittest.TestCase):
    def test_categories(self):
        self.assertIn("Dressers", classify_title("Solid wood dresser"))
        self.assertIn("Nightstand pairs", classify_title("Pair of nightstands"))
        self.assertNotIn("Nightstand pairs", classify_title("Single nightstand"))
        self.assertIn("Desks", classify_title("Writing desk"))
        self.assertNotIn("Desks", classify_title("Desktop computer"))


class TestPricing(unittest.TestCase):
    def test_summary_and_margin(self):
        items = [
            Listing(title="a", price_dollars=100.0, category="Dressers"),
            Listing(title="b", price_dollars=200.0, category="Dressers"),
            Listing(title="c", price_dollars=50.0, category="Dressers"),
        ]
        s = category_summary("Dressers", items)
        self.assertEqual(s.sample_size, 3)
        self.assertEqual(s.median_dollars, 100.0)
        self.assertEqual(s.under_ceiling, 2)
        m = margin(Listing(title="x", price_dollars=75.0,
                           resale_low_dollars=400.0, resale_high_dollars=500.0))
        self.assertEqual((m.low_dollars, m.high_dollars), (325.0, 425.0))

    def test_selling_margin(self):
        out = selling_margin(50.0, 180.0, days_to_sell=4)
        self.assertEqual(out["grossDollars"], 130.0)
        self.assertTrue(out["meetsThreeXRule"])


class TestDossier(unittest.TestCase):
    def test_brand_and_age(self):
        self.assertEqual(detect_brand("Thomasville dining set", ""), "Thomasville")
        self.assertIn("verify in person", detect_age("Vintage 1970s dresser", ""))


class TestRefresh(unittest.TestCase):
    def test_dedupe_and_diff(self):
        a = Listing(title="Desk", price_dollars=40.0, source_ref="ref-1")
        b = Listing(title="Desk", price_dollars=40.0, source_ref="ref-2")
        c = Listing(title="Dresser", price_dollars=90.0, source_ref="ref-3")
        self.assertEqual(len(dedupe_by_title_price([a, b, c])), 2)
        self.assertEqual(diff_new([a, c], {"ref-1"}), [c])

    def test_stub_explains_itself(self):
        with self.assertRaises(NotImplementedError):
            StubSource().fetch(["dresser"], 20.0)


if __name__ == "__main__":
    unittest.main()
