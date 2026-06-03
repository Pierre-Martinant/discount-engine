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

        self._apply_base_discount(cart)
        self._apply_special_bonus(cart)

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
