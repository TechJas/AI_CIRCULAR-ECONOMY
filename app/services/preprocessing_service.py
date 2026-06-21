"""
preprocessing_service.py — Transform raw UI form inputs into model-ready DataFrames.
Each model has a dedicated preprocessor that handles OHE, encoding, and computed features.
"""
import pandas as pd
import numpy as np
from app.utils.constants import (
    VEHICLE_TYPE_ENCODE, SOURCE_DISTRICT_ENCODE, DEST_MARKET_ENCODE,
    FARMER_FEATURES, MARKET_FEATURES, LOGISTICS_FEATURES, WASTE_FEATURES,
)


# ─────────────────────────────────────────────────────────────────
# 1. FARMER INCOME — OHE encoding (46 binary columns)
# ─────────────────────────────────────────────────────────────────
def preprocess_farmer(raw: dict) -> pd.DataFrame:
    """
    Convert farmer form inputs into 46 OHE binary columns.
    raw keys: age, farming_experience_years, farm_size_hectare,
              district, gender, irrigation_type, fertilizer_usage,
              smartphone_access, marketplace_usage_frequency,
              preferred_banana_variety, education_level, organic_farming
    """
    row = {col: 0 for col in FARMER_FEATURES}

    # Numeric passthrough
    row["age"]                      = float(raw.get("age", 35))
    row["farming_experience_years"] = float(raw.get("farming_experience_years", 10))
    row["farm_size_hectare"]        = float(raw.get("farm_size_hectare", 2.0))

    # OHE: district
    district = raw.get("district", "")
    col = f"district_{district}"
    if col in row:
        row[col] = 1

    # OHE: gender (only gender_Male exists)
    if raw.get("gender", "") == "Male":
        row["gender_Male"] = 1

    # OHE: irrigation_type
    irr = raw.get("irrigation_type", "")
    col = f"irrigation_type_{irr}"
    if col in row:
        row[col] = 1

    # OHE: fertilizer_usage
    fert = raw.get("fertilizer_usage", "")
    col = f"fertilizer_usage_{fert}"
    if col in row:
        row[col] = 1

    # OHE: smartphone_access
    if raw.get("smartphone_access", "") == "Yes":
        row["smartphone_access_Yes"] = 1

    # OHE: marketplace_usage_frequency
    freq = raw.get("marketplace_usage_frequency", "")
    col = f"marketplace_usage_frequency_{freq}"
    if col in row:
        row[col] = 1

    # OHE: preferred_banana_variety
    var = raw.get("preferred_banana_variety", "")
    col = f"preferred_banana_variety_{var}"
    if col in row:
        row[col] = 1

    # OHE: education_level
    edu = raw.get("education_level", "")
    col = f"education_level_{edu}"
    if col in row:
        row[col] = 1

    # OHE: organic_farming
    if raw.get("organic_farming", "") == "Yes":
        row["organic_farming_Yes"] = 1

    return pd.DataFrame([row])[FARMER_FEATURES]


# ─────────────────────────────────────────────────────────────────
# 2. MARKET PRICE & MARKETPLACE — 7 numeric features
# ─────────────────────────────────────────────────────────────────
def preprocess_market(raw: dict) -> pd.DataFrame:
    """
    Both market_price and marketplace models use the same 7 features.
    raw keys: month, year, arrivals_tonnes, rainfall_mm,
              temperature_celsius, humidity_percent, demand_index
    """
    row = {
        "month":               float(raw.get("month", 6)),
        "year":                float(raw.get("year", 2024)),
        "arrivals_tonnes":     float(raw.get("arrivals_tonnes", 100)),
        "rainfall_mm":         float(raw.get("rainfall_mm", 50)),
        "temperature_celsius": float(raw.get("temperature_celsius", 30)),
        "humidity_percent":    float(raw.get("humidity_percent", 65)),
        "demand_index":        float(raw.get("demand_index", 50)),
    }
    return pd.DataFrame([row])[MARKET_FEATURES]


# ─────────────────────────────────────────────────────────────────
# 3. LOGISTICS — 13 features with computed columns + label encoding
# ─────────────────────────────────────────────────────────────────
def preprocess_logistics(raw: dict) -> pd.DataFrame:
    """
    Compute derived logistics features from base inputs.
    raw keys: distance_km, avg_transport_cost, avg_delivery_time_hours,
              fuel_price, road_condition_score, transport_frequency_weekly,
              vehicle_type, source_district, destination_market,
              seasonal_delay_risk (text: Low/Medium/High)
    """
    dist   = float(raw.get("distance_km", 150))
    cost   = float(raw.get("avg_transport_cost", 5000))
    time_h = float(raw.get("avg_delivery_time_hours", 8))
    fuel   = float(raw.get("fuel_price", 100))
    road   = float(raw.get("road_condition_score", 6))
    freq   = float(raw.get("transport_frequency_weekly", 5))

    # Computed features (mirror training pipeline)
    cost_per_km         = cost / dist if dist > 0 else 0
    delivery_efficiency = freq / time_h if time_h > 0 else 0
    transport_q_score   = road * (freq / 10)          # proxy
    delay_risk_map      = {"Low": 1, "Medium": 2, "High": 3}
    delay_score         = delay_risk_map.get(raw.get("seasonal_delay_risk", "Low"), 1)

    # Label-encoded categoricals
    vehicle_enc  = VEHICLE_TYPE_ENCODE.get(raw.get("vehicle_type", "Truck"), 3)
    src_enc      = SOURCE_DISTRICT_ENCODE.get(raw.get("source_district", "Madurai"), 5)
    dest_enc     = DEST_MARKET_ENCODE.get(raw.get("destination_market", "Chennai"), 0)

    row = {
        "distance_km":               dist,
        "avg_transport_cost":        cost,
        "avg_delivery_time_hours":   time_h,
        "fuel_price":                fuel,
        "road_condition_score":      road,
        "transport_frequency_weekly":freq,
        "cost_per_km":               cost_per_km,
        "delivery_efficiency":       delivery_efficiency,
        "transport_quality_score":   transport_q_score,
        "seasonal_delay_risk_score": float(delay_score),
        "vehicle_type_encoded":      float(vehicle_enc),
        "destination_market_encoded":float(dest_enc),
        "source_district_encoded":   float(src_enc),
    }
    return pd.DataFrame([row])[LOGISTICS_FEATURES]


# ─────────────────────────────────────────────────────────────────
# 4. WASTE PROFIT — 14 features with derived output estimates
# ─────────────────────────────────────────────────────────────────
# Typical conversion ratios by waste type (from agricultural literature)
WASTE_RATIOS = {
    "Peel":  {"fiber": 0.08, "compost": 0.35, "paper": 0.05, "carbon": 0.6},
    "Stem":  {"fiber": 0.25, "compost": 0.20, "paper": 0.10, "carbon": 0.7},
    "Leaf":  {"fiber": 0.15, "compost": 0.30, "paper": 0.08, "carbon": 0.8},
    "Fiber": {"fiber": 0.40, "compost": 0.10, "paper": 0.15, "carbon": 0.5},
    "Mixed": {"fiber": 0.15, "compost": 0.28, "paper": 0.07, "carbon": 0.65},
}

def preprocess_waste(raw: dict) -> pd.DataFrame:
    """
    Compute all 14 waste model features from user inputs.
    raw keys: waste_quantity_kg, processing_cost, processing_time_hours,
              waste_type, carbon_reduction_score (optional)
    """
    qty      = float(raw.get("waste_quantity_kg", 500))
    cost     = float(raw.get("processing_cost", 5000))
    time_h   = float(raw.get("processing_time_hours", 8))
    wtype    = raw.get("waste_type", "Mixed")
    carbon   = float(raw.get("carbon_reduction_score", 5.0))

    ratios   = WASTE_RATIOS.get(wtype, WASTE_RATIOS["Mixed"])
    fiber_kg    = qty * ratios["fiber"]
    compost_kg  = qty * ratios["compost"]
    paper_kg    = qty * ratios["paper"]
    total_kg    = fiber_kg + compost_kg + paper_kg

    fiber_eff   = fiber_kg   / qty if qty > 0 else 0
    compost_eff = compost_kg / qty if qty > 0 else 0
    paper_eff   = paper_kg   / qty if qty > 0 else 0
    cost_per_kg = cost       / qty if qty > 0 else 0
    carbon_eff  = carbon     / qty if qty > 0 else 0
    proc_eff    = total_kg   / time_h if time_h > 0 else 0

    row = {
        "waste_quantity_kg":    qty,
        "fiber_output_kg":      fiber_kg,
        "compost_output_kg":    compost_kg,
        "paper_output_kg":      paper_kg,
        "processing_cost":      cost,
        "carbon_reduction_score": carbon,
        "processing_time_hours":  time_h,
        "fiber_efficiency":     fiber_eff,
        "compost_efficiency":   compost_eff,
        "paper_efficiency":     paper_eff,
        "total_output_kg":      total_kg,
        "carbon_efficiency":    carbon_eff,
        "cost_per_kg":          cost_per_kg,
        "processing_efficiency":proc_eff,
    }
    return pd.DataFrame([row])[WASTE_FEATURES]


# ─────────────────────────────────────────────────────────────────
# Unified dispatcher
# ─────────────────────────────────────────────────────────────────
def preprocess_for_model(model_key: str, raw_input: dict) -> pd.DataFrame:
    """Route to the correct preprocessor based on model key."""
    dispatchers = {
        "farmer_income": preprocess_farmer,
        "market_price":  preprocess_market,
        "marketplace":   preprocess_market,
        "logistics":     preprocess_logistics,
        "waste_profit":  preprocess_waste,
    }
    fn = dispatchers.get(model_key)
    if fn is None:
        return None
    try:
        return fn(raw_input)
    except Exception as e:
        import streamlit as st
        st.error(f"Preprocessing error for `{model_key}`: {e}")
        return None
