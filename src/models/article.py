from enum import Enum


class ArticleType(Enum):
    STANDARD = "STANDARD"
    SPECIAL = "SPECIAL"
    CLEARANCE = "CLEARANCE"


class Article:
    def __init__(self, article_id: str, label: str, price: float, article_type: ArticleType = ArticleType.STANDARD):
        if not article_id:
            raise ValueError("Article id is required")
        if not label:
            raise ValueError("Article label is required")
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Article price must be a non-negative number")
        if not isinstance(article_type, ArticleType):
            raise ValueError(f"Article type must be one of: {[t.value for t in ArticleType]}")

        self.article_id = article_id
        self.label = label
        self.price = float(price)
        self.article_type = article_type

    def __repr__(self):
        return f"Article({self.article_id!r}, {self.label!r}, {self.price}, {self.article_type.value})"
