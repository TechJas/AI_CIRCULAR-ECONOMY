"""
farmer_module.py — Farmer Income Prediction + Intelligence Dashboard.
Shows insights, analytics, and predictions — NOT raw data dumps.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from app.services.predictor import predict
from app.services.insight_engine import farmer_income_insight
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import (
    TABLE_FARMERS, DISTRICTS, BANANA_VARIETIES, IRRIGATION_TYPES,
    FERTILIZER_USAGE, EDUCATION_LEVELS, YES_NO, USAGE_FREQUENCY,
    LOAN_STATUS, GENDER_OPTIONS,
)
from app.utils.helpers import (
    kpi_card_html, section_header, format_currency,
    insight_card_html, empty_state,
)


def _derive_insights(df: pd.DataFrame) -> list:
    """Generate AI insight strings from farmer data."""
    insights = []
    if df.empty:
        return insights

    if "irrigation_type" in df.columns and "annual_income" in df.columns:
        irr_income = df.groupby("irrigation_type")["annual_income"].mean()
        if not irr_income.empty:
            best_irr = irr_income.idxmax()
            worst_irr = irr_income.idxmin()
            pct_diff = ((irr_income.max() - irr_income.min()) / irr_income.min() * 100)
            insights.append(f"💧 {best_irr} farmers earn {pct_diff:.0f}% more than {worst_irr} farmers on average.")

    if "smartphone_access" in df.columns and "annual_income" in df.columns:
        grp = df.groupby("smartphone_access")["annual_income"].mean()
        if "Yes" in grp and "No" in grp and grp["No"] > 0:
            uplift = (grp["Yes"] - grp["No"]) / grp["No"] * 100
            insights.append(f"📱 Smartphone access correlates with {uplift:.0f}% higher average income.")

    if "organic_farming" in df.columns and "annual_income" in df.columns:
        grp = df.groupby("organic_farming")["annual_income"].mean()
        if "Yes" in grp and "No" in grp:
            diff = grp["Yes"] - grp["No"]
            direction = "higher" if diff > 0 else "lower"
            insights.append(f"🌿 Organic farmers earn {format_currency(abs(diff))} {direction} income on average.")

    if "district" in df.columns and "annual_income" in df.columns:
        dist_grp = df.groupby("district")["annual_income"].mean()
        if not dist_grp.empty:
            top_d = dist_grp.idxmax()
            top_v = dist_grp.max()
            insights.append(f"🏆 Top performing district: {top_d} with avg income {format_currency(top_v)}.")

    if "education_level" in df.columns and "annual_income" in df.columns:
        edu_income = df.groupby("education_level")["annual_income"].mean()
        if len(edu_income) > 1:
            best_edu = edu_income.idxmax()
            insights.append(f"🎓 {best_edu} farmers show the highest average income.")

    if "farm_size_hectare" in df.columns and "annual_income" in df.columns:
        corr = df["farm_size_hectare"].corr(df["annual_income"])
        direction = "positively" if corr > 0 else "negatively"
        insights.append(f"🌾 Farm size is {direction} correlated with income (r = {corr:.2f}).")

    return insights


def render():
    st.markdown(section_header(
        "👨‍🌾 Farmer Income Predictor",
        "Predict annual income · Understand district patterns · Drive farm-level intelligence"
    ), unsafe_allow_html=True)

    client     = get_supabase_client()
    raw_data   = fetch_table_data(client, TABLE_FARMERS) if client else []
    df         = pd.DataFrame(raw_data) if raw_data else pd.DataFrame()

    # ── KPI Row ──────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    avg_income  = df["annual_income"].mean()          if not df.empty and "annual_income"   in df.columns else 0
    total       = len(df)
    avg_farm    = df["farm_size_hectare"].mean()      if not df.empty and "farm_size_hectare" in df.columns else 0
    organic_pct = (df["organic_farming"].str.lower().str.strip().eq("yes").sum() / max(total,1) * 100) if not df.empty and "organic_farming" in df.columns else 0
    with c1: st.markdown(kpi_card_html("Avg Income",    format_currency(avg_income), "💰"), unsafe_allow_html=True)
    with c2: st.markdown(kpi_card_html("Total Farmers", f"{total:,}",                "👥"), unsafe_allow_html=True)
    with c3: st.markdown(kpi_card_html("Avg Farm Size", f"{avg_farm:.1f} ha",        "🌱"), unsafe_allow_html=True)
    with c4: st.markdown(kpi_card_html("Organic %",     f"{organic_pct:.0f}%",       "🌿"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Prediction Form ──────────────────────────────────────────
    st.markdown("### 🔮 Predict Farmer Income")
    with st.form("farmer_pred_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            district    = st.selectbox("District", DISTRICTS, key="f_dist")
            gender      = st.selectbox("Gender", GENDER_OPTIONS, key="f_gen")
            age         = st.slider("Age", 18, 80, 35, key="f_age")
            farming_exp = st.slider("Farming Experience (yrs)", 0, 50, 10, key="f_exp")
        with c2:
            farm_size  = st.number_input("Farm Size (hectare)", 0.1, 100.0, 2.0, step=0.5, key="f_size")
            irrigation = st.selectbox("Irrigation Type", IRRIGATION_TYPES, key="f_irr")
            fertilizer = st.selectbox("Fertilizer Usage", FERTILIZER_USAGE, key="f_fert")
            variety    = st.selectbox("Preferred Banana Variety", BANANA_VARIETIES, key="f_var")
        with c3:
            education  = st.selectbox("Education Level", EDUCATION_LEVELS, key="f_edu")
            smartphone = st.selectbox("Smartphone Access", YES_NO, key="f_smart")
            mkt_freq   = st.selectbox("Marketplace Usage Frequency", USAGE_FREQUENCY, key="f_freq")
            organic    = st.selectbox("Organic Farming", YES_NO, key="f_org")
        submitted = st.form_submit_button("🔮 Predict Income", use_container_width=True)

    if submitted:
        raw = {
            "district": district, "age": age, "gender": gender,
            "farming_experience_years": farming_exp, "farm_size_hectare": farm_size,
            "irrigation_type": irrigation, "fertilizer_usage": fertilizer,
            "smartphone_access": smartphone, "marketplace_usage_frequency": mkt_freq,
            "preferred_banana_variety": variety, "education_level": education,
            "organic_farming": organic,
        }
        with st.spinner("Running prediction..."):
            result = predict("farmer_income", raw)

        if result["success"]:
            predicted = result["prediction"]
            avg = avg_income if avg_income > 0 else None
            insights_data = farmer_income_insight(predicted, avg)
            st.markdown("---")
            r1, r2 = st.columns([1, 2])
            with r1:
                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#2E7D32,#1B5E20);border-radius:16px;padding:32px;text-align:center;">
                    <p style="color:#B0BEC5;margin:0;font-size:.85rem;text-transform:uppercase;">Predicted Income</p>
                    <h1 style="color:#F9A825;margin:8px 0;font-size:2.5rem;">{format_currency(predicted)}</h1>
                    <p style="color:#fff;margin:0;">per year</p>
                </div>""", unsafe_allow_html=True)
            with r2:
                st.markdown(f"#### 💡 {insights_data['headline']}")
                for d in insights_data["details"]: st.markdown(d)
                st.info(f"**Recommendation:** {insights_data['recommendation']}")
        else:
            st.error(f"Prediction failed: {result['error']}")

    # ── Intelligence Dashboard ───────────────────────────────────
    st.markdown("---")
    st.markdown("### 🧠 Farmer Intelligence Dashboard")

    if df.empty:
        st.markdown(empty_state("Connect Supabase to see intelligence analytics."), unsafe_allow_html=True)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Income Analysis", "🌱 Farm Patterns", "🏆 District Rankings", "🔍 Sample Preview"])

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            if "annual_income" in df.columns:
                fig = px.histogram(df, x="annual_income", nbins=25,
                                   color_discrete_sequence=["#4CAF50"],
                                   title="Income Distribution")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                  font_color="#FFF", xaxis_title="Annual Income (₹)", yaxis_title="Farmers")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "irrigation_type" in df.columns and "annual_income" in df.columns:
                irr_avg = df.groupby("irrigation_type")["annual_income"].mean().reset_index()
                fig = px.bar(irr_avg, x="irrigation_type", y="annual_income",
                             color="annual_income", color_continuous_scale=["#1B5E20","#F9A825"],
                             title="Avg Income by Irrigation Type")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            if "education_level" in df.columns and "annual_income" in df.columns:
                edu_avg = df.groupby("education_level")["annual_income"].mean().sort_values(ascending=True).reset_index()
                fig = px.bar(edu_avg, x="annual_income", y="education_level", orientation="h",
                             color="annual_income", color_continuous_scale=["#2E7D32","#F9A825"],
                             title="Income by Education Level")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "preferred_banana_variety" in df.columns:
                var_counts = df["preferred_banana_variety"].value_counts().reset_index()
                var_counts.columns = ["variety", "count"]
                fig = px.pie(var_counts, values="count", names="variety",
                             title="Variety Preference Distribution",
                             color_discrete_sequence=px.colors.qualitative.Set2)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)

    with tab3:
        if "district" in df.columns and "annual_income" in df.columns:
            dist_stats = df.groupby("district").agg(
                avg_income=("annual_income", "mean"),
                farmer_count=("annual_income", "count"),
                avg_farm_size=("farm_size_hectare", "mean") if "farm_size_hectare" in df.columns else ("annual_income", "count"),
            ).sort_values("avg_income", ascending=False).reset_index()

            fig = px.bar(dist_stats, x="district", y="avg_income",
                         color="avg_income", color_continuous_scale=["#1B5E20","#F9A825"],
                         text="farmer_count",
                         title="District Rankings — Avg Income (number = farmer count)")
            fig.update_traces(texttemplate="%{text} farmers", textposition="outside")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                              font_color="#FFF", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        # AI Insights panel
        insights = _derive_insights(df)
        if insights:
            st.markdown(insight_card_html(insights), unsafe_allow_html=True)

    with tab4:
        st.caption("📋 Sample preview — 10 records only")
        cols_to_show = ["district", "age", "farm_size_hectare", "irrigation_type", "annual_income", "organic_farming"]
        preview_cols = [c for c in cols_to_show if c in df.columns]
        st.dataframe(df[preview_cols].head(10), use_container_width=True)
