from enum import Enum
from src.models.shopping_cart import ShoppingCart, CartStatus
from src.models.article import ArticleType


class DiscountResult(Enum):
    APPLIED = "APPLIED"
    REFUSED = "REFUSED"
    PARTIALLY_APPLIED = "PARTIALLY_APPLIED"


class DiscountEngine:
    def apply(self, cart: ShoppingCart):
        if cart.status == CartStatus.LOCKED:
            raise RuntimeError("Cannot apply discounts to a LOCKED cart")
        if cart.status == CartStatus.VALIDATED:
            return

        self._apply_quantity_rule(cart)   # Règle 4 – avant les %
        self._apply_base_discount(cart)    # Règle 2 – exclut CLEARANCE (Règle 5)
        self._apply_special_bonus(cart)    # Règle 3 – exclut CLEARANCE (Règle 5)
        self._apply_cap_rule(cart)         # Règle 6 – plafond 30%
        self._apply_freeze_rule(cart)      # Règle 7 – gel automatique 25%

    def _apply_base_discount(self, cart: ShoppingCart):
        """Règle 2 – remise progressive sur articles non-CLEARANCE."""
        eligible_total = self._eligible_total(cart)

        if eligible_total > 500:
            rate = 0.10
        elif eligible_total > 300:
            rate = 0.08
        elif eligible_total > 100:
            rate = 0.05
        else:
            cart.add_history_entry({
                "rule": "BaseDiscountRule",
                "condition": f"eligible total={eligible_total}€ (≤100€)",
                "effect": "0%",
                "result": DiscountResult.REFUSED.value,
            })
            return

        discount = eligible_total * rate
        cart.cumulative_discount += discount
        cart.add_history_entry({
            "rule": "BaseDiscountRule",
            "condition": f"eligible total={eligible_total}€",
            "effect": f"{rate * 100:.0f}% → -{discount:.2f}€",
            "result": DiscountResult.APPLIED.value,
        })

    def _apply_special_bonus(self, cart: ShoppingCart):
        """Règle 3 – bonus +3% ou +8% si article SPECIAL présent."""
        has_special = any(a.type == ArticleType.SPECIAL for a in cart.articles)

        if not has_special:
            cart.add_history_entry({
                "rule": "SpecialBonusRule",
                "condition": "no SPECIAL article",
                "effect": "0%",
                "result": DiscountResult.REFUSED.value,
            })
            return

        eligible_total = self._eligible_total(cart)
        rate = 0.08 if eligible_total > 500 else 0.03
        discount = eligible_total * rate
        cart.cumulative_discount += discount
        cart.add_history_entry({
            "rule": "SpecialBonusRule",
            "condition": f"SPECIAL article present, eligible total={eligible_total}€",
            "effect": f"{rate * 100:.0f}% → -{discount:.2f}€",
            "result": DiscountResult.APPLIED.value,
        })

    def _eligible_total(self, cart: ShoppingCart) -> float:
        return sum(a.price for a in cart.articles if a.type != ArticleType.CLEARANCE)


    def _apply_quantity_rule(self, cart: ShoppingCart):
        """Règle 4 – si >3 articles identiques, le moins cher est gratuit."""
        groups: dict = {}
        for article in cart.articles:
            groups.setdefault(article.id, []).append(article)

        for group_id, group in groups.items():
            if len(group) > 3:
                cheapest = min(group, key=lambda a: a.price)
                cart.cumulative_discount += cheapest.price
                cart.add_history_entry({
                    "rule": "QuantityRule",
                    "condition": f"{len(group)} identical articles (id={group_id})",
                    "effect": f"FREE: {cheapest.label} (-{cheapest.price:g}€)",
                    "result": DiscountResult.APPLIED.value,
                })


    def _apply_cap_rule(self, cart: ShoppingCart):
        """Règle 6 – plafond global à 30% du total brut."""
        gross = cart.gross_total()
        max_discount = gross * 0.30

        if cart.cumulative_discount > max_discount:
            original = cart.cumulative_discount
            cart.cumulative_discount = max_discount
            cart.add_history_entry({
                "rule": "CapRule",
                "condition": f"discount={original:.2f}€ > 30% of {gross}€",
                "effect": f"capped at {max_discount:.2f}€",
                "result": DiscountResult.PARTIALLY_APPLIED.value,
            })

    def _apply_freeze_rule(self, cart: ShoppingCart):
        """Règle 7 – gel automatique si remise > 25% du total brut."""
        gross = cart.gross_total()
        if gross == 0:
            return

        rate = cart.cumulative_discount / gross
        if rate > 0.25:
            cart.validate()
            cart.add_history_entry({
                "rule": "FreezeRule",
                "condition": f"discount rate={rate * 100:.2f}% > 25%",
                "effect": f"cart status → {CartStatus.VALIDATED.value}",
                "result": DiscountResult.APPLIED.value,
            })
