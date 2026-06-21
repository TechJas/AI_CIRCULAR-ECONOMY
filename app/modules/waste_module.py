"""
waste_module.py — Waste-to-Value Intelligence Dashboard.
Shows circular economy analytics, output trends — NOT raw table dumps.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from app.services.predictor import predict
from app.services.insight_engine import waste_profit_insight
from app.services.supabase_client import get_supabase_client, fetch_table_data
from app.utils.constants import TABLE_WASTE, WASTE_TYPES
from app.utils.helpers import kpi_card_html, section_header, format_currency, insight_card_html, empty_state
from app.services.preprocessing_service import WASTE_RATIOS


def _waste_insights(df: pd.DataFrame) -> list:
    insights = []
    if df.empty:
        return insights
    if "waste_type" in df.columns and "profit_margin" in df.columns:
        wt_grp = df.groupby("waste_type")["profit_margin"].mean()
        if not wt_grp.empty:
            best_t = wt_grp.idxmax()
            insights.append(f"♻️ {best_t} waste generates the highest profit — prioritise collection.")
    if "carbon_reduction_score" in df.columns and "profit_margin" in df.columns:
        corr = df["carbon_reduction_score"].corr(df["profit_margin"])
        insights.append(f"🌍 Carbon reduction and profit are {'positively' if corr>0 else 'negatively'} correlated (r={corr:.2f}).")
    if "processing_cost" in df.columns and "profit_margin" in df.columns:
        corr2 = df["processing_cost"].corr(df["profit_margin"])
        insights.append(f"💸 Processing cost {'increases' if corr2>0 else 'reduces'} profit margin — optimise batch size.")
    if "waste_quality_grade" in df.columns and "profit_margin" in df.columns:
        wg_grp = df.groupby("waste_quality_grade")["profit_margin"].mean()
        if not wg_grp.empty:
            best_q = wg_grp.idxmax()
            insights.append(f"⭐ Grade {best_q} waste achieves the highest processing profitability.")
    if "fiber_output_kg" in df.columns and "compost_output_kg" in df.columns:
        total_f = df["fiber_output_kg"].sum()
        total_c = df["compost_output_kg"].sum()
        insights.append(f"📦 Platform has processed {total_f/1000:.1f}T fiber and {total_c/1000:.1f}T compost to date.")
    return insights


def render():
    st.markdown(section_header(
        "♻️ Waste-to-Value Intelligence",
        "Predict profit from waste processing · Track circular outputs · Measure sustainability impact"
    ), unsafe_allow_html=True)

    client   = get_supabase_client()
    raw_data = fetch_table_data(client, TABLE_WASTE) if client else []
    df       = pd.DataFrame(raw_data) if raw_data else pd.DataFrame()

    c1, c2, c3, c4 = st.columns(4)
    avg_m   = df["profit_margin"].mean()              if not df.empty and "profit_margin"           in df.columns else 0
    tot_wt  = df["waste_quantity_kg"].sum()           if not df.empty and "waste_quantity_kg"       in df.columns else 0
    avg_c   = df["carbon_reduction_score"].mean()     if not df.empty and "carbon_reduction_score"  in df.columns else 0
    tot_out = (df["fiber_output_kg"].sum() + df["compost_output_kg"].sum()) if not df.empty and "fiber_output_kg" in df.columns else 0
    with c1: st.markdown(kpi_card_html("Avg Profit",      format_currency(avg_m),    "📈"), unsafe_allow_html=True)
    with c2: st.markdown(kpi_card_html("Total Waste",     f"{tot_wt/1000:.1f} T",    "🗑️"), unsafe_allow_html=True)
    with c3: st.markdown(kpi_card_html("Carbon Score",    f"{avg_c:.1f}",            "🌍"), unsafe_allow_html=True)
    with c4: st.markdown(kpi_card_html("Total Output",    f"{tot_out/1000:.1f} T",   "♻️"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### 🔮 Predict Waste Profitability")
    st.info("ℹ️ Fiber, compost, and paper outputs are auto-estimated from waste type and quantity.")
    with st.form("waste_pred_form"):
        c1, c2 = st.columns(2)
        with c1:
            waste_type      = st.selectbox("Waste Type", WASTE_TYPES, key="w_type")
            waste_qty       = st.number_input("Waste Quantity (kg)", 1.0, 100000.0, 500.0, step=50.0, key="w_qty")
            processing_cost = st.number_input("Processing Cost (₹)", 0.0, 500000.0, 5000.0, step=500.0, key="w_cst")
        with c2:
            processing_time = st.number_input("Processing Time (hours)", 0.5, 100.0, 8.0, step=0.5, key="w_tim")
            carbon_score    = st.slider("Carbon Reduction Score", 0.0, 20.0, 5.0, step=0.5, key="w_carb")

        ratios      = WASTE_RATIOS.get(waste_type, WASTE_RATIOS["Mixed"])
        fiber_est   = waste_qty * ratios["fiber"]
        compost_est = waste_qty * ratios["compost"]
        paper_est   = waste_qty * ratios["paper"]
        st.markdown("**📦 Estimated Outputs (auto-computed):**")
        e1, e2, e3 = st.columns(3)
        e1.metric("Fiber Output",   f"{fiber_est:.0f} kg")
        e2.metric("Compost Output", f"{compost_est:.0f} kg")
        e3.metric("Paper Output",   f"{paper_est:.0f} kg")
        submitted = st.form_submit_button("♻️ Calculate Profitability", use_container_width=True)

    if submitted:
        raw = {
            "waste_type": waste_type, "waste_quantity_kg": waste_qty,
            "processing_cost": processing_cost, "processing_time_hours": processing_time,
            "carbon_reduction_score": carbon_score,
        }
        with st.spinner("Calculating circular economy value..."):
            result = predict("waste_profit", raw)
        if result["success"]:
            predicted = result["prediction"]
            ins = waste_profit_insight(predicted, waste_qty)
            st.markdown("---")
            r1, r2 = st.columns([1, 2])
            with r1:
                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#00BFA5,#00897B);border-radius:16px;padding:32px;text-align:center;">
                    <p style="color:rgba(255,255,255,.7);margin:0;font-size:.85rem;text-transform:uppercase;">Predicted Profit</p>
                    <h1 style="color:#FFF;margin:8px 0;font-size:2.5rem;">{format_currency(predicted)}</h1>
                    <p style="color:rgba(255,255,255,.7);margin:0;">circular economy value</p>
                </div>""", unsafe_allow_html=True)
            with r2:
                st.markdown(f"#### 💡 {ins['headline']}")
                for d in ins["details"]: st.markdown(d)
                st.info(f"**Recommendation:** {ins['recommendation']}")
        else:
            st.error(f"Prediction failed: {result['error']}")

    st.markdown("---")
    st.markdown("### 🧠 Circular Economy Intelligence")
    if df.empty:
        st.markdown(empty_state("Connect Supabase to see waste analytics."), unsafe_allow_html=True)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["🧪 Profitability Analysis", "🌿 Output Flows", "🌍 Carbon Impact", "🔍 Sample Preview"])

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            if "waste_type" in df.columns and "profit_margin" in df.columns:
                agg = df.groupby("waste_type")["profit_margin"].mean().sort_values(ascending=False).reset_index()
                fig = px.bar(agg, x="waste_type", y="profit_margin",
                             color="profit_margin", color_continuous_scale=["#00897B","#00E676"],
                             title="Avg Profit by Waste Type")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        with col_b:
            if "processing_cost" in df.columns and "profit_margin" in df.columns:
                fig = px.scatter(df, x="processing_cost", y="profit_margin",
                                 color="waste_type" if "waste_type" in df.columns else None,
                                 title="Processing Cost vs Profit Margin",
                                 color_discrete_sequence=px.colors.qualitative.Set2,
                                 opacity=0.75)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
        insights = _waste_insights(df)
        if insights:
            st.markdown(insight_card_html(insights), unsafe_allow_html=True)

    with tab2:
        out_cols = [c for c in ["fiber_output_kg","compost_output_kg","paper_output_kg"] if c in df.columns]
        if out_cols:
            sums = {c.replace("_output_kg","").title(): df[c].sum() for c in out_cols}
            fig  = px.pie(values=list(sums.values()), names=list(sums.keys()),
                          title="Total Circular Output Distribution",
                          color_discrete_sequence=["#00BFA5","#4CAF50","#F9A825"])
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        if "carbon_reduction_score" in df.columns and "waste_type" in df.columns:
            agg = df.groupby("waste_type")["carbon_reduction_score"].mean().sort_values(ascending=False).reset_index()
            fig = px.bar(agg, x="waste_type", y="carbon_reduction_score",
                         color="carbon_reduction_score", color_continuous_scale=["#1B5E20","#00E676"],
                         title="Avg Carbon Reduction Score by Waste Type")
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
            st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.caption("📋 Sample preview — 10 records only")
        cols = ["waste_type","waste_quantity_kg","processing_cost","profit_margin","carbon_reduction_score","fiber_output_kg"]
        preview_cols = [c for c in cols if c in df.columns]
        st.dataframe(df[preview_cols].head(10), use_container_width=True)
