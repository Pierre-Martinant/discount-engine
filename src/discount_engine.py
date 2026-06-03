from enum import Enum
from src.models.shopping_cart import ShoppingCart, CartStatus


class DiscountResult(Enum):
    APPLIED = "APPLIED"
    REFUSED = "REFUSED"
    PARTIALLY_APPLIED = "PARTIALLY_APPLIED"


class DiscountEngine:
    def apply(self, cart: ShoppingCart):
        """Règle 1 – vérifie le statut avant d'appliquer quoi que ce soit."""
        if cart.status == CartStatus.LOCKED:
            raise RuntimeError("Cannot apply discounts to a LOCKED cart")
        if cart.status == CartStatus.VALIDATED:
            return
