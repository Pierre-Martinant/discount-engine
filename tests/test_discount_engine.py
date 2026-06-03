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


if __name__ == "__main__":
    unittest.main()
