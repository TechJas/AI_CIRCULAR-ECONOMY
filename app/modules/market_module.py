"""
market_module.py — Market Price Intelligence Dashboard.
Shows price trends, variety analysis, seasonal patterns — NOT raw tables.
"""
import datetime
import streamlit as st
import pandas as pd
import plotly.express as px
from app.services.predictor import predict
from app.services.insight_engine import market_price_insight
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import TABLE_AGRI_MARKET
from app.utils.helpers import kpi_card_html, section_header, format_currency, insight_card_html, empty_state

MONTHS = ["January","February","March","April","May","June",
          "July","August","September","October","November","December"]


def _market_insights(df: pd.DataFrame) -> list:
    insights = []
    if df.empty: return insights
    if "banana_variety" in df.columns and "modal_price" in df.columns:
        var_grp = df.groupby("banana_variety")["modal_price"].mean()
        if not var_grp.empty:
            best = var_grp.idxmax()
            val  = var_grp.max()
            insights.append(f"🏆 {best} commands the highest avg price at {format_currency(val)}/quintal.")
    if "season" in df.columns and "modal_price" in df.columns:
        sea_grp = df.groupby("season")["modal_price"].mean()
        if not sea_grp.empty:
            best_s = sea_grp.idxmax()
            insights.append(f"📅 {best_s} season shows peak pricing — plan harvest timing accordingly.")
    if "demand_index" in df.columns and "modal_price" in df.columns:
        corr = df["demand_index"].corr(df["modal_price"])
        insights.append(f"📊 Demand index is {'strongly' if abs(corr)>0.6 else 'moderately'} correlated with price (r={corr:.2f}).")
    if "district" in df.columns and "modal_price" in df.columns:
        dist_grp = df.groupby("district")["modal_price"].mean()
        if not dist_grp.empty:
            top_d = dist_grp.idxmax()
            insights.append(f"📍 {top_d} district consistently fetches the highest market prices.")
    if "festival_season" in df.columns and "modal_price" in df.columns:
        grp = df.groupby("festival_season")["modal_price"].mean()
        if "Yes" in grp and "No" in grp:
            uplift = (grp["Yes"] - grp["No"]) / grp["No"] * 100
            insights.append(f"🎉 Festival seasons drive prices {uplift:.0f}% higher than non-festival periods.")
    return insights


def render():
    st.markdown(section_header(
        "📈 Market Price Intelligence",
        "Forecast banana prices · Analyse seasonal trends · Identify high-value markets"
    ), unsafe_allow_html=True)

    client    = get_supabase_client()
    raw_data  = fetch_table_data(client, TABLE_AGRI_MARKET) if client else []
    df        = pd.DataFrame(raw_data) if raw_data else pd.DataFrame()

    c1, c2, c3, c4 = st.columns(4)
    avg_p   = df["modal_price"].mean()       if not df.empty and "modal_price"       in df.columns else 0
    max_p   = df["modal_price"].max()        if not df.empty and "modal_price"       in df.columns else 0
    avg_arr = df["arrivals_tonnes"].mean()   if not df.empty and "arrivals_tonnes"   in df.columns else 0
    avg_di  = df["demand_index"].mean()      if not df.empty and "demand_index"      in df.columns else 0
    with c1: st.markdown(kpi_card_html("Avg Price",    format_currency(avg_p),  "💹"), unsafe_allow_html=True)
    with c2: st.markdown(kpi_card_html("Peak Price",   format_currency(max_p),  "🔝"), unsafe_allow_html=True)
    with c3: st.markdown(kpi_card_html("Avg Arrivals", f"{avg_arr:.0f} T",      "🚛"), unsafe_allow_html=True)
    with c4: st.markdown(kpi_card_html("Demand Index", f"{avg_di:.1f}",         "📊"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Prediction Form ──────────────────────────────────────────
    st.markdown("### 🔮 Predict Market Price")
    with st.form("market_pred_form"):
        c1, c2 = st.columns(2)
        with c1:
            month       = st.selectbox("Month", MONTHS, index=datetime.date.today().month - 1, key="mk_month")
            year        = st.number_input("Year", 2020, 2030, datetime.date.today().year, step=1, key="mk_year")
            arrivals    = st.number_input("Arrivals (tonnes)", 0.0, 10000.0, 100.0, step=10.0, key="mk_arr")
            rainfall    = st.number_input("Rainfall (mm)", 0.0, 500.0, 50.0, step=5.0, key="mk_rain")
        with c2:
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 30.0, step=0.5, key="mk_temp")
            humidity    = st.slider("Humidity (%)", 20.0, 100.0, 65.0, step=1.0, key="mk_hum")
            demand_idx  = st.slider("Demand Index (0–100)", 0.0, 100.0, 50.0, step=1.0, key="mk_dem")
        submitted = st.form_submit_button("📈 Predict Price", use_container_width=True)

    if submitted:
        raw = {"month": MONTHS.index(month)+1, "year": year, "arrivals_tonnes": arrivals,
               "rainfall_mm": rainfall, "temperature_celsius": temperature,
               "humidity_percent": humidity, "demand_index": demand_idx}
        with st.spinner("Analysing market conditions..."):
            result = predict("market_price", raw)
        if result["success"]:
            predicted = result["prediction"]
            insights_data = market_price_insight(predicted)
            st.markdown("---")
            r1, r2 = st.columns([1, 2])
            with r1:
                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#F9A825,#FF8F00);border-radius:16px;padding:32px;text-align:center;">
                    <p style="color:rgba(0,0,0,.6);margin:0;font-size:.85rem;text-transform:uppercase;">Predicted Modal Price</p>
                    <h1 style="color:#0F1117;margin:8px 0;font-size:2.5rem;">{format_currency(predicted)}</h1>
                    <p style="color:rgba(0,0,0,.7);margin:0;">per quintal</p>
                </div>""", unsafe_allow_html=True)
            with r2:
                st.markdown(f"#### 💡 {insights_data['headline']}")
                for d in insights_data["details"]: st.markdown(d)
                st.info(f"**Recommendation:** {insights_data['recommendation']}")
        else:
            st.error(f"Prediction failed: {result['error']}")

    # ── Intelligence Dashboard ───────────────────────────────────
    st.markdown("---")
    st.markdown("### 🧠 Market Intelligence Dashboard")
    if df.empty:
        st.markdown(empty_state("Connect Supabase to see market analytics."), unsafe_allow_html=True)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["📈 Price Trends", "🍌 Variety Analysis", "🗺️ District Pricing", "🔍 Sample Preview"])

    with tab1:
        if "date" in df.columns and "modal_price" in df.columns:
            df_s = df.sort_values("date")
            fig  = px.line(df_s, x="date", y="modal_price",
                           color="banana_variety" if "banana_variety" in df.columns else None,
                           title="Modal Price Trends Over Time",
                           color_discrete_sequence=px.colors.qualitative.Set2)
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)
        # AI Insights
        insights = _market_insights(df)
        if insights:
            st.markdown(insight_card_html(insights), unsafe_allow_html=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            if "banana_variety" in df.columns and "modal_price" in df.columns:
                var_avg = df.groupby("banana_variety")["modal_price"].mean().sort_values(ascending=False).reset_index()
                fig = px.bar(var_avg, x="banana_variety", y="modal_price",
                             color="modal_price", color_continuous_scale=["#2E7D32","#F9A825"],
                             title="Avg Price by Variety")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "season" in df.columns and "modal_price" in df.columns:
                sea_avg = df.groupby("season")["modal_price"].mean().reset_index()
                fig = px.bar(sea_avg, x="season", y="modal_price",
                             color="modal_price", color_continuous_scale=["#1565C0","#F9A825"],
                             title="Avg Price by Season")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)

    with tab3:
        if "district" in df.columns and "modal_price" in df.columns:
            agg = df.groupby("district")["modal_price"].agg(["mean","min","max"]).reset_index()
            agg.columns = ["district","avg_price","min_price","max_price"]
            fig = px.bar(agg, x="district", y="avg_price",
                         error_y=agg["max_price"]-agg["avg_price"],
                         color="avg_price", color_continuous_scale=["#2E7D32","#F9A825"],
                         title="Price Range by District (bar = avg, line = range)")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.caption("📋 Sample preview — 10 records only")
        cols = ["date","district","banana_variety","season","modal_price","demand_index","arrivals_tonnes"]
        preview_cols = [c for c in cols if c in df.columns]
        st.dataframe(df[preview_cols].head(10), use_container_width=True)
