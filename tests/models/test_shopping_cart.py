import unittest
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article, ArticleType


class TestShoppingCart(unittest.TestCase):

    def setUp(self):
        self.cart = ShoppingCart()

    # ── cas normaux ───────────────────────────────────────────────────────────

    def test_panier_vide_au_depart(self):
        """Cas normal : un nouveau panier est vide et OPEN."""
        self.assertEqual(self.cart.status, CartStatus.OPEN)
        self.assertEqual(self.cart.articles, [])
        self.assertEqual(self.cart.cumulative_discount, 0.0)

    def test_ajout_article_et_calcul_total(self):
        """Cas normal : ajouter deux articles et vérifier le total brut."""
        self.cart.add_article(Article("a1", "Chaise", 50.0))
        self.cart.add_article(Article("a2", "Table", 120.0))
        self.assertAlmostEqual(self.cart.gross_total(), 170.0)

    def test_total_net_apres_remise(self):
        """Cas normal : le total net soustrait la remise cumulée."""
        self.cart.add_article(Article("a1", "Chaise", 100.0))
        self.cart.cumulative_discount = 15.0
        self.assertAlmostEqual(self.cart.net_total(), 85.0)

    def test_historique_est_immuable(self):
        """Cas normal : l'historique retourne un tuple qu'on ne peut pas modifier."""
        self.cart.add_history_entry({"rule": "R", "condition": "x", "effect": "y", "result": "APPLIED"})
        h = self.cart.history
        self.assertIsInstance(h, tuple)
        with self.assertRaises(AttributeError):
            h.append({"rule": "Hack"})

    # ── cas d'erreur ──────────────────────────────────────────────────────────

    def test_erreur_ajout_article_panier_locked(self):
        """Erreur : impossible d'ajouter un article à un panier LOCKED."""
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.cart.add_article(Article("a1", "Chaise", 50.0))

    def test_erreur_ajout_article_panier_validated(self):
        """Erreur : impossible d'ajouter un article à un panier VALIDATED."""
        self.cart.validate()
        with self.assertRaisesRegex(RuntimeError, "VALIDATED"):
            self.cart.add_article(Article("a1", "Chaise", 50.0))


if __name__ == "__main__":
    unittest.main()
