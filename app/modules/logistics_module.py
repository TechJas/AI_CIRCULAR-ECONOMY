"""
logistics_module.py — Logistics & Spoilage Intelligence Dashboard.
Shows route analytics, vehicle performance, risk trends — NOT raw tables.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from app.services.predictor import predict
from app.services.insight_engine import logistics_insight
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import TABLE_LOGISTICS, VEHICLE_TYPES, SOURCE_DISTRICTS, DEST_MARKETS
from app.utils.helpers import (
    kpi_card_html, section_header, format_percentage,
    spoilage_to_risk, insight_card_html, empty_state,
    estimate_route_distance_km,
)

DELAY_RISK_OPTIONS = ["Low", "Medium", "High"]


def _refresh_logistics_distance():
    source = st.session_state.get("l_src", SOURCE_DISTRICTS[0])
    destination = st.session_state.get("l_dst", DEST_MARKETS[0])
    st.session_state["l_dis"] = estimate_route_distance_km(source, destination)
    st.session_state["l_auto_route"] = (source, destination)


def _logistics_insights(df: pd.DataFrame) -> list:
    insights = []
    if df.empty:
        return insights
    if "vehicle_type" in df.columns and "spoilage_percent" in df.columns:
        veh_grp = df.groupby("vehicle_type")["spoilage_percent"].mean()
        if not veh_grp.empty:
            best_v = veh_grp.idxmin()
            worst_v = veh_grp.idxmax()
            insights.append(f"🚛 {best_v}s show the lowest spoilage — preferred for long-haul routes.")
            insights.append(f"⚠️ {worst_v}s show the highest spoilage — avoid for perishable loads.")
    if "distance_km" in df.columns and "spoilage_percent" in df.columns:
        corr = df["distance_km"].corr(df["spoilage_percent"])
        insights.append(f"📍 Distance {'strongly' if abs(corr)>0.6 else 'moderately'} predicts spoilage (r={corr:.2f}).")
    if "source_district" in df.columns and "spoilage_percent" in df.columns:
        src_grp = df.groupby("source_district")["spoilage_percent"].mean()
        if not src_grp.empty:
            best_d = src_grp.idxmin()
            insights.append(f"✅ Routes from {best_d} have the lowest spoilage rates — ideal sourcing hub.")
    if "avg_transport_cost" in df.columns and "spoilage_percent" in df.columns:
        corr2 = df["avg_transport_cost"].corr(df["spoilage_percent"])
        direction = "reduces" if corr2 < 0 else "does not reduce"
        insights.append(f"💸 Higher transport spend {direction} spoilage (r={corr2:.2f}).")
    return insights


def render():
    st.markdown(section_header(
        "🚛 Logistics & Spoilage Intelligence",
        "Predict spoilage risk · Optimise routes · Identify high-risk transport patterns"
    ), unsafe_allow_html=True)

    client   = get_supabase_client()
    raw_data = fetch_table_data(client, TABLE_LOGISTICS)
    df       = pd.DataFrame(raw_data) if raw_data else pd.DataFrame()

    c1, c2, c3, c4 = st.columns(4)
    avg_spo  = df["spoilage_percent"].mean()          if not df.empty and "spoilage_percent"          in df.columns else 0
    avg_dist = df["distance_km"].mean()               if not df.empty and "distance_km"               in df.columns else 0
    avg_time = df["avg_delivery_time_hours"].mean()   if not df.empty and "avg_delivery_time_hours"   in df.columns else 0
    avg_cost = df["avg_transport_cost"].mean()        if not df.empty and "avg_transport_cost"        in df.columns else 0
    with c1: st.markdown(kpi_card_html("Avg Spoilage",  format_percentage(avg_spo), "🥬"), unsafe_allow_html=True)
    with c2: st.markdown(kpi_card_html("Avg Distance",  f"{avg_dist:.0f} km",       "📍"), unsafe_allow_html=True)
    with c3: st.markdown(kpi_card_html("Avg Time",      f"{avg_time:.1f} hrs",      "⏱️"), unsafe_allow_html=True)
    with c4: st.markdown(kpi_card_html("Avg Cost",      f"₹{avg_cost:,.0f}",        "💸"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### 🔮 Predict Spoilage Risk")
    st.info("ℹ️ Derived features (cost per km, efficiency scores) are auto-computed from your inputs.")

    st.session_state.setdefault("l_src", SOURCE_DISTRICTS[0])
    st.session_state.setdefault("l_dst", DEST_MARKETS[0])
    current_route = (st.session_state["l_src"], st.session_state["l_dst"])
    if (st.session_state.get("l_auto_route") != current_route
            or "l_dis" not in st.session_state):
        st.session_state["l_dis"] = estimate_route_distance_km(*current_route)
        st.session_state["l_auto_route"] = current_route

    c1, c2 = st.columns(2)
    with c1:
        source_dist    = st.selectbox("Source District",     SOURCE_DISTRICTS,   key="l_src", on_change=_refresh_logistics_distance)
        dest_market    = st.selectbox("Destination Market",  DEST_MARKETS,       key="l_dst", on_change=_refresh_logistics_distance)
        vehicle        = st.selectbox("Vehicle Type",        VEHICLE_TYPES,      key="l_veh")
        delay_risk     = st.selectbox("Seasonal Delay Risk", DELAY_RISK_OPTIONS, key="l_dly")
    with c2:
        distance       = st.number_input("Distance (km)",             1.0, 2000.0, key="l_dis", step=10.0, format="%.2f")
        transport_cost = st.number_input("Transport Cost (₹)",     100.0,500000.0,5000.0, step=100.0, key="l_cst")
        delivery_time  = st.number_input("Delivery Time (hours)",    0.5,   72.0,   8.0,  step=0.5,   key="l_tim")
        fuel_price     = st.number_input("Fuel Price (₹/L)",        50.0,  200.0, 100.0,  step=1.0,   key="l_fue")
        road_score     = st.slider("Road Condition Score (1–10)",    1.0,   10.0,   6.0,  step=0.5,   key="l_rod")
        freq           = st.number_input("Transport Frequency (weekly)", 1, 30, 5, step=1,            key="l_frq")
    submitted = st.button("🚛 Analyse Spoilage Risk", width="stretch")

    if submitted:
        raw = {
            "source_district": source_dist, "destination_market": dest_market,
            "vehicle_type": vehicle, "distance_km": distance,
            "avg_transport_cost": transport_cost, "avg_delivery_time_hours": delivery_time,
            "fuel_price": fuel_price, "road_condition_score": road_score,
            "transport_frequency_weekly": freq, "seasonal_delay_risk": delay_risk,
        }
        with st.spinner("Analysing route conditions..."):
            result = predict("logistics", raw)
        if result["success"]:
            predicted  = result["prediction"]
            risk_level = spoilage_to_risk(predicted)
            ins = logistics_insight(predicted)
            st.markdown("---")
            bg_map = {
                "LOW":    "linear-gradient(135deg,#00E676,#00C853)",
                "MEDIUM": "linear-gradient(135deg,#FF9800,#F57C00)",
                "HIGH":   "linear-gradient(135deg,#FF5252,#D32F2F)",
            }
            r1, r2 = st.columns([1, 2])
            with r1:
                st.markdown(f"""
                <div style="background:{bg_map[risk_level]};border-radius:16px;padding:32px;text-align:center;">
                    <p style="color:rgba(0,0,0,.6);margin:0;font-size:.85rem;text-transform:uppercase;">Spoilage Prediction</p>
                    <h1 style="color:#0F1117;margin:8px 0;font-size:2.5rem;">{format_percentage(predicted)}</h1>
                    <p style="color:rgba(0,0,0,.7);margin:0;">{risk_level} RISK</p>
                </div>""", unsafe_allow_html=True)
            with r2:
                st.markdown(f"#### 💡 {ins['headline']}")
                for d in ins["details"]: st.markdown(d)
                st.info(f"**Recommendation:** {ins['recommendation']}")
        else:
            st.error(f"Prediction failed: {result['error']}")

    st.markdown("---")
    st.markdown("### 🧠 Logistics Intelligence")
    if df.empty:
        st.markdown(empty_state("Connect Supabase to see logistics analytics."), unsafe_allow_html=True)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["📉 Spoilage Patterns", "🚗 Vehicle Performance", "📍 Route Intelligence", "🔍 Sample Preview"])

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            if "distance_km" in df.columns and "spoilage_percent" in df.columns:
                fig = px.scatter(df, x="distance_km", y="spoilage_percent",
                                 color="vehicle_type" if "vehicle_type" in df.columns else None,
                                 title="Spoilage vs Distance (by Vehicle Type)",
                                 color_discrete_sequence=px.colors.qualitative.Set2,
                                 opacity=0.75, size_max=8)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "avg_delivery_time_hours" in df.columns and "spoilage_percent" in df.columns:
                fig = px.scatter(df, x="avg_delivery_time_hours", y="spoilage_percent",
                                 color_discrete_sequence=["#FF9800"], opacity=0.75,
                                 title="Spoilage vs Delivery Time (hours)")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        insights = _logistics_insights(df)
        if insights:
            st.markdown(insight_card_html(insights), unsafe_allow_html=True)

    with tab2:
        if "vehicle_type" in df.columns and "spoilage_percent" in df.columns:
            agg = df.groupby("vehicle_type")["spoilage_percent"].mean().sort_values().reset_index()
            fig = px.bar(agg, x="vehicle_type", y="spoilage_percent",
                         color="spoilage_percent",
                         color_continuous_scale=["#00E676","#FF5252"],
                         title="Avg Spoilage % by Vehicle Type (lower = better)")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        if "source_district" in df.columns and "spoilage_percent" in df.columns:
            agg = df.groupby("source_district")["spoilage_percent"].mean().sort_values().reset_index()
            fig = px.bar(agg, x="source_district", y="spoilage_percent",
                         color="spoilage_percent",
                         color_continuous_scale=["#00E676","#FF5252"],
                         title="Avg Spoilage by Source District")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.caption("📋 Sample preview — 10 records only")
        cols = ["source_district","destination_market","vehicle_type","distance_km","spoilage_percent","avg_transport_cost"]
        preview_cols = [c for c in cols if c in df.columns]
        st.dataframe(df[preview_cols].head(10), use_container_width=True)
