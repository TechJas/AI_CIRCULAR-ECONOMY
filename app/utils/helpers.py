"""
helpers.py — Utility functions for formatting, validation, and display.
"""
from math import asin, cos, radians, sin, sqrt

import pandas as pd

# Route-distance data is defined here as a safe fallback so this module is
# self-contained and never fails to import if `constants.py` is stale/partial.
LOCATION_COORDS = {
    "Cuddalore": (11.756433, 79.763464),
    "Dindigul": (10.365646, 77.969326),
    "Erode": (11.330648, 77.727652),
    "Kanchipuram": (12.836393, 79.705330),
    "Karur": (10.959604, 78.080780),
    "Madurai": (9.926115, 78.114098),
    "Namakkal": (11.2192, 78.1679),
    "Salem": (11.655198, 78.158177),
    "Thanjavur": (10.786027, 79.138150),
    "Thoothukudi": (8.805260, 78.145275),
    "Tirunelveli": (8.728427, 77.711293),
    "Trichy": (10.807114, 78.688094),
    "Vellore": (12.907175, 79.130970),
    "Villupuram": (11.9404, 79.4861),
    "Chennai": (13.083694, 80.270186),
    "Coimbatore": (11.001812, 76.962843),
}

ROUTE_DISTANCE_OVERRIDES = {
    ("Cuddalore", "Chennai"): 186.0,
    ("Kanchipuram", "Chennai"): 74.0,
    ("Villupuram", "Chennai"): 167.0,
    ("Vellore", "Chennai"): 137.0,
    ("Cuddalore", "Trichy"): 182.0,
    ("Thanjavur", "Chennai"): 340.0,
    ("Trichy", "Chennai"): 330.0,
    ("Madurai", "Chennai"): 465.0,
    ("Coimbatore", "Chennai"): 507.0,
    ("Salem", "Chennai"): 342.0,
    ("Tirunelveli", "Thoothukudi"): 55.0,
    ("Trichy", "Madurai"): 135.0,
}

ROAD_DISTANCE_FACTOR = 1.15

try:  # Prefer the central config when it is available.
    from app.utils.constants import (
        LOCATION_COORDS as _CONST_LOCATION_COORDS,
        ROAD_DISTANCE_FACTOR as _CONST_ROAD_DISTANCE_FACTOR,
        ROUTE_DISTANCE_OVERRIDES as _CONST_ROUTE_DISTANCE_OVERRIDES,
    )
except ImportError:
    pass
else:
    LOCATION_COORDS = _CONST_LOCATION_COORDS
    ROAD_DISTANCE_FACTOR = _CONST_ROAD_DISTANCE_FACTOR
    ROUTE_DISTANCE_OVERRIDES = _CONST_ROUTE_DISTANCE_OVERRIDES


def estimate_route_distance_km(source, destination):
    override = ROUTE_DISTANCE_OVERRIDES.get((source, destination))
    if override is None:
        override = ROUTE_DISTANCE_OVERRIDES.get((destination, source))
    if override is not None:
        return float(override)

    source_coords = LOCATION_COORDS.get(source)
    destination_coords = LOCATION_COORDS.get(destination)
    if source_coords is None or destination_coords is None:
        return 150.0

    lat1, lon1 = map(radians, source_coords)
    lat2, lon2 = map(radians, destination_coords)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    haversine = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    straight_km = 6371.0088 * 2 * asin(sqrt(haversine))
    road_km = straight_km * ROAD_DISTANCE_FACTOR
    return float(min(2000.0, max(1.0, round(road_km))))


def compute_waste_profit_margin(df):
    """Return the average waste profit margin as a 0-100 percentage.

    The ``profit_margin`` column in the waste dataset stores an *absolute*
    rupee profit (revenue - cost), not a percentage. This helper derives a
    true margin from revenue/cost when possible, falling back to profit and
    cost, and always clamps the result to the 0-100 range.
    """
    if df is None or df.empty:
        return 0.0

    def _numeric(column):
        if column not in df.columns:
            return None
        return pd.to_numeric(df[column], errors="coerce")

    resale = _numeric("resale_value")
    cost = _numeric("processing_cost")
    profit = _numeric("profit_margin")

    revenue = resale
    if revenue is None and profit is not None and cost is not None:
        revenue = profit + cost

    if revenue is not None and cost is not None:
        valid = revenue.notna() & cost.notna() & (revenue > 0)
        if valid.any():
            margins = ((revenue[valid] - cost[valid]) / revenue[valid]) * 100.0
            return float(margins.clip(lower=0.0, upper=100.0).mean())

    if profit is not None:
        margins = profit.dropna().clip(lower=0.0, upper=100.0)
        if not margins.empty:
            return float(margins.mean())

    return 0.0


def format_currency(value, symbol="₹"):
    """Format a number as Indian currency."""
    if value is None:
        return f"{symbol}0"
    if abs(value) >= 1_00_000:
        return f"{symbol}{value / 1_00_000:.2f}L"
    elif abs(value) >= 1_000:
        return f"{symbol}{value / 1_000:.1f}K"
    else:
        return f"{symbol}{value:,.0f}"


def format_percentage(value, decimals=1):
    """Format a number as percentage."""
    if value is None:
        return "0%"
    return f"{value:.{decimals}f}%"


def format_weight(value_kg):
    """Format weight in kg or tonnes."""
    if value_kg is None:
        return "0 kg"
    if abs(value_kg) >= 1000:
        return f"{value_kg / 1000:.2f} tonnes"
    return f"{value_kg:,.0f} kg"


def risk_badge(level):
    """Return colored HTML badge for risk levels."""
    colors = {
        "LOW": ("#00E676", "#0F1117"),
        "MEDIUM": ("#FF9800", "#0F1117"),
        "HIGH": ("#FF5252", "#FFFFFF"),
    }
    bg, fg = colors.get(level.upper(), ("#40C4FF", "#0F1117"))
    return f"""
    <span style="
        background: {bg};
        color: {fg};
        padding: 4px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        letter-spacing: 1px;
    ">{level.upper()}</span>
    """


def spoilage_to_risk(spoilage_pct):
    """Convert spoilage percentage to risk level."""
    if spoilage_pct is None:
        return "LOW"
    if spoilage_pct < 5:
        return "LOW"
    elif spoilage_pct < 15:
        return "MEDIUM"
    else:
        return "HIGH"


def kpi_card_html(title, value, icon, delta=None, delta_color="success"):
    """Generate a glassmorphism KPI card as HTML."""
    delta_html = ""
    if delta is not None:
        d_color = "#00E676" if delta_color == "success" else "#FF5252"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<p style="color:{d_color}; font-size:0.85rem; margin:0;">{arrow} {abs(delta):.1f}%</p>'

    return f"""
    <div style="
        background: rgba(30, 33, 48, 0.8);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    ">
        <div style="font-size: 2rem; margin-bottom: 8px;">{icon}</div>
        <p style="color: #B0BEC5; font-size: 0.8rem; margin: 0 0 4px 0; text-transform: uppercase; letter-spacing: 1.5px;">{title}</p>
        <h2 style="color: #FFFFFF; margin: 0; font-size: 1.8rem; font-weight: 700;">{value}</h2>
        {delta_html}
    </div>
    """


def section_header(title, subtitle=None):
    """Generate a styled section header."""
    sub = f'<p style="color:#B0BEC5; font-size:0.95rem; margin-top:4px;">{subtitle}</p>' if subtitle else ""
    return f"""
    <div style="margin-bottom: 24px;">
        <h2 style="
            color: #FFFFFF;
            font-size: 1.6rem;
            font-weight: 700;
            margin: 0;
            background: linear-gradient(135deg, #2E7D32, #F9A825);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        ">{title}</h2>
        {sub}
    </div>
    """


def dataframe_styler(df):
    """Return a styled DataFrame for display."""
    if df is None or df.empty:
        return df
    return df.style.set_properties(**{
        'background-color': '#1E2130',
        'color': '#FFFFFF',
        'border-color': '#2A2D3E',
        'font-size': '0.85rem',
    })


def empty_state(message="No data available", icon="📭"):
    """Display empty state message."""
    return f"""
    <div style="
        text-align: center;
        padding: 60px 20px;
        color: #B0BEC5;
    ">
        <div style="font-size: 3rem; margin-bottom: 12px;">{icon}</div>
        <p style="font-size: 1.1rem;">{message}</p>
    </div>
    """


def insight_card_html(insights: list) -> str:
    """
    Render a list of AI insight strings as styled cards.
    Each insight is a string, optionally starting with an emoji.
    """
    items = "".join(
        f'<div style="display:flex;align-items:flex-start;gap:12px;padding:12px 0;'
        f'border-bottom:1px solid rgba(255,255,255,0.06);">'
        f'<span style="font-size:1.2rem;min-width:28px;">{txt[:2]}</span>'
        f'<span style="color:#E0E0E0;font-size:0.92rem;line-height:1.5;">{txt[2:].strip()}</span>'
        f'</div>'
        for txt in insights
    )
    return f"""
    <div style="
        background:rgba(30,33,48,0.8);
        backdrop-filter:blur(12px);
        border:1px solid rgba(255,255,255,0.08);
        border-radius:16px;
        padding:20px 24px;
    ">
        <p style="color:#B0BEC5;font-size:0.75rem;text-transform:uppercase;letter-spacing:1.5px;margin:0 0 8px 0;">
            🧠 AI Insights
        </p>
        {items}
    </div>
    """


def stat_comparison_html(label: str, value: str, benchmark: str, better: bool = True) -> str:
    """Single-line stat with benchmark comparison."""
    arrow = "▲" if better else "▼"
    color = "#00E676" if better else "#FF5252"
    return f"""
    <div style="display:flex;justify-content:space-between;align-items:center;
                padding:10px 0;border-bottom:1px solid rgba(255,255,255,0.06);">
        <span style="color:#B0BEC5;font-size:0.9rem;">{label}</span>
        <span style="color:#FFF;font-weight:600;">{value}
            <span style="color:{color};font-size:0.8rem;margin-left:6px;">{arrow} vs {benchmark}</span>
        </span>
    </div>
    """
