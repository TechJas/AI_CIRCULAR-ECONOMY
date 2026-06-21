"""
app.py — Main Streamlit Dashboard Entry Point.
Banana Agricultural Circular Economy Intelligence Platform.
"""
import sys
import os

# Add project root to path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import (
    TABLE_FARMERS, TABLE_AGRI_MARKET, TABLE_LOGISTICS,
    TABLE_WASTE, TABLE_MARKETPLACE,
)
from app.utils.helpers import kpi_card_html, format_currency, format_percentage


# ─── Page Configuration ──────────────────────────────────────────
st.set_page_config(
    page_title="🌾 AI Circular Economy Platform",
    page_icon="🍌",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ─── Load Custom CSS ─────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()


# ─── Sidebar Navigation ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="
            font-size: 1.8rem;
            background: linear-gradient(135deg, #2E7D32, #F9A825);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
        ">🍌 AI Circular Economy</h1>
        <p style="color: #B0BEC5; font-size: 0.8rem; margin: 4px 0 0 0;">
            Banana Agricultural Intelligence Platform
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "Navigate",
        [
            "🏠 Home",
            "👨‍🌾 Farmer Income",
            "📈 Market Price",
            "🤝 Marketplace",
            "🚛 Logistics",
            "♻️ Waste Utilization",
            "🌍 Circular Score",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 10px;">
        <p style="color: #546E7A; font-size: 0.7rem;">
            Powered by ML + Supabase<br>
            © 2026 AI Circular Economy
        </p>
    </div>
    """, unsafe_allow_html=True)


# ─── Home Page ───────────────────────────────────────────────────
def render_home():
    """Render the home / overview page."""

    # Hero Section
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(46,125,50,0.3), rgba(249,168,37,0.15));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 24px;
        padding: 48px 40px;
        margin-bottom: 32px;
        text-align: center;
    ">
        <h1 style="
            font-size: 2.8rem;
            font-weight: 800;
            background: linear-gradient(135deg, #4CAF50, #F9A825);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0 0 12px 0;
        ">Banana Agricultural Intelligence</h1>
        <p style="
            color: #B0BEC5;
            font-size: 1.15rem;
            max-width: 700px;
            margin: 0 auto;
            line-height: 1.6;
        ">
            AI-powered circular economy platform for predicting farmer income, market prices,
            logistics spoilage, waste profitability — and driving sustainable agriculture.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ─── Live KPI Cards ──────────────────────────────────────────
    client = get_supabase_client()

    farmers_data = fetch_table_data(client, TABLE_FARMERS)
    market_data = fetch_table_data(client, TABLE_AGRI_MARKET)
    logistics_data = fetch_table_data(client, TABLE_LOGISTICS)
    waste_data = fetch_table_data(client, TABLE_WASTE)

    df_farmers = pd.DataFrame(farmers_data) if farmers_data else pd.DataFrame()
    df_market = pd.DataFrame(market_data) if market_data else pd.DataFrame()
    df_logistics = pd.DataFrame(logistics_data) if logistics_data else pd.DataFrame()
    df_waste = pd.DataFrame(waste_data) if waste_data else pd.DataFrame()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        count = len(df_farmers) if not df_farmers.empty else 0
        st.markdown(kpi_card_html("Active Farmers", f"{count:,}", "👨‍🌾"), unsafe_allow_html=True)

    with col2:
        avg_price = df_market["modal_price"].mean() if not df_market.empty and "modal_price" in df_market.columns else 0
        st.markdown(kpi_card_html("Avg Market Price", format_currency(avg_price), "💹"), unsafe_allow_html=True)

    with col3:
        avg_spoilage = df_logistics["spoilage_percent"].mean() if not df_logistics.empty and "spoilage_percent" in df_logistics.columns else 0
        st.markdown(kpi_card_html("Avg Spoilage", format_percentage(avg_spoilage), "🥬"), unsafe_allow_html=True)

    with col4:
        avg_margin = df_waste["profit_margin"].mean() if not df_waste.empty and "profit_margin" in df_waste.columns else 0
        st.markdown(kpi_card_html("Waste Profit", format_percentage(avg_margin), "♻️"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ─── Quick Access Cards ──────────────────────────────────────
    st.markdown("### 🚀 Quick Access")

    qc1, qc2, qc3 = st.columns(3)

    modules_info = [
        ("👨‍🌾 Farmer Income", "Predict annual income based on farm characteristics", "#2E7D32"),
        ("📈 Market Price", "Forecast banana prices by variety, season, and location", "#F9A825"),
        ("🤝 Marketplace", "Analyze transaction patterns and negotiate prices", "#7B1FA2"),
        ("🚛 Logistics", "Optimize routes and minimize spoilage losses", "#FF5722"),
        ("♻️ Waste-to-Value", "Turn banana waste into circular economy profits", "#00BFA5"),
        ("🌍 Circular Score", "View your composite sustainability index", "#1565C0"),
    ]

    cols = st.columns(3)
    for i, (title, desc, color) in enumerate(modules_info):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="
                background: rgba(30, 33, 48, 0.8);
                backdrop-filter: blur(12px);
                border: 1px solid {color}44;
                border-radius: 16px;
                padding: 24px;
                margin-bottom: 16px;
                transition: transform 0.2s ease;
            ">
                <h3 style="color: {color}; margin: 0 0 8px 0; font-size: 1.1rem;">{title}</h3>
                <p style="color: #B0BEC5; font-size: 0.85rem; margin: 0; line-height: 1.5;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    # ─── Data Overview ───────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📊 Platform Data Summary")

    data_summary = {
        "Table": [TABLE_FARMERS, TABLE_AGRI_MARKET, TABLE_LOGISTICS, TABLE_MARKETPLACE, TABLE_WASTE],
        "Records": [
            len(df_farmers),
            len(df_market),
            len(df_logistics),
            len(pd.DataFrame(fetch_table_data(client, TABLE_MARKETPLACE))) if client else 0,
            len(df_waste),
        ],
        "Status": ["🟢 Connected" if len(df_farmers) > 0 else "⚪ No Data",
                    "🟢 Connected" if len(df_market) > 0 else "⚪ No Data",
                    "🟢 Connected" if len(df_logistics) > 0 else "⚪ No Data",
                    "🟢 Connected",
                    "🟢 Connected" if len(df_waste) > 0 else "⚪ No Data"],
    }
    st.dataframe(pd.DataFrame(data_summary), use_container_width=True, hide_index=True)


# ─── Page Router ─────────────────────────────────────────────────
if page == "🏠 Home":
    render_home()

elif page == "👨‍🌾 Farmer Income":
    from app.modules.farmer_module import render
    render()

elif page == "📈 Market Price":
    from app.modules.market_module import render
    render()

elif page == "🤝 Marketplace":
    from app.modules.marketplace_module import render
    render()

elif page == "🚛 Logistics":
    from app.modules.logistics_module import render
    render()

elif page == "♻️ Waste Utilization":
    from app.modules.waste_module import render
    render()

elif page == "🌍 Circular Score":
    from app.modules.circular_score_module import render
    render()
