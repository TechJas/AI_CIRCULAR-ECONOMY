"""
circular_score_module.py — Circular Economy Score Dashboard Module.
Aggregates insights from all models into a single composite score.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import (
    TABLE_FARMERS, TABLE_AGRI_MARKET, TABLE_LOGISTICS,
    TABLE_WASTE, TABLE_MARKETPLACE,
)
from app.utils.helpers import kpi_card_html, section_header, format_currency, format_percentage, empty_state


def _normalize_score(value, min_val, max_val, invert=False):
    """Normalize a value to 0-100 scale."""
    if max_val == min_val:
        return 50
    score = ((value - min_val) / (max_val - min_val)) * 100
    if invert:
        score = 100 - score
    return max(0, min(100, score))


def render():
    """Render the Circular Economy Score Dashboard."""
    st.markdown(section_header(
        "🌍 Circular Economy Score",
        "Composite sustainability index across all agricultural dimensions"
    ), unsafe_allow_html=True)

    client = get_supabase_client()

    # ─── Fetch All Data ──────────────────────────────────────────
    farmers_data = fetch_table_data(client, TABLE_FARMERS)
    market_data = fetch_table_data(client, TABLE_AGRI_MARKET)
    logistics_data = fetch_table_data(client, TABLE_LOGISTICS)
    waste_data = fetch_table_data(client, TABLE_WASTE)
    marketplace_data = fetch_table_data(client, TABLE_MARKETPLACE)

    df_farmers = pd.DataFrame(farmers_data) if farmers_data else pd.DataFrame()
    df_market = pd.DataFrame(market_data) if market_data else pd.DataFrame()
    df_logistics = pd.DataFrame(logistics_data) if logistics_data else pd.DataFrame()
    df_waste = pd.DataFrame(waste_data) if waste_data else pd.DataFrame()
    df_marketplace = pd.DataFrame(marketplace_data) if marketplace_data else pd.DataFrame()

    # ─── Calculate Dimension Scores ──────────────────────────────
    scores = {}

    # Farmer Prosperity Score (higher income = better)
    if not df_farmers.empty and "annual_income" in df_farmers.columns:
        avg_income = df_farmers["annual_income"].mean()
        scores["Farmer Prosperity"] = _normalize_score(avg_income, 50000, 500000)
    else:
        scores["Farmer Prosperity"] = 0

    # Market Stability Score (lower price volatility = better)
    if not df_market.empty and "modal_price" in df_market.columns:
        price_std = df_market["modal_price"].std()
        price_mean = df_market["modal_price"].mean()
        cv = (price_std / price_mean * 100) if price_mean > 0 else 50
        scores["Market Stability"] = _normalize_score(cv, 0, 100, invert=True)
    else:
        scores["Market Stability"] = 0

    # Logistics Efficiency Score (lower spoilage = better)
    if not df_logistics.empty and "spoilage_percent" in df_logistics.columns:
        avg_spoilage = df_logistics["spoilage_percent"].mean()
        scores["Logistics Efficiency"] = _normalize_score(avg_spoilage, 0, 30, invert=True)
    else:
        scores["Logistics Efficiency"] = 0

    # Waste Circularity Score (higher profit margin = better)
    if not df_waste.empty and "profit_margin" in df_waste.columns:
        avg_margin = df_waste["profit_margin"].mean()
        scores["Waste Circularity"] = _normalize_score(avg_margin, 0, 50)
    else:
        scores["Waste Circularity"] = 0

    # Marketplace Activity Score (higher transaction volume = better)
    if not df_marketplace.empty and "quantity_tonnes" in df_marketplace.columns:
        total_volume = df_marketplace["quantity_tonnes"].sum()
        scores["Market Activity"] = _normalize_score(total_volume, 0, 50000)
    else:
        scores["Market Activity"] = 0

    # Composite Score
    composite_score = sum(scores.values()) / max(len(scores), 1)

    # ─── Composite Score Display ─────────────────────────────────
    score_color = "#00E676" if composite_score >= 70 else "#FF9800" if composite_score >= 40 else "#FF5252"
    st.markdown(f"""
    <div style="
        background: rgba(30, 33, 48, 0.9);
        backdrop-filter: blur(16px);
        border: 2px solid {score_color};
        border-radius: 24px;
        padding: 40px;
        text-align: center;
        margin-bottom: 24px;
        box-shadow: 0 0 40px {score_color}33;
    ">
        <p style="color: #B0BEC5; font-size: 1rem; margin: 0; text-transform: uppercase; letter-spacing: 2px;">
            Circular Economy Composite Score
        </p>
        <h1 style="
            color: {score_color};
            font-size: 5rem;
            margin: 12px 0;
            font-weight: 800;
            text-shadow: 0 0 30px {score_color}55;
        ">{composite_score:.0f}</h1>
        <p style="color: #B0BEC5; font-size: 1.1rem; margin: 0;">out of 100</p>
    </div>
    """, unsafe_allow_html=True)

    # ─── Dimension Score Cards ───────────────────────────────────
    icons = {
        "Farmer Prosperity": "👨‍🌾",
        "Market Stability": "📈",
        "Logistics Efficiency": "🚛",
        "Waste Circularity": "♻️",
        "Market Activity": "🤝",
    }

    cols = st.columns(len(scores))
    for i, (dim, score) in enumerate(scores.items()):
        with cols[i]:
            st.markdown(kpi_card_html(dim, f"{score:.0f}", icons.get(dim, "📊")), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ─── Radar Chart ─────────────────────────────────────────────
    st.markdown("### 🕸️ Sustainability Radar")

    categories = list(scores.keys())
    values = list(scores.values())
    # Close the polygon
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=categories_closed,
        fill='toself',
        fillcolor='rgba(46, 125, 50, 0.3)',
        line=dict(color='#4CAF50', width=2),
        name='Current Score',
    ))
    fig.add_trace(go.Scatterpolar(
        r=[80] * len(categories_closed),
        theta=categories_closed,
        fill='toself',
        fillcolor='rgba(249, 168, 37, 0.1)',
        line=dict(color='#F9A825', width=1, dash='dot'),
        name='Target (80)',
    ))
    fig.update_layout(
        polar=dict(
            bgcolor='rgba(0,0,0,0)',
            radialaxis=dict(visible=True, range=[0, 100], gridcolor='rgba(255,255,255,0.1)'),
            angularaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#FFFFFF",
        showlegend=True,
        legend=dict(x=0.85, y=1.15),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ─── District Leaderboard ────────────────────────────────────
    st.markdown("### 🏆 District Leaderboard")

    if not df_waste.empty and "district" in df_waste.columns:
        district_scores = []

        for district in df_waste["district"].unique():
            d_score = 0
            count = 0

            if not df_waste.empty and "profit_margin" in df_waste.columns:
                d_waste = df_waste[df_waste["district"] == district]["profit_margin"].mean()
                d_score += _normalize_score(d_waste, 0, 50)
                count += 1

            if not df_farmers.empty and "district" in df_farmers.columns and "annual_income" in df_farmers.columns:
                d_farmer = df_farmers[df_farmers["district"] == district]["annual_income"].mean()
                if not pd.isna(d_farmer):
                    d_score += _normalize_score(d_farmer, 50000, 500000)
                    count += 1

            if count > 0:
                district_scores.append({"District": district, "Score": d_score / count})

        if district_scores:
            df_leaderboard = pd.DataFrame(district_scores).sort_values("Score", ascending=False)
            fig = px.bar(
                df_leaderboard, x="District", y="Score",
                color="Score",
                color_continuous_scale=["#FF5252", "#FF9800", "#00E676"],
                title="Circular Economy Score by District",
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#FFFFFF",
                yaxis_range=[0, 100],
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.markdown(empty_state("Need data from all modules to generate leaderboard."), unsafe_allow_html=True)
