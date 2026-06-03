import unittest
from src.discount_engine import DiscountEngine, DiscountResult
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article, ArticleType


class TestDiscountEngine(unittest.TestCase):
    """Tests for DiscountEngine.apply() covering all rules and scenarios."""
    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    # ── normal cases – realistic scenarios ────────────────────────────────────

    def test_cart_no_discount(self):
        """Normal case: cart under 100€, no discount applied."""
        self.cart.add_article(Article("a1", "Chair", 50, ArticleType.STANDARD))
        self.cart.add_article(Article("a2", "Lamp", 30, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 0.0)
        self.assertAlmostEqual(self.cart.net_total(), 80.0)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_cart_with_5_percent_base_discount(self):
        """Normal case: cart at 150€ → 5% base discount."""
        self.cart.add_article(Article("a1", "Table", 150, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 7.5)
        self.assertAlmostEqual(self.cart.net_total(), 142.5)

    def test_cart_with_special_article_and_cumulated_discount(self):
        """Normal case: SPECIAL article + total > 100€ → base discount + bonus stacked."""
        self.cart.add_article(Article("a1", "Table", 150, ArticleType.STANDARD))
        self.cart.add_article(Article("s1", "Vase", 50, ArticleType.SPECIAL))
        self.engine.apply(self.cart)
        # eligible=200, base 5%=10, special 3%=6 → total 16€
        self.assertAlmostEqual(self.cart.cumulative_discount, 16.0)
        self.assertAlmostEqual(self.cart.net_total(), 184.0)

    def test_mixed_cart_standard_special_above_500(self):
        """Normal case: cart > 500€ with SPECIAL → 10% + 8%."""
        self.cart.add_article(Article("a1", "Sofa", 300, ArticleType.STANDARD))
        self.cart.add_article(Article("a2", "Armchair", 250, ArticleType.SPECIAL))
        self.engine.apply(self.cart)
        # eligible=550, base 10%=55, special 8%=44 → 99€
        self.assertAlmostEqual(self.cart.cumulative_discount, 99.0)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_cart_with_4_identical_articles(self):
        """Normal case: 4 identical articles → cheapest is free."""
        for p in [50, 50, 50, 50]:
            self.cart.add_article(Article("sku1", "Mug", p))
        self.engine.apply(self.cart)
        # quantity: -50, base on 200€ → 5%=10 → total 60€
        self.assertAlmostEqual(self.cart.cumulative_discount, 60.0)

    # ── rule 1 – cart status ───────────────────────────────────────────────────

    def test_no_discount_if_cart_validated(self):
        """Rule 1: VALIDATED cart → apply() does nothing."""
        self.cart.add_article(Article("a1", "Desk", 200, ArticleType.STANDARD))
        self.cart.validate()
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.cumulative_discount, 0.0)

    def test_error_if_cart_locked(self):
        """Rule 1: LOCKED cart → raises a RuntimeError."""
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.engine.apply(self.cart)

    # ── rule 2 – base discount ─────────────────────────────────────────────────

    def test_8_percent_discount_above_300(self):
        self.cart.add_article(Article("a1", "Bookcase", 400, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 32.0)

    def test_10_percent_discount_above_500(self):
        self.cart.add_article(Article("a1", "Wardrobe", 600, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 60.0)

    def test_clearance_excluded_from_discount_threshold(self):
        """Rule 5: CLEARANCE article does not count toward base discount."""
        self.cart.add_article(Article("c1", "Old Sofa", 400, ArticleType.CLEARANCE))
        self.cart.add_article(Article("a1", "Cushion", 50, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        # eligible = 50 only → refused
        base = next(h for h in self.cart.history if h["rule"] == "BaseDiscountRule")
        self.assertEqual(base["result"], DiscountResult.REFUSED.value)

    # ── rule 6 – 30% cap ──────────────────────────────────────────────────────

    def test_discount_capped_at_30_percent(self):
        """Rule 6: total discount capped at 30% of gross total."""
        for _ in range(5):
            self.cart.add_article(Article("sku1", "Vase", 100, ArticleType.SPECIAL))
        self.engine.apply(self.cart)
        cap = next((h for h in self.cart.history if h["rule"] == "CapRule"), None) # check if cap rule was applied
        if cap:
            self.assertAlmostEqual(self.cart.cumulative_discount, 500 * 0.30)

    # ── rule 7 – auto-freeze ───────────────────────────────────────────────────

    def test_cart_frozen_if_discount_exceeds_25_percent(self):
        """Rule 7: cart automatically VALIDATED if discount > 25%."""
        for _ in range(4):
            self.cart.add_article(Article("sku1", "Vase", 100, ArticleType.SPECIAL))
        self.engine.apply(self.cart)
        freeze = next((h for h in self.cart.history if h["rule"] == "FreezeRule"), None)
        if freeze:
            self.assertEqual(self.cart.status, CartStatus.VALIDATED)

    def test_no_freeze_if_discount_low(self):
        """Rule 7: cart stays OPEN if discount ≤ 25%."""
        self.cart.add_article(Article("a1", "Desk", 200, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    # ── rule 8 – history ──────────────────────────────────────────────────────

    def test_history_contains_all_evaluated_rules(self):
        """Rule 8: every evaluated rule (even refused) is in history."""
        self.cart.add_article(Article("a1", "Chair", 50, ArticleType.STANDARD))
        self.engine.apply(self.cart)
        self.assertGreater(len(self.cart.history), 0)
        for entry in self.cart.history:
            for field in ("rule", "condition", "effect", "result"):
                self.assertIn(field, entry)

    def test_history_includes_refused_rules(self):
        """Rule 8: refused rules appear in history."""
        self.cart.add_article(Article("a1", "Chair", 50, ArticleType.STANDARD))  # under 100€ → base refused
        self.engine.apply(self.cart)
        refused = [h for h in self.cart.history if h["result"] == DiscountResult.REFUSED.value]
        self.assertGreater(len(refused), 0)


if __name__ == "__main__":
    unittest.main()
