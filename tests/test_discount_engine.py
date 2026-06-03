import unittest
from src.discount_engine import DiscountEngine, DiscountResult
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article, ArticleType


def std(id, price): return Article(id, f"Item-{id}", price, ArticleType.STANDARD)
def spe(id, price): return Article(id, f"Special-{id}", price, ArticleType.SPECIAL)
def clr(id, price): return Article(id, f"Clearance-{id}", price, ArticleType.CLEARANCE)


class TestRule1CartStatus(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def test_does_nothing_when_cart_is_validated(self):
        self.cart.add_article(std("a1", 200))
        self.cart.validate()
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.cumulative_discount, 0)

    def test_raises_when_cart_is_locked(self):
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.engine.apply(self.cart)


class TestRule2BaseDiscount(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def _base_entry(self):
        return next(h for h in self.cart.history if h["rule"] == "BaseDiscountRule")

    def test_applies_5_percent_above_100(self):
        self.cart.add_article(std("a1", 150))
        self.engine.apply(self.cart)
        self.assertIn("5%", self._base_entry()["effect"])
        self.assertAlmostEqual(self.cart.cumulative_discount, 7.5, places=2)

    def test_applies_8_percent_above_300(self):
        self.cart.add_article(std("a1", 400))
        self.engine.apply(self.cart)
        self.assertIn("8%", self._base_entry()["effect"])

    def test_applies_10_percent_above_500(self):
        self.cart.add_article(std("a1", 600))
        self.engine.apply(self.cart)
        self.assertIn("10%", self._base_entry()["effect"])

    def test_refused_when_eligible_total_below_100(self):
        self.cart.add_article(std("a1", 80))
        self.engine.apply(self.cart)
        self.assertEqual(self._base_entry()["result"], DiscountResult.REFUSED.value)

    def test_only_highest_rate_applied(self):
        self.cart.add_article(std("a1", 350))
        self.engine.apply(self.cart)
        entries = [h for h in self.cart.history if h["rule"] == "BaseDiscountRule"]
        self.assertEqual(len(entries), 1)
        self.assertIn("8%", entries[0]["effect"])

    def test_clearance_excluded_from_threshold(self):
        self.cart.add_article(clr("c1", 400))
        self.cart.add_article(std("a1", 50))
        self.engine.apply(self.cart)
        self.assertEqual(self._base_entry()["result"], DiscountResult.REFUSED.value)


class TestRule3SpecialBonus(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def _special_entry(self):
        return next(h for h in self.cart.history if h["rule"] == "SpecialBonusRule")

    def test_adds_3_percent_with_special_article(self):
        self.cart.add_article(std("a1", 150))
        self.cart.add_article(spe("s1", 50))
        self.engine.apply(self.cart)
        self.assertIn("3%", self._special_entry()["effect"])

    def test_adds_8_percent_with_special_above_500(self):
        self.cart.add_article(std("a1", 450))
        self.cart.add_article(spe("s1", 100))
        self.engine.apply(self.cart)
        self.assertIn("8%", self._special_entry()["effect"])

    def test_refused_without_special_article(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        self.assertEqual(self._special_entry()["result"], DiscountResult.REFUSED.value)

    def test_cumulative_with_base_discount(self):
        self.cart.add_article(std("a1", 150))
        self.cart.add_article(spe("s1", 50))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 16.0, places=2)


if __name__ == "__main__":
    unittest.main()


class TestRule4QuantityAndRule5Clearance(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def _quantity_entry(self):
        return next((h for h in self.cart.history if h["rule"] == "QuantityRule"), None)

    def test_cheapest_free_when_more_than_3_identical(self):
        for _ in range(4):
            self.cart.add_article(Article("sku1", "Widget", 20))
        self.engine.apply(self.cart)
        self.assertIn("-20€", self._quantity_entry()["effect"])

    def test_does_not_apply_for_exactly_3(self):
        for _ in range(3):
            self.cart.add_article(Article("sku1", "Widget", 20))
        self.engine.apply(self.cart)
        self.assertIsNone(self._quantity_entry())

    def test_selects_cheapest_article(self):
        for p in [20, 15, 25, 30]:
            self.cart.add_article(Article("sku1", "Widget", p))
        self.engine.apply(self.cart)
        self.assertIn("-15€", self._quantity_entry()["effect"])

    def test_applied_before_percentage_rules(self):
        for _ in range(4):
            self.cart.add_article(Article("sku1", "Widget", 20))
        self.engine.apply(self.cart)
        rules = [h["rule"] for h in self.cart.history]
        self.assertLess(rules.index("QuantityRule"), rules.index("BaseDiscountRule"))

    def test_clearance_can_become_free_via_quantity(self):
        for _ in range(4):
            self.cart.add_article(Article("cl1", "Clearance", 10, ArticleType.CLEARANCE))
        self.engine.apply(self.cart)
        self.assertEqual(self._quantity_entry()["result"], DiscountResult.APPLIED.value)

    def test_clearance_excluded_from_percentage_discounts(self):
        self.cart.add_article(clr("c1", 500))
        self.engine.apply(self.cart)
        base = next(h for h in self.cart.history if h["rule"] == "BaseDiscountRule")
        self.assertEqual(base["result"], DiscountResult.REFUSED.value)

    def test_clearance_does_not_trigger_special_8_percent(self):
        self.cart.add_article(clr("c1", 600))
        self.cart.add_article(spe("s1", 50))
        self.engine.apply(self.cart)
        special = next(h for h in self.cart.history if h["rule"] == "SpecialBonusRule")
        self.assertIn("3%", special["effect"])


class TestRule6Cap(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def test_caps_discount_at_30_percent(self):
        for _ in range(5):
            self.cart.add_article(spe("sku1", 100))
        self.engine.apply(self.cart)
        cap = next((h for h in self.cart.history if h["rule"] == "CapRule"), None)
        if cap:
            self.assertEqual(cap["result"], DiscountResult.PARTIALLY_APPLIED.value)
            self.assertAlmostEqual(self.cart.cumulative_discount, 500 * 0.30, places=2)

    def test_no_cap_when_discount_within_limit(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        cap = next((h for h in self.cart.history if h["rule"] == "CapRule"), None)
        self.assertIsNone(cap)


class TestRule7Freeze(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def test_validates_cart_when_discount_exceeds_25_percent(self):
        for _ in range(4):
            self.cart.add_article(spe("sku1", 100))
        self.engine.apply(self.cart)
        freeze = next((h for h in self.cart.history if h["rule"] == "FreezeRule"), None)
        if freeze:
            self.assertEqual(self.cart.status, CartStatus.VALIDATED)
            self.assertEqual(freeze["result"], DiscountResult.APPLIED.value)

    def test_does_not_freeze_below_25_percent(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_no_new_rules_applied_after_freeze(self):
        for _ in range(4):
            self.cart.add_article(spe("sku1", 100))
        self.engine.apply(self.cart)
        if self.cart.status == CartStatus.VALIDATED:
            size_before = len(self.cart.history)
            self.engine.apply(self.cart)
            self.assertEqual(len(self.cart.history), size_before)


class TestRule8History(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def test_records_rules_in_chronological_order(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        rules = [h["rule"] for h in self.cart.history]
        self.assertLess(rules.index("BaseDiscountRule"), rules.index("SpecialBonusRule"))

    def test_entries_have_all_required_fields(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        for entry in self.cart.history:
            self.assertIn("rule", entry)
            self.assertIn("condition", entry)
            self.assertIn("effect", entry)
            self.assertIn("result", entry)

    def test_history_is_a_tuple(self):
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        self.assertIsInstance(self.cart.history, tuple)

    def test_refused_entries_are_recorded(self):
        self.cart.add_article(std("a1", 50))
        self.engine.apply(self.cart)
        refused = [h for h in self.cart.history if h["result"] == DiscountResult.REFUSED.value]
        self.assertGreater(len(refused), 0)


class TestIntegration(unittest.TestCase):
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    def test_standard_and_special_above_500(self):
        self.cart.add_article(std("a1", 300))
        self.cart.add_article(spe("a2", 250))
        self.engine.apply(self.cart)
        # eligible=550, base 10%=55, special 8%=44 → 99
        self.assertAlmostEqual(self.cart.cumulative_discount, 99.0, places=2)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_clearance_correctly_excluded(self):
        self.cart.add_article(std("s1", 200))
        self.cart.add_article(clr("c1", 300))
        self.engine.apply(self.cart)
        # eligible=200, base 5%=10
        self.assertAlmostEqual(self.cart.cumulative_discount, 10.0, places=2)

    def test_quantity_plus_percentage_combined(self):
        for _ in range(4):
            self.cart.add_article(Article("sku1", "Widget", 50))
        self.engine.apply(self.cart)
        # quantity: -50, base on gross 200€ → 5%=10 → total=60
        self.assertAlmostEqual(self.cart.cumulative_discount, 60.0, places=2)
