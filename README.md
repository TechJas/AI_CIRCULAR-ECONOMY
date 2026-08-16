<div align="center">

# 🍌 AI Circular Economy Platform

**Banana Agricultural Intelligence — ML-powered dashboard for a zero-waste banana value chain**

[![Live Demo](https://img.shields.io/badge/🔗-Live_Demo-2E7D32?style=for-the-badge)](https://aicircular-economy-2026.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)]()
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)]()
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4+-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)]()
[![Pandas](https://img.shields.io/badge/pandas-2.0+-150458?style=flat-square&logo=pandas&logoColor=white)]()
[![Plotly](https://img.shields.io/badge/Plotly-5.20+-3F4F75?style=flat-square&logo=plotly&logoColor=white)]()
[![Supabase](https://img.shields.io/badge/Supabase-Optional-3ECF8E?style=flat-square&logo=supabase&logoColor=white)]()

*Built by a student team — cleaning real agri datasets, training ML models, and designing an end-to-end application from data pipeline to production dashboard.*

</div>

---

## 🎯 The Problem

India is the world's **largest banana producer**, yet the value chain leaks value at every step:

- 🧺 **~30–40% of banana production is lost or wasted** between farm and market
- 👨‍🌾 **Farmers have zero visibility** into fair prices — they sell blind
- 🚛 **No insight into logistics spoilage** — bad routes silently eat margin
- ♻️ **Banana waste (peel, stem, leaf) is thrown away** instead of being converted into fiber, compost, and paper — real revenue streams

## 💡 The Solution

An **AI-powered circular economy platform** that connects the entire value chain in one dashboard:

1. **Predicts farmer income** from farm characteristics → helps farmers plan and negotiate
2. **Forecasts market prices** by variety, season, and weather → farmers sell at the right time
3. **Scores logistics routes for spoilage risk** → cut post-harvest losses
4. **Pricing engine for marketplace transactions** → fair, data-backed deals
5. **Waste-to-value profit engine** → turns banana waste into fiber/compost/paper revenue
6. **Circular Economy Score** → a composite sustainability index across the whole chain

> Turn waste into revenue. Turn data into decisions.

---

## ✨ Live Demo

**👉 [aicircular-economy-2026.streamlit.app](https://aicircular-economy-2026.streamlit.app/)**

The app runs **fully on local datasets** (no external database required) with a Supabase fallback when available.

---

## 🧠 The ML Behind It

| Module | Model | Target |
|---|---|---|
| Farmer Income | Linear Regression | `annual_income` |
| Market Price | Random Forest | `modal_price` |
| Marketplace | Random Forest | `negotiated_price` |
| Logistics Spoilage | Random Forest | `spoilage_percent` |
| Waste Profitability | Random Forest | `profit_margin` |

5 trained models, serialized as `.pkl`, loaded and served by a clean service layer — **feature engineering, preprocessing, and one-hot encoding fully handled in code.**

---

## 🗄️ Datasets (Cleaned & Engineered)

Real-world-style agri datasets were collected, cleaned, and feature-engineered for ML readiness:

| Dataset | Records | Highlights |
|---|---|---|
| `farmers` | 790 | Demographics, farm characteristics, irrigation, income |
| `agri_market` | 4,842 | Prices, weather, arrivals, demand index, quality grades |
| `marketplace_transactions` | 3,000 | Buyer–seller deals, ratings, delivery, quality |
| `logistics` | 1,500 | Routes, spoilage %, fuel, delay risk, encoded features |
| `waste_utilization` | 1,979 | Waste-to-fiber/compost/paper, carbon scores, profit margins |

**Data engineering highlights:**
- Missing-value handling with explicit `_missing_flag` tracking (no silent data loss)
- Consistent one-hot / label encoding that **matches the trained models exactly** (verified against `feature_names_in_`)
- Derived features engineered for models: `cost_per_km`, `delivery_efficiency`, `carbon_efficiency`, `processing_efficiency`, `total_output_kg` and more
- No data leakage between the app's preprocessing and the training pipeline

---

## 🔄 Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                      │
│       (Dark Glassmorphism UI · Plotly · KPI cards)         │
├──────────────┬──────────────┬──────────────┬───────────────┤
│ Farmer       │ Market       │ Logistics    │ Waste /       │
│ Income       │ Price        │ Spoilage     │ Circular      │
│ Module       │ Module       │ Module       │ Score Module  │
├──────────────┴──────────────┴──────────────┴───────────────┤
│                   Service Layer (clean APIs)               │
│   model_loader · predictor · preprocessing_service         │
├──────────────────────────────┬─────────────────────────────┤
│        Data Layer            │        Model Registry       │
│  data/cleaned (CSV-first)    │   models/*.pkl (5 models)   │
│  Supabase fallback (opt.)    │                             │
└──────────────────────────────┴─────────────────────────────┘
```

**Key engineering decision:** the data layer reads from `data/cleaned/*.csv` first and silently falls back to Supabase if a file is missing — so the app is **deployable anywhere, database-free**, with zero loss of existing workflows.

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit + custom CSS (dark glassmorphism theme)
- **ML:** scikit-learn (Linear Regression, Random Forest) · joblib
- **Data:** pandas, numpy — cleaning, encoding, feature engineering
- **Visualization:** Plotly
- **Backend (optional):** Supabase (PostgreSQL) with local CSV fallback
- **Deployment:** Streamlit Cloud

---

## 📁 Project Structure

```
AI_CIRCULAR_ECONOMY/
├── app/
│   ├── app.py                  ← Main dashboard (7 pages, custom theme)
│   ├── modules/                ← Feature modules (UI + business logic)
│   ├── services/               ← Supabase client, model loader, predictor, preprocessing
│   ├── utils/                  ← Constants, helpers, encoding maps
│   └── assets/                 ← CSS theme
├── data/
│   ├── raw/                    ← Original datasets
│   ├── cleaned/                ← Cleaned CSVs (app reads these)
│   └── processed/              ← ML-ready datasets
├── models/                     ← 5 trained .pkl models
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

No database required — just Python.

### 1. Clone & install
```bash
git clone https://github.com/<your-username>/ai-circular-economy.git
cd ai-circular-economy
pip install -r requirements.txt
```

### 2. (Optional) Connect Supabase
Only if you want Supabase as a live backend:
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
```

### 3. Run
```bash
streamlit run app/app.py
```

Open `http://localhost:8501` — the dashboard loads immediately from the cleaned CSVs.

---

## 📸 Screenshots

*Add your dashboard screenshots here (Home KPI cards, prediction pages, circular score page).*

---

## 👥 Team & Contributions

This was built as a **group project**:

| Area | Responsibility |
|---|---|
| **Data Cleaning & Feature Engineering** | Waste utilization & logistics datasets — missing values, flags, derived features, encoding |
| **Application Design** | Full dashboard architecture — module structure, service layer, dark glassmorphism UI theme |
| **ML Modeling** | Trained + evaluated 5 production models |

---

## 🗺️ Roadmap

- [ ] Add model training notebooks (`01_data_cleaning` → `07_model_evaluation`)
- [ ] Auto-refresh market price forecasts with live weather feeds
- [ ] Farmer-facing mobile view for real-time price alerts
- [ ] GIS route-optimization for logistics spoilage reduction

---

## 📄 License

MIT License — built for academic and research purposes.
