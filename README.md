# 🌾 AI Circular Economy Platform

> Banana Agricultural Intelligence — AI-powered dashboard for predicting farmer income, market prices, logistics spoilage, waste profitability, and circular economy scoring.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Connected-3ECF8E?style=flat-square&logo=supabase&logoColor=white)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Supabase
Edit the `.env` file with your Supabase credentials:
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
```

### 3. Add ML Models
Place your trained `.pkl` model files in the `models/` folder:
```
models/
├── farmer_income_model.pkl
├── banana_market_price_model.pkl
├── marketplace_transaction_model.pkl
├── logistics_spoilage_model.pkl
└── banana_waste_profit_model.pkl
```

### 4. Run the Dashboard
```bash
streamlit run app/app.py
```

---

## 📁 Project Structure

```
AI_CIRCULAR_ECONOMY/
├── app/
│   ├── app.py                     ← Main dashboard entry point
│   ├── modules/                   ← 6 feature modules (UI + logic)
│   ├── services/                  ← Supabase, ML, preprocessing
│   ├── utils/                     ← Helpers, constants
│   └── assets/                    ← CSS theme
├── models/                        ← Trained .pkl model files
├── data/                          ← Raw, cleaned, processed datasets
├── .env                           ← Supabase credentials
└── requirements.txt
```

## 📊 Modules

| Module | What It Does |
|---|---|
| **Farmer Income** | Predict annual income from farm characteristics |
| **Market Price** | Forecast banana modal prices by variety/location |
| **Marketplace** | Predict negotiated prices for transactions |
| **Logistics** | Analyze spoilage risk for transport routes |
| **Waste Utilization** | Calculate profitability of waste-to-value processing |
| **Circular Score** | Composite sustainability index across all dimensions |

## 🗄️ Supabase Tables

- `farmers` — Farmer demographics and income data
- `agri_market` — Market prices, weather, and demand data
- `marketplace_transactions` — Buyer-seller transaction records
- `logistics` — Transport routes and spoilage data
- `waste_utilization` — Waste processing and profitability data

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit + Custom CSS (Dark Glassmorphism)
- **Backend:** Supabase (PostgreSQL)
- **ML:** scikit-learn (.pkl models)
- **Charts:** Plotly
- **Deployment:** Streamlit Cloud

---

## 📄 License

MIT License — Built for academic and research purposes.
