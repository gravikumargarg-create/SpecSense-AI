# SpecSense AI — Conversational Product Insight Generator

**GenAI project · Coding Ninjas submission**

SpecSense AI is a modular, explainable application that turns free-form product preference queries into structured, explainable product recommendations. It uses an LLM (Gemini) to understand natural language, extract hard and soft constraints, and match them against a product catalog while explaining *why* each product was recommended.

---

## Project Overview

**Problem:** In digital commerce, matching users to the right products is critical. Traditional recommenders rely on rigid filters or historical behaviour and often fail to capture real-time context and intent (e.g. *"I want something light, with great battery and under ₹30k"*).

**Approach:** SpecSense AI uses Generative AI to:
1. **Understand** free-form product preference queries.
2. **Extract** structured constraints (budget, weight, category) and soft preferences (e.g. "good for coding", "battery backup").
3. **Match** user intent with structured catalog data (hard filter + LLM-based soft matching).
4. **Explain** each recommendation with hard matches, soft matches, trade-offs, and unmet needs.
5. **Handle gaps** by showing the closest alternatives when no product meets all criteria.

---

## Key Features

- **Free-form query understanding** — Natural language input (e.g. *"Lightweight laptop under ₹30k for coding and battery backup"*).
- **Structured constraint extraction** — Budget, weight, category, purpose keywords (via Gemini or fallback heuristics).
- **Explainable recommendations** — For each product:
  - **Hard matches** — Which strict criteria are met (budget, weight, category).
  - **Soft matches** — How subjective preferences are satisfied (via LLM).
  - **Trade-offs** — Where the product partially meets or sacrifices some needs.
  - **Unmet needs** — What the product does not fulfil.
- **Gap detection** — When no product meets all criteria, shows best alternatives with a clear message.
- **Modular design** — Separate modules for data loading, LLM service, matching engine, and Streamlit UI.
- **Environment-based API keys** — No secrets in code; use `.env` (see Setup).

---

## Tech Stack

- **Python 3.12+**
- **Google Gemini API** (Generative AI) — query parsing and soft-match explainability
- **Streamlit** — interactive web UI
- **Pydantic** — schema validation for products, constraints, and explanations
- **Pandas** — loading and structuring product catalog (CSV)
- **python-dotenv** — environment configuration and API key management

---

## Setup Instructions

### 1. Clone or download this repository

```bash
git clone <your-repo-url>
cd SpecSense-AI
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API key

- Copy `.env.example` to `.env`.
- Get a Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey).
- Set in `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

**Note:** If `GEMINI_API_KEY` is not set, the app still runs using simple heuristics for query parsing; soft-match explainability will be limited.

### 5. Run the app

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

### 6. Product catalog

- Default catalog: `data/products.csv`.
- Edit or replace this CSV to add your own products (columns: `id`, `name`, `category`, `description`, `price`, plus optional spec columns like `weight_kg`, `battery_hrs`, etc.).

---

## Demo

*(Add screenshots or a short GIF here showing:)*

1. Entering a free-form query (e.g. *"Lightweight laptop under ₹30k for coding and battery backup"*).
2. Viewing the list of recommendations with expandable cards.
3. Seeing **Hard matches**, **Soft matches**, **Trade-offs**, and **Unmet needs** for each product.

Example placeholder: you can capture a screenshot of the Streamlit UI after running a query and place it in a `demo/` folder or embed it here.

---

## Repository structure

```
SpecSense-AI/
├── app.py              # Streamlit UI
├── config.py           # Config and env (API keys, paths)
├── models.py           # Pydantic models (Product, UserQueryConstraints, MatchExplanation, etc.)
├── llm_service.py      # Gemini API: query parsing and soft-match explanation
├── matching_engine.py  # Hard filter + soft match, explainable recommendations
├── data/
│   ├── products.csv    # Product catalog (edit for your data)
│   └── loader.py       # Load and validate products from CSV
├── requirements.txt
├── .env.example        # Template for .env (copy to .env, add GEMINI_API_KEY)
├── .gitignore
└── README.md
```

---

## License

Use this project for learning and portfolio purposes (e.g. Coding Ninjas submission). Do not commit `.env` or API keys.

---

*SpecSense AI — Modular, explainable product recommendations. Happy building and happy learning!*
