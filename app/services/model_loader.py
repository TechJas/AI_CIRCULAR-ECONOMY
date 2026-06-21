"""
model_loader.py — Load and cache ML models from .pkl files.
"""
import os
import joblib
import streamlit as st
from app.utils.constants import MODEL_PATHS


@st.cache_resource
def load_model(model_key: str):
    """
    Load a single ML model by key.
    Keys: 'farmer_income', 'market_price', 'marketplace', 'logistics', 'waste_profit'
    """
    path = MODEL_PATHS.get(model_key)
    if path is None:
        st.error(f"Unknown model key: `{model_key}`")
        return None

    if not os.path.exists(path):
        st.warning(f"Model file not found: `{os.path.basename(path)}`. Please place it in the `models/` folder.")
        return None

    try:
        model = joblib.load(path)
        return model
    except Exception as e:
        st.error(f"Failed to load model `{model_key}`: {e}")
        return None


@st.cache_resource
def load_all_models():
    """Load all ML models and return as a dictionary."""
    models = {}
    for key in MODEL_PATHS:
        model = load_model(key)
        if model is not None:
            models[key] = model
    return models


def get_model_info(model_key: str):
    """Get metadata about a loaded model."""
    model = load_model(model_key)
    if model is None:
        return {"status": "not_loaded", "type": None, "features": None}

    info = {
        "status": "loaded",
        "type": type(model).__name__,
    }

    # Try to extract feature names if the model supports it
    if hasattr(model, "feature_names_in_"):
        info["features"] = list(model.feature_names_in_)
    elif hasattr(model, "n_features_in_"):
        info["n_features"] = model.n_features_in_

    return info
