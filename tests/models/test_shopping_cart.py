import unittest
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article

class TestShoppingCart(unittest.TestCase):

    def setUp(self):
        self.cart = ShoppingCart()

    # ── normal cases ──────────────────────────────────────────────────────────

    def test_empty_cart_on_creation(self):
        """Normal case: a new cart is empty and OPEN."""
        self.assertEqual(self.cart.status, CartStatus.OPEN)
        self.assertEqual(self.cart.articles, [])
        self.assertEqual(self.cart.cumulative_discount, 0.0)

    def test_add_article_and_gross_total(self):
        """Normal case: add two articles and verify gross total."""
        self.cart.add_article(Article("a1", "Chair", 50.0))
        self.cart.add_article(Article("a2", "Table", 120.0))
        self.assertAlmostEqual(self.cart.gross_total(), 170.0)

    def test_net_total_after_discount(self):
        """Normal case: net total subtracts cumulative discount."""
        self.cart.add_article(Article("a1", "Chair", 100.0))
        self.cart.cumulative_discount = 5.0
        self.assertAlmostEqual(self.cart.net_total(), 95.0)

    # ── error cases ───────────────────────────────────────────────────────────

    def test_history_is_immutable(self):
        """Error case: history returns a tuple that cannot be modified."""
        self.cart.add_history_entry({"rule": "R", "condition": "x", "effect": "y", "result": "APPLIED"})
        h = self.cart.history
        self.assertIsInstance(h, tuple)
        with self.assertRaises(AttributeError):
            h.append({"rule": "Hack"})  # history should be immutable

    def test_error_add_article_to_locked_cart(self):
        """Error: cannot add an article to a LOCKED cart."""
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.cart.add_article(Article("a1", "Chair", 50.0))

    def test_error_add_article_to_validated_cart(self):
        """Error: cannot add an article to a VALIDATED cart."""
        self.cart.validate()
        with self.assertRaisesRegex(RuntimeError, "VALIDATED"):
            self.cart.add_article(Article("a1", "Chair", 50.0))


if __name__ == "__main__":
    unittest.main()
