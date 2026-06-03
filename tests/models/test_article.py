import unittest
from src.models.article import Article, ArticleType


class TestArticle(unittest.TestCase):

    # ── cas normaux ───────────────────────────────────────────────────────────

    def test_creation_article_standard(self):
        """Cas normal : créer un article standard basique."""
        a = Article("a1", "Chaise", 49.99)
        self.assertEqual(a.id, "a1")
        self.assertEqual(a.label, "Chaise")
        self.assertAlmostEqual(a.price, 49.99)
        self.assertEqual(a.type, ArticleType.STANDARD)

    def test_creation_article_special(self):
        """Cas normal : créer un article SPECIAL."""
        a = Article("a2", "Lampe", 80.0, ArticleType.SPECIAL)
        self.assertEqual(a.type, ArticleType.SPECIAL)

    def test_creation_article_clearance(self):
        """Cas normal : créer un article CLEARANCE."""
        a = Article("a3", "Vieux stock", 5.0, ArticleType.CLEARANCE)
        self.assertEqual(a.type, ArticleType.CLEARANCE)

    # ── cas d'erreur ──────────────────────────────────────────────────────────

    def test_erreur_si_prix_negatif(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            Article("a1", "Chaise", -10)

    def test_erreur_si_id_vide(self):
        with self.assertRaisesRegex(ValueError, "id is required"):
            Article("", "Chaise", 10)


if __name__ == "__main__":
    unittest.main()
