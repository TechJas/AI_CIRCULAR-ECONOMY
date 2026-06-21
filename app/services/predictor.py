"""
predictor.py — Run ML predictions for each model.
"""
import pandas as pd
import numpy as np
import streamlit as st
from app.services.model_loader import load_model
from app.services.preprocessing_service import preprocess_for_model
from app.utils.constants import MODEL_TARGETS


def predict(model_key: str, raw_input: dict) -> dict:
    """
    Run a prediction for the given model.
    
    Args:
        model_key: One of 'farmer_income', 'market_price', 'marketplace', 
                   'logistics', 'waste_profit'
        raw_input: Dictionary of feature name → value from the UI form
    
    Returns:
        dict with 'prediction', 'target_name', 'success', and 'error' keys
    """
    result = {
        "prediction": None,
        "target_name": MODEL_TARGETS.get(model_key, "prediction"),
        "success": False,
        "error": None,
    }

    model = load_model(model_key)
    if model is None:
        result["error"] = f"Model `{model_key}` is not loaded."
        return result

    # Preprocess inputs
    df = preprocess_for_model(model_key, raw_input)
    if df is None:
        result["error"] = "Preprocessing failed."
        return result

    try:
        prediction = model.predict(df)
        result["prediction"] = float(prediction[0])
        result["success"] = True
    except Exception as e:
        result["error"] = f"Prediction error: {str(e)}"

    return result


def predict_batch(model_key: str, df: pd.DataFrame) -> list:
    """Run batch predictions on a DataFrame."""
    model = load_model(model_key)
    if model is None:
        return []

    try:
        predictions = model.predict(df)
        return predictions.tolist()
    except Exception as e:
        st.warning(f"Batch prediction failed for `{model_key}`: {e}")
        return []
