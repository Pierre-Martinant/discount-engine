import unittest
from src.models.article import Article, ArticleType


class TestArticle(unittest.TestCase):
    # ── normal cases ──────────────────────────────────────────────────────────

    def test_create_standard_article(self):
        """Normal case: create a basic standard article."""
        a = Article("a1", "Chair", 49.99)
        self.assertEqual(a.article_type, ArticleType.STANDARD)

    def test_create_special_article(self):
        """Normal case: create a SPECIAL article."""
        a = Article("a2", "Lamp", 80.0, ArticleType.SPECIAL)
        self.assertEqual(a.article_type, ArticleType.SPECIAL)

    def test_create_clearance_article(self):
        """Normal case: create a CLEARANCE article."""
        a = Article("a3", "Old stock", 5.0, ArticleType.CLEARANCE)
        self.assertEqual(a.article_type, ArticleType.CLEARANCE)

    # ── error cases ───────────────────────────────────────────────────────────

    def test_error_if_negative_price(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            Article("a1", "Chair", -10)

    def test_error_if_empty_id(self):
        with self.assertRaisesRegex(ValueError, "id is required"):
            Article("", "Chair", 10)


if __name__ == "__main__":
    unittest.main()
