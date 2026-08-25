<div align="center">
© 2026 Jasmin Banu M | AI Circular Economy Platform
Licensed under MIT License

> Data is stored in Supabase and loaded at runtime.
> Cleaned CSVs in data/cleaned/ are used for local development.


# 🍌 AI Circular Economy Platform

### Turning 30–40% banana waste into ML-driven revenue decisions

**An end-to-end data + ML application that predicts farmer income, market prices, logistics spoilage, and waste-to-value profitability across India's banana value chain.**

[![🔗 Live Demo](https://img.shields.io/badge/🔗-Live_Demo-2E7D32?style=for-the-badge)](https://aicircular-economy-2026.streamlit.app/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)]()
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)]()
[![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)]()
[![Supabase (optional)](https://img.shields.io/badge/Supabase-Optional-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)]()

**🎓 Group project** — I cleaned the datasets, designed the application, and shipped the full journey from raw data to a live ML product.

</div>

---

## 👋 Hello, I built this

I'm the one who took five messy agri datasets, scrubbed them into ML-ready form, and designed the application that turns them into decisions.

> **The part I own:** cleaning the **logistics** and **waste-utilization** datasets, engineering 20+ derived features, and designing the end-to-end system — from data pipeline to a deployed Streamlit dashboard that runs without any external database.

I didn't stop at a notebook. I took it **end-to-end**: real data → cleaning → feature engineering → model training → verified serving → a polished product anyone can open in a browser.

---

## 🚀 TL;DR

> A fully deployed, database-free ML dashboard for India's banana economy.
> **12,111 records cleaned → 5 models trained → 6 analytics modules → live on Streamlit Cloud.**
> Try it: **[aicircular-economy-2026.streamlit.app](https://aicircular-economy-2026.streamlit.app/)**

---

## 💥 The Problem

India is the **world's largest banana producer** — yet the value chain silently loses billions:

| Pain point | Reality |
|---|---|
| 🧺 **Harvest loss** | ~30–40% of bananas lost or wasted between farm and market |
| 👨‍🌾 **Price blindness** | Farmers sell without knowing the fair market price |
| 🚛 **Route spoilage** | No way to predict which logistics routes rot the crop |
| ♻️ **Unused waste** | Peel, stem, and leaf are discarded — not converted to fiber, compost & paper |

**This project treats the whole chain as one system** — and makes every stage data-driven.

---

## 🧭 The Journey — End-to-End, Not Just a Notebook

```
RAW CSVs            CLEANING                 FEATURE ENGINEERING          ML TRAINING
────────            ────────                 ───────────────────          ──────────
5 agri datasets ─→ nulls handled ──────────→ 20+ derived features ──→ 5 models trained
                   with flags (no           (cost_per_km, carbon_      (Linear Regression,
                   silent data loss)         efficiency, profit_per_kg)  Random Forest)

     ↓
VERIFIED SERVING          THE APP                DEPLOYED
────────────────          ───────                ────────
preprocessing checked  ─→ 6 modules in one   ─→ live at aicircular-
against feature_names_    Streamlit app          economy-2026.streamlit.app
in_ (no train/serve gap)  (dark UI, Plotly)      (works with zero external services)
```

**Every layer was built deliberately. That's the difference between a demo and a product.**

---

## 💡 The Solution — 6 ML-Powered Modules

| # | Module | What it does | Model | Target |
|---|---|---|---|---|
| 1 | 👨‍🌾 **Farmer Income** | Predicts income from farm attributes → fair negotiation power | Linear Regression | `annual_income` |
| 2 | 📈 **Market Price** | Forecasts price by variety, season & weather → sell at the right time | Random Forest | `modal_price` |
| 3 | 🤝 **Marketplace** | Data-backed pricing for buyer–seller deals | Random Forest | `negotiated_price` |
| 4 | 🚛 **Logistics Spoilage** | Scores routes by spoilage risk → cut post-harvest loss | Random Forest | `spoilage_percent` |
| 5 | ♻️ **Waste Utilization** | Profit engine for waste → fiber / compost / paper | Random Forest | `profit_margin` |
| 6 | 🌍 **Circular Score** | Composite sustainability index across the whole chain | — | composite |

---

## 🏗️ What I Designed — Architecture That Engineers Respect

```
┌──────────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend (7 pages)                 │
│               Dark glassmorphism UI · Plotly · KPI cards         │
├───────────┬───────────┬───────────┬───────────┬──────────────────┤
│  Farmer   │  Market   │  Market   │ Logistics │  Waste /        │
│  Income   │  Price    │  place    │ Spoilage  │  Circular Score │
├───────────┴───────────┴───────────┴───────────┴──────────────────┤
│                   Service Layer — clean, testable APIs           │
│              model_loader · predictor · preprocessing            │
├──────────────────────────────────────────┬───────────────────────┤
│             Data Layer                   │     Model Registry    │
│  data/cleaned/*.csv  ← primary source   │   models/*.pkl × 5    │
│  Supabase           ← automatic fallback │                       │
└──────────────────────────────────────────┴───────────────────────┘
```

**Design decisions senior engineers ask about:**

- **Train/serve consistency** — the app's preprocessing is *verified against the models' `feature_names_in_`*. The exact one-hot columns and label encoders used at training time are locked in code. **No silent mismatch. No data leakage.**
- **Database-optional data layer** — reads local CSVs **first**, falls back to Supabase only when a file is missing. The app runs *anywhere* with zero external services, while existing workflows stay untouched.
- **Separation of concerns** — UI in `modules/`, ML in `services/`, config in `utils/`, data in `data/`, models in `models/`. Every layer is replaceable without touching the others.

---

## 📊 Impact At A Glance

```
📦 5 datasets cleaned & engineered        ⚙️ 20+ derived features created
🔢 12,111 total records processed         🧠 5 ML models trained & deployed
🧪 Missing-value flags (no silent loss)   🔄 Encoding locked to training pipeline
🎨 6 dashboard modules in one app         🚀 Deployed, database-free, live
```

---

## 🗄️ The Data — Cleaned, Not Just "Cleaned"

| Dataset | Records | What was done |
|---|---|---|
| `farmers` | 790 | Nulls flagged (`income_missing_flag`, `farm_size_missing_flag`), consistent one-hot encoding across 14 districts |
| `agri_market` | 4,842 | Weather + arrivals + demand joined into one price signal; moving averages & price deltas engineered |
| `marketplace_transactions` | 3,000 | Buyer/seller behavior, ratings, quality grades standardized |
| `logistics` | 1,500 | Route efficiency engineered (`cost_per_km`, `delivery_efficiency`, delay-risk scoring) + label-encoded categoricals |
| `waste_utilization` | 1,979 | Waste-to-value engineered (`fiber/compost/paper_efficiency`, `carbon_efficiency`, `profit_per_kg`) |

---

## 🛠️ Tech Stack

| Layer | Tech |
|---|---|
| Frontend | **Streamlit** · Custom CSS (dark glassmorphism) |
| ML | **scikit-learn** (Linear Regression, Random Forest) · joblib |
| Data | **pandas / numpy** — cleaning, encoding, feature engineering |
| Viz | **Plotly** |
| Backend (optional) | **Supabase** (PostgreSQL) with CSV-first fallback |
| Deploy | **Streamlit Cloud** |

---

## 📁 Project Structure

```
AI_CIRCULAR_ECONOMY/
├── app/
│   ├── app.py                  ← 7-page dashboard + custom theme
│   ├── modules/                ← Feature modules (UI + business logic)
│   ├── services/               ← supabase_client, model_loader, predictor, preprocessing
│   ├── utils/                  ← constants, helpers, exact encoding maps
│   └── assets/                 ← style.css (theme)
├── data/
│   ├── raw/                    ← immutable originals
│   ├── cleaned/                ← app reads these (12,111 rows)
│   └── processed/              ← ML-ready
├── models/                     ← 5 trained .pkl models
├── requirements.txt
└── README.md
```

---

## 🚀 Run It Locally (2 minutes, no database)

```bash
git clone https://github.com/TechJas/AI_CIRCULAR-ECONOMY.git
cd AI_CIRCULAR-ECONOMY
pip install -r requirements.txt
streamlit run app/app.py
```

Open **http://localhost:8501** — the dashboard loads straight from the cleaned CSVs. (Supabase optional via `.env`.)

---

## 📸 Screenshots

<div align="center">

**Home — hero + live KPI cards**

<img src="app/assets/screenshots/home.png" width="620">

**Waste Utilization — waste-to-value profit predictions**

<img src="app/assets/screenshots/waste_utilization.png" width="620">

**Logistics — spoilage-risk route analytics**

<img src="app/assets/screenshots/logistics.png" width="620">

**Circular Score — composite sustainability index**

<img src="app/assets/screenshots/circular_score.png" width="620">

</div>

---

## 🙋 My Contribution

| Area | What I delivered |
|---|---|
| **Data Cleaning & Feature Engineering** | Cleaned the **logistics** & **waste-utilization** datasets — null handling with flags, 20+ derived features, encodings matched to model training |
| **Application Design** | Designed the full architecture — module/service layer split, dark glassmorphism UI, KPI card system, prediction flow |
| **End-to-End Ownership** | Took it from raw spreadsheets to a **deployed, database-free product** — with train/serve consistency verified in code |

*Built as a team — full attribution to all teammates goes here.*

---

## 🗺️ Roadmap

- [ ] Open-source the training notebooks (`01_data_cleaning` → `07_model_evaluation`)
- [ ] Live weather feed for next-day price forecasts
- [ ] Farmer-facing mobile alerts
- [ ] GIS route optimization for spoilage reduction
- [ ] Model retraining pipeline + metrics dashboard

---

## 📄 License

MIT — built for academic and research purposes.

---

<div align="center">
⭐**If this resonates, star the repo — it fuels the team**⭐
</div>
