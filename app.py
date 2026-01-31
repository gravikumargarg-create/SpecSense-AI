"""
SpecSense AI - Streamlit UI.
Conversational product insight generator with explainable recommendations.
"""
import streamlit as st

from config import GEMINI_API_KEY, PRODUCTS_CSV
from matching_engine import get_recommendations

st.set_page_config(page_title="SpecSense AI", page_icon="🛒", layout="wide")

st.title("🛒 SpecSense AI — Conversational Product Insight Generator")
st.caption("GenAI project · Coding Ninjas · Enter a free-form product preference query")

if not GEMINI_API_KEY:
    st.warning(
        "**Gemini API key not set.** Add `GEMINI_API_KEY` to a `.env` file (see `.env.example`). "
        "Query parsing and soft matching will use simple heuristics."
    )

user_query = st.text_input(
    "Describe what you're looking for (e.g. *Lightweight laptop under ₹30k for coding and battery backup*)",
    placeholder="e.g. Need a lightweight laptop under ₹30k for travel and battery life",
)

if st.button("Get recommendations", type="primary") and user_query.strip():
    with st.spinner("Understanding your query and matching products..."):
        recommendations, has_perfect_match, gap_message = get_recommendations(
            user_query.strip(),
            csv_path=PRODUCTS_CSV,
            use_llm_soft_match=bool(GEMINI_API_KEY),
            max_results=5,
        )

    if gap_message:
        st.info(gap_message)

    if not recommendations:
        st.warning("No products match your criteria. Try relaxing budget or preferences.")
    else:
        for i, rec in enumerate(recommendations, 1):
            p = rec.product
            exp = rec.explanation
            with st.expander(f"**{i}. {p.name}** — ₹{p.price:,.0f} · Relevance: {rec.relevance_score:.0%}", expanded=(i == 1)):
                st.markdown(p.description or "—")
                if p.specs:
                    st.caption("Specs: " + ", ".join(f"{k}: {v}" for k, v in p.specs.items()))

                st.subheader("Why this recommendation")
                col1, col2 = st.columns(2)
                with col1:
                    if exp.hard_matches:
                        st.markdown("**✅ Hard matches**")
                        for m in exp.hard_matches:
                            st.markdown(f"- {m}")
                    if exp.soft_matches:
                        st.markdown("**💡 Soft matches**")
                        for m in exp.soft_matches:
                            st.markdown(f"- {m}")
                with col2:
                    if exp.trade_offs:
                        st.markdown("**⚖️ Trade-offs**")
                        for t in exp.trade_offs:
                            st.markdown(f"- {t}")
                    if exp.unmet_needs:
                        st.markdown("**❌ Unmet needs**")
                        for u in exp.unmet_needs:
                            st.markdown(f"- {u}")
                if not (exp.hard_matches or exp.soft_matches or exp.trade_offs or exp.unmet_needs):
                    st.caption("No detailed explanation (enable Gemini API for soft-match explainability).")

st.divider()
st.caption("SpecSense AI · Modular, explainable product recommendations · Python, Gemini, Streamlit, Pydantic, Pandas")
