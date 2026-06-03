from enum import Enum


class ArticleType(Enum):
    STANDARD = "STANDARD"
    SPECIAL = "SPECIAL"
    CLEARANCE = "CLEARANCE"


class Article:
    def __init__(self, id: str, label: str, price: float, type: ArticleType = ArticleType.STANDARD):
        if not id:
            raise ValueError("Article id is required")
        if not label:
            raise ValueError("Article label is required")
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Article price must be a non-negative number")
        if not isinstance(type, ArticleType):
            raise ValueError(f"Article type must be one of: {[t.value for t in ArticleType]}")

        self.id = id
        self.label = label
        self.price = float(price)
        self.type = type

    def __repr__(self):
        return f"Article({self.id!r}, {self.label!r}, {self.price}, {self.type.value})"
