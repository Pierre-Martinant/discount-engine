from enum import Enum
from typing import List
from src.models.article import Article


class CartStatus(Enum):
    OPEN = "OPEN"
    VALIDATED = "VALIDATED"
    LOCKED = "LOCKED"


class ShoppingCart:
    def __init__(self):
        self.articles: List[Article] = []
        self.status = CartStatus.OPEN
        self.cumulative_discount: float = 0.0
        self._history: list = []

    def add_article(self, article: Article):
        if self.status == CartStatus.LOCKED:
            raise RuntimeError("Cannot modify a LOCKED cart")
        if self.status == CartStatus.VALIDATED:
            raise RuntimeError("Cannot modify a VALIDATED cart")
        self.articles.append(article)

    def gross_total(self) -> float:
        return sum(a.price for a in self.articles)

    def net_total(self) -> float:
        return self.gross_total() - self.cumulative_discount

    @property
    def history(self) -> tuple:
        return tuple(self._history)

    def add_history_entry(self, entry: dict):
        self._history.append(entry)

    def validate(self):
        self.status = CartStatus.VALIDATED

    def lock(self):
        self.status = CartStatus.LOCKED
