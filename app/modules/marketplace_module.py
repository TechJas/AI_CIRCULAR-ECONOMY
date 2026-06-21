"""
marketplace_module.py — Marketplace Transaction Intelligence Dashboard.
Shows buyer patterns, volume trends — NOT raw table dumps.
"""
import datetime
import streamlit as st
import pandas as pd
import plotly.express as px
from app.services.predictor import predict
from app.services.insight_engine import marketplace_insight
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import TABLE_MARKETPLACE
from app.utils.helpers import kpi_card_html, section_header, format_currency, insight_card_html, empty_state

MONTHS = ["January","February","March","April","May","June",
          "July","August","September","October","November","December"]


def _mp_insights(df: pd.DataFrame) -> list:
    insights = []
    if df.empty:
        return insights
    if "buyer_type" in df.columns and "negotiated_price" in df.columns:
        bp_grp = df.groupby("buyer_type")["negotiated_price"].mean()
        if not bp_grp.empty:
            best_b = bp_grp.idxmax()
            insights.append(f"🏆 {best_b}s offer the highest negotiated prices on average.")
    if "quality_grade" in df.columns and "negotiated_price" in df.columns:
        grp = df.groupby("quality_grade")["negotiated_price"].mean()
        if "A" in grp and "C" in grp:
            premium = grp["A"] - grp["C"]
            insights.append(f"⭐ Grade A quality commands {format_currency(premium)} premium over Grade C.")
    if "banana_variety" in df.columns and "quantity_tonnes" in df.columns:
        vol_grp = df.groupby("banana_variety")["quantity_tonnes"].sum()
        if not vol_grp.empty:
            top_v = vol_grp.idxmax()
            insights.append(f"🍌 {top_v} is the highest-volume variety in the marketplace.")
    if "buyer_type" in df.columns:
        vc = df["buyer_type"].value_counts()
        if not vc.empty:
            top_buyer = vc.idxmax()
            pct = vc.max() / len(df) * 100
            insights.append(f"📦 {top_buyer}s represent {pct:.0f}% of all transactions.")
    return insights


def render():
    st.markdown(section_header(
        "🤝 Marketplace Intelligence",
        "Predict negotiated prices · Analyse buyer patterns · Optimise transaction strategy"
    ), unsafe_allow_html=True)

    client   = get_supabase_client()
    raw_data = fetch_table_data(client, TABLE_MARKETPLACE) if client else []
    df       = pd.DataFrame(raw_data) if raw_data else pd.DataFrame()

    c1, c2, c3, c4 = st.columns(4)
    total = len(df)
    avg_p = df["negotiated_price"].mean() if not df.empty and "negotiated_price" in df.columns else 0
    avg_q = df["quantity_tonnes"].mean()  if not df.empty and "quantity_tonnes"  in df.columns else 0
    avg_r = df["buyer_rating"].mean()     if not df.empty and "buyer_rating"     in df.columns else 0
    with c1: st.markdown(kpi_card_html("Total Transactions", f"{total:,}", "📦"), unsafe_allow_html=True)
    with c2: st.markdown(kpi_card_html("Avg Price", format_currency(avg_p), "💰"), unsafe_allow_html=True)
    with c3: st.markdown(kpi_card_html("Avg Quantity", f"{avg_q:.1f} T", "⚖️"), unsafe_allow_html=True)
    with c4: st.markdown(kpi_card_html("Buyer Rating", f"{avg_r:.1f}/5", "⭐"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### 🔮 Predict Transaction Price")
    with st.form("mp_pred_form"):
        c1, c2 = st.columns(2)
        with c1:
            month    = st.selectbox("Month", MONTHS, index=datetime.date.today().month-1, key="mp_month")
            year     = st.number_input("Year", 2020, 2030, datetime.date.today().year, step=1, key="mp_year")
            arrivals = st.number_input("Market Arrivals (tonnes)", 0.0, 10000.0, 100.0, step=10.0, key="mp_arr")
            rainfall = st.number_input("Rainfall (mm)", 0.0, 500.0, 50.0, step=5.0, key="mp_rain")
        with c2:
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 30.0, step=0.5, key="mp_temp")
            humidity    = st.slider("Humidity (%)", 20.0, 100.0, 65.0, step=1.0, key="mp_hum")
            demand_idx  = st.slider("Demand Index (0–100)", 0.0, 100.0, 50.0, step=1.0, key="mp_dem")
        submitted = st.form_submit_button("🤝 Predict Price", use_container_width=True)

    if submitted:
        raw = {"month": MONTHS.index(month)+1, "year": year, "arrivals_tonnes": arrivals,
               "rainfall_mm": rainfall, "temperature_celsius": temperature,
               "humidity_percent": humidity, "demand_index": demand_idx}
        with st.spinner("Analysing..."):
            result = predict("marketplace", raw)
        if result["success"]:
            predicted = result["prediction"]
            ins = marketplace_insight(predicted)
            st.markdown("---")
            r1, r2 = st.columns([1, 2])
            with r1:
                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#7B1FA2,#4A148C);border-radius:16px;padding:32px;text-align:center;">
                    <p style="color:#CE93D8;margin:0;font-size:.85rem;text-transform:uppercase;">Predicted Price</p>
                    <h1 style="color:#FFF;margin:8px 0;font-size:2.5rem;">{format_currency(predicted)}</h1>
                    <p style="color:#CE93D8;margin:0;">per tonne</p>
                </div>""", unsafe_allow_html=True)
            with r2:
                st.markdown(f"#### 💡 {ins['headline']}")
                for d in ins["details"]: st.markdown(d)
                st.info(f"**Recommendation:** {ins['recommendation']}")
        else:
            st.error(f"Prediction failed: {result['error']}")

    st.markdown("---")
    st.markdown("### 🧠 Transaction Intelligence")
    if df.empty:
        st.markdown(empty_state("Connect Supabase to see transaction analytics."), unsafe_allow_html=True)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["🏷️ Buyer Intelligence", "🍌 Volume Analysis", "⭐ Quality vs Price", "🔍 Sample Preview"])

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            if "buyer_type" in df.columns and "negotiated_price" in df.columns:
                agg = df.groupby("buyer_type")["negotiated_price"].mean().sort_values(ascending=False).reset_index()
                fig = px.bar(agg, x="buyer_type", y="negotiated_price",
                             color="negotiated_price", color_continuous_scale=["#7B1FA2","#CE93D8"],
                             title="Avg Price by Buyer Type")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "buyer_type" in df.columns:
                counts = df["buyer_type"].value_counts().reset_index()
                counts.columns = ["buyer_type","count"]
                fig = px.pie(counts, values="count", names="buyer_type",
                             title="Transaction Share by Buyer Type",
                             color_discrete_sequence=px.colors.qualitative.Set2)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        insights = _mp_insights(df)
        if insights:
            st.markdown(insight_card_html(insights), unsafe_allow_html=True)

    with tab2:
        if "banana_variety" in df.columns and "quantity_tonnes" in df.columns:
            agg = df.groupby("banana_variety")["quantity_tonnes"].sum().sort_values(ascending=False).reset_index()
            fig = px.bar(agg, x="banana_variety", y="quantity_tonnes",
                         color="quantity_tonnes", color_continuous_scale=["#4A148C","#CE93D8"],
                         title="Total Volume Traded by Variety (tonnes)")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        if "quality_grade" in df.columns and "negotiated_price" in df.columns:
            fig = px.box(df, x="quality_grade", y="negotiated_price", color="quality_grade",
                         color_discrete_sequence=["#00E676","#F9A825","#FF9800","#FF5252"],
                         title="Price Distribution by Quality Grade")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.caption("📋 Sample preview — 10 records only")
        cols = ["buyer_type","banana_variety","quality_grade","quantity_tonnes","negotiated_price","buyer_rating"]
        preview_cols = [c for c in cols if c in df.columns]
        st.dataframe(df[preview_cols].head(10), use_container_width=True)
