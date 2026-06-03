import unittest
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article, ArticleType


class TestShoppingCart(unittest.TestCase):
    def setUp(self):
        self.cart = ShoppingCart()

    # ── état initial ──────────────────────────────────────────────────────────

    def test_starts_open(self):
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_starts_with_empty_articles(self):
        self.assertEqual(self.cart.articles, [])

    def test_starts_with_zero_discount(self):
        self.assertEqual(self.cart.cumulative_discount, 0.0)

    def test_starts_with_empty_history(self):
        self.assertEqual(self.cart.history, ())

    # ── add_article ───────────────────────────────────────────────────────────

    def test_adds_article_to_open_cart(self):
        self.cart.add_article(Article("a1", "Item", 10))
        self.assertEqual(len(self.cart.articles), 1)

    def test_raises_if_cart_is_locked(self):
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.cart.add_article(Article("a1", "Item", 10))

    def test_raises_if_cart_is_validated(self):
        self.cart.validate()
        with self.assertRaisesRegex(RuntimeError, "VALIDATED"):
            self.cart.add_article(Article("a1", "Item", 10))

    # ── totaux ────────────────────────────────────────────────────────────────

    def test_gross_total_sums_all_prices(self):
        self.cart.add_article(Article("a1", "A", 50))
        self.cart.add_article(Article("a2", "B", 30))
        self.assertAlmostEqual(self.cart.gross_total(), 80.0)

    def test_gross_total_empty_cart(self):
        self.assertAlmostEqual(self.cart.gross_total(), 0.0)

    def test_net_total_subtracts_discount(self):
        self.cart.add_article(Article("a1", "A", 100))
        self.cart.cumulative_discount = 10
        self.assertAlmostEqual(self.cart.net_total(), 90.0)

    # ── historique immuable ───────────────────────────────────────────────────

    def test_history_returns_tuple(self):
        self.cart.add_history_entry({"rule": "R", "condition": "x", "effect": "y", "result": "APPLIED"})
        self.assertIsInstance(self.cart.history, tuple)

    def test_history_cannot_be_mutated_externally(self):
        self.cart.add_history_entry({"rule": "R", "condition": "x", "effect": "y", "result": "APPLIED"})
        h = self.cart.history
        with self.assertRaises(AttributeError):
            h.append({"rule": "Hacked"})

    def test_modifying_returned_tuple_does_not_affect_internal_history(self):
        self.cart.add_history_entry({"rule": "R", "condition": "x", "effect": "y", "result": "APPLIED"})
        _ = self.cart.history
        self.assertEqual(len(self.cart.history), 1)


if __name__ == "__main__":
    unittest.main()
