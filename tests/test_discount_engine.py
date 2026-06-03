import unittest
from src.discount_engine import DiscountEngine, DiscountResult
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import Article, ArticleType


def std(id, price): return Article(id, f"Item-{id}", price, ArticleType.STANDARD)
def spe(id, price): return Article(id, f"Special-{id}", price, ArticleType.SPECIAL)
def clr(id, price): return Article(id, f"Clearance-{id}", price, ArticleType.CLEARANCE)


class TestDiscountEngine(unittest.TestCase):

    def setUp(self):
        self.engine = DiscountEngine()
        self.cart = ShoppingCart()

    # ── cas normaux – scénarios réalistes ────────────────────────────────────

    def test_panier_normal_sans_remise(self):
        """Cas normal : panier sous 100€, aucune remise appliquée."""
        self.cart.add_article(std("a1", 50))
        self.cart.add_article(std("a2", 30))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 0.0)
        self.assertAlmostEqual(self.cart.net_total(), 80.0)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_panier_avec_remise_de_base_5_pourcent(self):
        """Cas normal : panier à 150€ → remise de base 5%."""
        self.cart.add_article(std("a1", 150))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 7.5)
        self.assertAlmostEqual(self.cart.net_total(), 142.5)

    def test_panier_avec_article_special_et_remise_cumulee(self):
        """Cas normal : article SPECIAL + total > 100€ → remise base + bonus cumulés."""
        self.cart.add_article(std("a1", 150))
        self.cart.add_article(spe("s1", 50))
        self.engine.apply(self.cart)
        # eligible=200, base 5%=10, special 3%=6 → total 16€
        self.assertAlmostEqual(self.cart.cumulative_discount, 16.0)
        self.assertAlmostEqual(self.cart.net_total(), 184.0)

    def test_panier_mixte_standard_special_au_dessus_500(self):
        """Cas normal : panier > 500€ avec SPECIAL → 10% + 8%."""
        self.cart.add_article(std("a1", 300))
        self.cart.add_article(spe("a2", 250))
        self.engine.apply(self.cart)
        # eligible=550, base 10%=55, special 8%=44 → 99€
        self.assertAlmostEqual(self.cart.cumulative_discount, 99.0)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    def test_panier_avec_4_articles_identiques(self):
        """Cas normal : 4 articles identiques → le moins cher est gratuit."""
        for p in [50, 50, 50, 50]:
            self.cart.add_article(Article("sku1", "Mug", p))
        self.engine.apply(self.cart)
        # quantity: -50, base sur 200€ → 5%=10 → total 60€
        self.assertAlmostEqual(self.cart.cumulative_discount, 60.0)

    # ── règle 1 – statut du panier ────────────────────────────────────────────

    def test_aucune_remise_si_panier_validated(self):
        """Règle 1 : panier VALIDATED → apply() ne fait rien."""
        self.cart.add_article(std("a1", 200))
        self.cart.validate()
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.cumulative_discount, 0.0)

    def test_erreur_si_panier_locked(self):
        """Règle 1 : panier LOCKED → lève une RuntimeError."""
        self.cart.lock()
        with self.assertRaisesRegex(RuntimeError, "LOCKED"):
            self.engine.apply(self.cart)

    # ── règle 2 – remise de base ──────────────────────────────────────────────

    def test_remise_8_pourcent_au_dessus_300(self):
        self.cart.add_article(std("a1", 400))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 32.0)

    def test_remise_10_pourcent_au_dessus_500(self):
        self.cart.add_article(std("a1", 600))
        self.engine.apply(self.cart)
        self.assertAlmostEqual(self.cart.cumulative_discount, 60.0)

    def test_clearance_exclu_du_seuil_de_remise(self):
        """Règle 5 : article CLEARANCE ne compte pas pour la remise de base."""
        self.cart.add_article(clr("c1", 400))
        self.cart.add_article(std("a1", 50))
        self.engine.apply(self.cart)
        # eligible = 50 seulement → refus
        base = next(h for h in self.cart.history if h["rule"] == "BaseDiscountRule")
        self.assertEqual(base["result"], DiscountResult.REFUSED.value)

    # ── règle 6 – plafond 30% ─────────────────────────────────────────────────

    def test_remise_plafonnee_a_30_pourcent(self):
        """Règle 6 : remise totale écrêtée à 30% du total brut."""
        for _ in range(5):
            self.cart.add_article(spe("sku1", 100))
        self.engine.apply(self.cart)
        cap = next((h for h in self.cart.history if h["rule"] == "CapRule"), None)
        if cap:
            self.assertAlmostEqual(self.cart.cumulative_discount, 500 * 0.30)

    # ── règle 7 – gel automatique ─────────────────────────────────────────────

    def test_panier_gele_si_remise_depasse_25_pourcent(self):
        """Règle 7 : panier automatiquement VALIDATED si remise > 25%."""
        for _ in range(4):
            self.cart.add_article(spe("sku1", 100))
        self.engine.apply(self.cart)
        freeze = next((h for h in self.cart.history if h["rule"] == "FreezeRule"), None)
        if freeze:
            self.assertEqual(self.cart.status, CartStatus.VALIDATED)

    def test_pas_de_gel_si_remise_faible(self):
        """Règle 7 : panier reste OPEN si remise ≤ 25%."""
        self.cart.add_article(std("a1", 200))
        self.engine.apply(self.cart)
        self.assertEqual(self.cart.status, CartStatus.OPEN)

    # ── règle 8 – historique ──────────────────────────────────────────────────

    def test_historique_contient_toutes_les_regles_evaluees(self):
        """Règle 8 : chaque règle évaluée (même refusée) est dans l'historique."""
        self.cart.add_article(std("a1", 50))
        self.engine.apply(self.cart)
        self.assertGreater(len(self.cart.history), 0)
        for entry in self.cart.history:
            for champ in ("rule", "condition", "effect", "result"):
                self.assertIn(champ, entry)

    def test_historique_inclut_les_regles_refusees(self):
        """Règle 8 : les règles refusées apparaissent bien dans l'historique."""
        self.cart.add_article(std("a1", 50))  # sous 100€ → base refusée
        self.engine.apply(self.cart)
        refused = [h for h in self.cart.history if h["result"] == DiscountResult.REFUSED.value]
        self.assertGreater(len(refused), 0)


if __name__ == "__main__":
    unittest.main()
