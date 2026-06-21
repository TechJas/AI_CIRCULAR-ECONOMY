"""
insight_engine.py — Generate human-readable insights from predictions.
"""
from app.utils.helpers import format_currency, format_percentage, format_weight


def farmer_income_insight(predicted_income: float, avg_income: float = None) -> dict:
    """Generate insights for farmer income prediction."""
    insights = {
        "headline": f"Predicted Annual Income: {format_currency(predicted_income)}",
        "details": [],
        "recommendation": "",
    }

    if predicted_income > 300000:
        insights["details"].append("🟢 This income level is above the state average for banana farmers.")
        insights["recommendation"] = "Consider expanding cultivated area or diversifying banana varieties for even higher yields."
    elif predicted_income > 150000:
        insights["details"].append("🟡 This income is around the regional average.")
        insights["recommendation"] = "Switching to drip irrigation or organic farming could improve margins by 15-25%."
    else:
        insights["details"].append("🔴 This income is below the expected threshold.")
        insights["recommendation"] = "Consider government subsidy programs and marketplace platforms to access better prices."

    if avg_income and avg_income > 0:
        diff_pct = ((predicted_income - avg_income) / avg_income) * 100
        direction = "above" if diff_pct > 0 else "below"
        insights["details"].append(
            f"📊 This is {abs(diff_pct):.1f}% {direction} the dataset average of {format_currency(avg_income)}."
        )

    return insights


def market_price_insight(predicted_price: float, variety: str = "") -> dict:
    """Generate insights for market price prediction."""
    insights = {
        "headline": f"Predicted Modal Price: {format_currency(predicted_price)}/quintal",
        "details": [],
        "recommendation": "",
    }

    if predicted_price > 3000:
        insights["details"].append("🟢 Prices are in the premium range. Good time to sell.")
        insights["recommendation"] = f"Market conditions favor {variety or 'this variety'}. Consider selling within the next week."
    elif predicted_price > 1500:
        insights["details"].append("🟡 Prices are moderate. Standard market conditions.")
        insights["recommendation"] = "Monitor demand index — a spike above 70 typically indicates upcoming price increases."
    else:
        insights["details"].append("🔴 Prices are below average. Consider storage if possible.")
        insights["recommendation"] = "Hold stock if storage is available. Festival season typically drives prices up 20-30%."

    return insights


def logistics_insight(spoilage_pct: float) -> dict:
    """Generate insights for logistics spoilage prediction."""
    insights = {
        "headline": f"Predicted Spoilage: {format_percentage(spoilage_pct)}",
        "details": [],
        "recommendation": "",
    }

    if spoilage_pct < 5:
        insights["details"].append("🟢 LOW RISK — Excellent logistics performance expected.")
        insights["recommendation"] = "Current route and vehicle configuration is optimal."
    elif spoilage_pct < 15:
        insights["details"].append("🟡 MEDIUM RISK — Some spoilage is expected.")
        insights["recommendation"] = "Consider refrigerated transport or reducing delivery time. Each hour saved can reduce spoilage by 1-2%."
    else:
        insights["details"].append("🔴 HIGH RISK — Significant spoilage predicted.")
        insights["recommendation"] = "Urgent: Switch to refrigerated truck, shorten route distance, or ship during cooler hours (early morning)."

    estimated_loss = spoilage_pct * 50  # Rough ₹ loss per tonne
    insights["details"].append(f"💰 Estimated loss: ~{format_currency(estimated_loss)} per tonne shipped.")

    return insights


def waste_profit_insight(profit_rupees: float, waste_qty: float = 0) -> dict:
    """
    Generate insights for waste utilization prediction.
    NOTE: model predicts profit_margin as absolute rupee value, not percentage.
    """
    insights = {
        "headline": f"Predicted Profit: {format_currency(profit_rupees)}",
        "details": [],
        "recommendation": "",
    }

    if profit_rupees > 10000:
        insights["details"].append("🟢 HIGH PROFITABILITY — Excellent circular economy opportunity.")
        insights["recommendation"] = "Scale up processing volume. This waste-to-value pipeline is commercially viable at industrial scale."
    elif profit_rupees > 3000:
        insights["details"].append("🟡 MODERATE — Good profitability for small-scale processing.")
        insights["recommendation"] = "Optimise processing efficiency or negotiate better resale prices to improve returns."
    else:
        insights["details"].append("🔴 LOW — Limited profitability at current scale.")
        insights["recommendation"] = "Aggregate waste from multiple farms or switch to a higher-value waste type (Stem/Fiber) for better returns."

    if waste_qty > 0 and profit_rupees > 0:
        per_kg = profit_rupees / waste_qty
        insights["details"].append(f"♻️ Profit per kg of waste: ~{format_currency(per_kg)}")
        insights["details"].append(f"🌍 This converts {format_weight(waste_qty)} of waste into circular economy value.")

    return insights


def marketplace_insight(predicted_price: float) -> dict:
    """Generate insights for marketplace transaction prediction."""
    insights = {
        "headline": f"Predicted Negotiated Price: {format_currency(predicted_price)}/tonne",
        "details": [],
        "recommendation": "",
    }

    if predicted_price > 25000:
        insights["details"].append("🟢 Premium pricing expected. Strong buyer demand.")
        insights["recommendation"] = "List your produce now — market conditions are favorable for sellers."
    elif predicted_price > 15000:
        insights["details"].append("🟡 Standard pricing. Competitive market.")
        insights["recommendation"] = "Ensure quality grade A/B to command the best prices in this range."
    else:
        insights["details"].append("🔴 Below average pricing. Oversupply possible.")
        insights["recommendation"] = "Consider direct-to-consumer channels or value-added products (chips, powder) for better margins."

    return insights
