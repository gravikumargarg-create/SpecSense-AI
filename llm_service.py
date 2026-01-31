"""
SpecSense AI - LLM pipeline using Gemini API.
Handles query understanding and soft matching for explainability.
"""
import json
import re
from typing import Optional

from models import Product, UserQueryConstraints

try:
    import google.generativeai as genai
    from config import GEMINI_API_KEY

    genai.configure(api_key=GEMINI_API_KEY)
    _model = genai.GenerativeModel("gemini-1.5-flash") if GEMINI_API_KEY else None
except Exception:
    _model = None
    GEMINI_API_KEY = ""


def _call_gemini(prompt: str, max_tokens: int = 1024) -> str:
    """Call Gemini API; return empty string if no key or error."""
    if not GEMINI_API_KEY or not _model:
        return ""
    try:
        response = _model.generate_content(prompt, generation_config={"max_output_tokens": max_tokens})
        return (response.text or "").strip()
    except Exception:
        return ""


def parse_query_to_constraints(user_query: str) -> UserQueryConstraints:
    """
    Use LLM to extract structured constraints and soft preferences from free-form query.
    Falls back to simple heuristics if API is unavailable.
    """
    prompt = f"""You are a product query parser. From the user's product preference query, extract structured constraints and soft preferences.

User query: "{user_query}"

Respond with ONLY a valid JSON object (no markdown, no extra text) with this exact structure:
{{
  "budget_max": number or null (max price in INR, e.g. 30000 for "under 30k" or "₹30k"),
  "budget_min": null,
  "category": string or null (e.g. "Electronics", "laptop"),
  "weight_max_kg": number or null (e.g. 1.5 for "lightweight"),
  "purpose_keywords": ["keyword1", "keyword2"],
  "soft_preferences": ["preference1", "preference2"]
}}

Rules:
- budget_max: extract from "under X", "below X", "X budget", "₹X" in INR.
- weight_max_kg: use for "lightweight", "light" (e.g. 1.5), "portable".
- purpose_keywords: e.g. "coding", "travel", "battery", "gaming".
- soft_preferences: subjective needs like "good for coding", "battery backup", "eco-friendly".
Output ONLY the JSON object."""

    out = _call_gemini(prompt)
    if out:
        try:
            # Strip markdown code block if present
            out = re.sub(r"^```\w*\n?", "", out).strip()
            out = re.sub(r"\n?```\s*$", "", out).strip()
            data = json.loads(out)
            return UserQueryConstraints(
                budget_max=data.get("budget_max"),
                budget_min=data.get("budget_min"),
                category=data.get("category"),
                weight_max_kg=data.get("weight_max_kg"),
                purpose_keywords=data.get("purpose_keywords") or [],
                soft_preferences=data.get("soft_preferences") or [],
            )
        except (json.JSONDecodeError, TypeError):
            pass

    # Fallback: simple heuristics
    constraints = UserQueryConstraints()
    q = user_query.lower()
    rupee = re.search(r"(?:rs\.?|₹|inr)?\s*(\d+)\s*k?", q, re.I)
    if rupee:
        constraints.budget_max = float(rupee.group(1)) * (1000 if "k" in q else 1)
    if "laptop" in q or "notebook" in q:
        constraints.category = "Electronics"
        constraints.purpose_keywords = ["laptop"]
    if "light" in q or "lightweight" in q:
        constraints.weight_max_kg = 1.5
    if "coding" in q or "code" in q:
        constraints.purpose_keywords = list(set(constraints.purpose_keywords + ["coding"]))
    if "battery" in q or "backup" in q:
        constraints.soft_preferences = list(set(constraints.soft_preferences + ["battery backup"]))
    if "travel" in q:
        constraints.soft_preferences = list(set(constraints.soft_preferences + ["travel"]))
    return constraints


def explain_soft_match(product: Product, soft_preferences: list[str], user_query: str) -> tuple[list[str], list[str], list[str]]:
    """
    Use LLM to explain how a product soft-matches or doesn't match user preferences.
    Returns (soft_matches, trade_offs, unmet_needs).
    """
    if not soft_preferences or not GEMINI_API_KEY or not _model:
        return [], [], []

    spec_str = json.dumps(product.specs) if product.specs else "No specs"
    prefs = ", ".join(soft_preferences)
    prompt = f"""Product: {product.name}. Description: {product.description}. Specs: {spec_str}.
User soft preferences: {prefs}. Original query: "{user_query}"

Respond with ONLY a valid JSON object (no markdown):
{{
  "soft_matches": ["how preference 1 is met"],
  "trade_offs": ["what was sacrificed or partially met"],
  "unmet_needs": ["what is not met"]
}}
Use short phrases. If nothing in a list, use []. Output ONLY the JSON."""

    out = _call_gemini(prompt, max_tokens=512)
    if not out:
        return [], [], []
    try:
        out = re.sub(r"^```\w*\n?", "", out).strip()
        out = re.sub(r"\n?```\s*$", "", out).strip()
        data = json.loads(out)
        return (
            data.get("soft_matches") or [],
            data.get("trade_offs") or [],
            data.get("unmet_needs") or [],
        )
    except (json.JSONDecodeError, TypeError):
        return [], [], []
