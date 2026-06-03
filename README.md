# Discount Engine – TP2

Moteur de calcul de remise avancé appliqué à un panier d'achat, développé en TDD.

## Règles métier

| Règle | Description |
|-------|-------------|
| R1 | Statut du panier (OPEN / VALIDATED / LOCKED) |
| R2 | Remise de base progressive (5% / 8% / 10%) |
| R3 | Bonus contextuel articles SPECIAL (+3% ou +8%) |
| R4 | Effet de quantité identique (>3 → le moins cher gratuit) |
| R5 | Articles CLEARANCE exclus des remises % |
| R6 | Plafond global de remise à 30% |
| R7 | Gel automatique à 25% de remise |
| R8 | Historique immuable des décisions |

## Installation

```bash
pip install pytest
```

## Lancer les tests

```bash
pytest
# ou avec détail
pytest -v
```

## Architecture

```
src/
  models/
    article.py        # Modèle article (STANDARD, SPECIAL, CLEARANCE)
    shopping_cart.py  # Panier avec statut et historique immuable
  discount_engine.py  # Orchestrateur principal
tests/
  models/
    test_article.py
    test_shopping_cart.py
  test_discount_engine.py
```

## Branches

- `main`     → code minimal fonctionnel (TDD first)
- `refactor` → code refactorisé, une classe par règle
