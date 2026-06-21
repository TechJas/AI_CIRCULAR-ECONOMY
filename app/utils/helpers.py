"""
helpers.py — Utility functions for formatting, validation, and display.
"""
import pandas as pd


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
