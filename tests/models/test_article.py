import unittest
from src.models.article import Article, ArticleType


class TestArticle(unittest.TestCase):
    def test_creates_standard_article(self):
        a = Article("a1", "Widget", 10, ArticleType.STANDARD)
        self.assertEqual(a.id, "a1")
        self.assertEqual(a.label, "Widget")
        self.assertEqual(a.price, 10.0)
        self.assertEqual(a.type, ArticleType.STANDARD)

    def test_defaults_to_standard_type(self):
        a = Article("a1", "Widget", 10)
        self.assertEqual(a.type, ArticleType.STANDARD)

    def test_creates_special_article(self):
        a = Article("a2", "Special", 50, ArticleType.SPECIAL)
        self.assertEqual(a.type, ArticleType.SPECIAL)

    def test_creates_clearance_article(self):
        a = Article("a3", "Clearance", 5, ArticleType.CLEARANCE)
        self.assertEqual(a.type, ArticleType.CLEARANCE)

    def test_raises_if_id_missing(self):
        with self.assertRaisesRegex(ValueError, "id is required"):
            Article("", "label", 10)

    def test_raises_if_label_missing(self):
        with self.assertRaisesRegex(ValueError, "label is required"):
            Article("a1", "", 10)

    def test_raises_if_price_negative(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            Article("a1", "label", -5)

    def test_raises_if_price_not_a_number(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            Article("a1", "label", "ten")

    def test_raises_if_type_invalid(self):
        with self.assertRaisesRegex(ValueError, "type must be one of"):
            Article("a1", "label", 10, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
