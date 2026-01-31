"""
SpecSense AI - Matching engine: structured filter + LLM soft matching.
Produces explainable recommendations with hard/soft matches, trade-offs, unmet needs.
"""
from pathlib import Path

from config import PRODUCTS_CSV
from data.loader import load_products_csv
from llm_service import explain_soft_match, parse_query_to_constraints
from models import MatchExplanation, Product, ProductRecommendation, UserQueryConstraints


def load_catalog(csv_path: Path | None = None) -> list[Product]:
    """Load product catalog from CSV."""
    path = csv_path or PRODUCTS_CSV
    if not path.exists():
        return []
    return load_products_csv(path)


def _hard_filter(products: list[Product], constraints: UserQueryConstraints) -> list[Product]:
    """Filter products by hard (structured) constraints."""
    out = []
    for p in products:
        if constraints.budget_max is not None and p.price > constraints.budget_max:
            continue
        if constraints.budget_min is not None and p.price < constraints.budget_min:
            continue
        if constraints.category and constraints.category.lower() not in (p.category or "").lower():
            continue
        w = p.specs.get("weight_kg")
        if constraints.weight_max_kg is not None and w is not None and float(w) > constraints.weight_max_kg:
            continue
        out.append(p)
    return out


def _hard_match_reasons(product: Product, constraints: UserQueryConstraints) -> list[str]:
    """Explain which hard constraints this product satisfies."""
    reasons = []
    if constraints.budget_max and product.price <= constraints.budget_max:
        reasons.append(f"Within budget (₹{product.price:,.0f} ≤ ₹{constraints.budget_max:,.0f})")
    if constraints.weight_max_kg is not None:
        w = product.specs.get("weight_kg")
        if w is not None and float(w) <= constraints.weight_max_kg:
            reasons.append(f"Lightweight ({w} kg ≤ {constraints.weight_max_kg} kg)")
    if constraints.category and (product.category or "").lower() == constraints.category.lower():
        reasons.append(f"Category: {product.category}")
    if constraints.purpose_keywords:
        desc = (product.description or "").lower() + " " + (product.name or "").lower()
        for kw in constraints.purpose_keywords:
            if kw.lower() in desc:
                reasons.append(f"Matches purpose: {kw}")
                break
    return reasons


def _relevance_score(product: Product, constraints: UserQueryConstraints, hard_matches: list[str], soft_matches: list[str], unmet: list[str]) -> float:
    """Simple 0–1 relevance from match counts."""
    score = 0.0
    if hard_matches:
        score += 0.4 * min(1.0, len(hard_matches) / 3)
    if soft_matches:
        score += 0.4 * min(1.0, len(soft_matches) / 3)
    if unmet:
        score -= 0.2 * min(1.0, len(unmet) / 2)
    return max(0.0, min(1.0, score + 0.2))


def get_recommendations(
    user_query: str,
    csv_path: Path | None = None,
    use_llm_soft_match: bool = True,
    max_results: int = 5,
) -> tuple[list[ProductRecommendation], bool, str]:
    """
    Get explainable product recommendations for a free-form query.
    Returns (recommendations, has_perfect_match, gap_message).
    """
    products = load_catalog(csv_path)
    if not products:
        return [], False, "No product catalog found. Add data/products.csv."

    constraints = parse_query_to_constraints(user_query)
    filtered = _hard_filter(products, constraints)

    # If no product passes hard filters, show closest alternatives (relax budget once)
    gap_message = ""
    if not filtered and products:
        # Relax budget to show alternatives
        relaxed = UserQueryConstraints(
            budget_max=constraints.budget_max * 1.5 if constraints.budget_max else None,
            budget_min=constraints.budget_min,
            category=constraints.category,
            weight_max_kg=constraints.weight_max_kg,
            purpose_keywords=constraints.purpose_keywords,
            soft_preferences=constraints.soft_preferences,
        )
        filtered = _hard_filter(products, relaxed)
        if filtered:
            gap_message = "No products meet all criteria. Showing best alternatives:"

    if not filtered:
        return [], False, gap_message or "No products match your criteria."

    results: list[ProductRecommendation] = []
    for product in filtered[: max_results * 2]:  # get extra for scoring
        hard_matches = _hard_match_reasons(product, constraints)
        soft_matches, trade_offs, unmet = [], [], []
        if use_llm_soft_match and constraints.soft_preferences:
            soft_matches, trade_offs, unmet = explain_soft_match(product, constraints.soft_preferences, user_query)
        explanation = MatchExplanation(
            hard_matches=hard_matches,
            soft_matches=soft_matches,
            trade_offs=trade_offs,
            unmet_needs=unmet,
        )
        score = _relevance_score(product, constraints, hard_matches, soft_matches, unmet)
        results.append(ProductRecommendation(product=product, explanation=explanation, relevance_score=score))

    results.sort(key=lambda r: r.relevance_score, reverse=True)
    final = results[:max_results]
    has_perfect = any(
        not rec.explanation.unmet_needs and rec.relevance_score >= 0.6 for rec in final
    )
    if not has_perfect and gap_message == "" and final:
        gap_message = "No products meet all criteria. Showing best alternatives:"
    return final, has_perfect, gap_message
