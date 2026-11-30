"""
constants.py — Central configuration for the AI Circular Economy Platform.
All values here are derived from actual model feature_names_in_ inspection.
"""
import os

# ─── Supabase Table Names ────────────────────────────────────────
TABLE_FARMERS      = "farmers"
TABLE_AGRI_MARKET  = "agri_market"
TABLE_LOGISTICS    = "logistics"
TABLE_MARKETPLACE  = "marketplace_transactions"
TABLE_WASTE        = "waste_utilization"

# ─── ML Model File Paths ─────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATHS = {
    "farmer_income": os.path.join(MODELS_DIR, "farmer_income_model.pkl"),
    "market_price":  os.path.join(MODELS_DIR, "banana_price_market_model.pkl"),
    "marketplace":   os.path.join(MODELS_DIR, "marketplace_transaction_model.pkl"),
    "logistics":     os.path.join(MODELS_DIR, "logistics_spoilage_model.pkl"),
    "waste_profit":  os.path.join(MODELS_DIR, "banana_waste_profit_model.pkl"),
}

# ─── ACTUAL Model Features (read from model.feature_names_in_) ───
# farmer_income: LinearRegression, 46 OHE features
FARMER_FEATURES = [
    'age', 'farming_experience_years', 'farm_size_hectare',
    'district_Cuddalore', 'district_Dindigul', 'district_Erode',
    'district_Kanchipuram', 'district_Karur', 'district_Madurai',
    'district_Namakkal', 'district_Salem', 'district_Thanjavur',
    'district_Thoothukudi', 'district_Tirunelveli', 'district_Trichy',
    'district_Unknown', 'district_Vellore', 'district_Villupuram',
    'gender_Male',
    'irrigation_type_Canal Irrigation', 'irrigation_type_Drip Irrigation',
    'irrigation_type_Rain-fed', 'irrigation_type_Sprinkler Irrigation',
    'irrigation_type_Unknown',
    'fertilizer_usage_low', 'fertilizer_usage_moderate', 'fertilizer_usage_unknown',
    'smartphone_access_Yes',
    'marketplace_usage_frequency_Monthly', 'marketplace_usage_frequency_Never',
    'marketplace_usage_frequency_Rarely', 'marketplace_usage_frequency_Unknown',
    'marketplace_usage_frequency_Weekly',
    'preferred_banana_variety_Nendran', 'preferred_banana_variety_Poovan',
    'preferred_banana_variety_Rasthali', 'preferred_banana_variety_Red Banana',
    'preferred_banana_variety_Robusta', 'preferred_banana_variety_Unknown',
    'education_level_Higher Secondary', 'education_level_No Formal Education',
    'education_level_Primary School', 'education_level_Secondary School',
    'education_level_Undergraduate', 'education_level_Unknown',
    'organic_farming_Yes',
]

# market_price & marketplace: RandomForest, 7 numeric features
MARKET_FEATURES = [
    'month', 'year', 'arrivals_tonnes',
    'rainfall_mm', 'temperature_celsius', 'humidity_percent', 'demand_index',
]

# logistics: RandomForest, 13 features (mix of numeric + encoded categoricals)
LOGISTICS_FEATURES = [
    'distance_km', 'avg_transport_cost', 'avg_delivery_time_hours',
    'fuel_price', 'road_condition_score', 'transport_frequency_weekly',
    'cost_per_km', 'delivery_efficiency', 'transport_quality_score',
    'seasonal_delay_risk_score',
    'vehicle_type_encoded', 'destination_market_encoded', 'source_district_encoded',
]

# waste_profit: RandomForest, 14 features (mostly computed)
WASTE_FEATURES = [
    'waste_quantity_kg', 'fiber_output_kg', 'compost_output_kg', 'paper_output_kg',
    'processing_cost', 'carbon_reduction_score', 'processing_time_hours',
    'fiber_efficiency', 'compost_efficiency', 'paper_efficiency',
    'total_output_kg', 'carbon_efficiency', 'cost_per_kg', 'processing_efficiency',
]

MODEL_FEATURES = {
    "farmer_income": FARMER_FEATURES,
    "market_price":  MARKET_FEATURES,
    "marketplace":   MARKET_FEATURES,   # same model architecture
    "logistics":     LOGISTICS_FEATURES,
    "waste_profit":  WASTE_FEATURES,
}

MODEL_TARGETS = {
    "farmer_income": "annual_income",
    "market_price":  "modal_price",
    "marketplace":   "negotiated_price",
    "logistics":     "spoilage_percent",
    "waste_profit":  "profit_margin",
}

# ─── Encoding Maps (match training LabelEncoder order) ──────────
VEHICLE_TYPE_ENCODE = {
    "Lorry": 0, "Mini Truck": 1, "Tempo": 2, "Truck": 3, "Van": 4,
}
SOURCE_DISTRICT_ENCODE = {
    "Cuddalore": 0, "Dindigul": 1, "Erode": 2, "Kanchipuram": 3,
    "Karur": 4, "Madurai": 5, "Namakkal": 6, "Salem": 7,
    "Thanjavur": 8, "Thoothukudi": 9, "Tirunelveli": 10,
    "Trichy": 11, "Vellore": 12, "Villupuram": 13,
}
DEST_MARKET_ENCODE = {
    "Chennai": 0, "Coimbatore": 1, "Dindigul": 2, "Erode": 3,
    "Madurai": 4, "Namakkal": 5, "Salem": 6, "Thanjavur": 7,
    "Tirunelveli": 8, "Trichy": 9,
}

# ─── UI Design Tokens ───────────────────────────────────────────
COLORS = {
    "primary":      "#2E7D32",
    "primary_light":"#4CAF50",
    "accent":       "#F9A825",
    "accent_light": "#FFD54F",
    "background":   "#0F1117",
    "surface":      "#1E2130",
    "surface_light":"#2A2D3E",
    "text_primary": "#FFFFFF",
    "text_secondary":"#B0BEC5",
    "success":      "#00E676",
    "warning":      "#FF9800",
    "danger":       "#FF5252",
    "info":         "#40C4FF",
}

# ─── Dropdown Options (matched to actual training data values) ───

# From farmer model OHE columns
DISTRICTS = [
    "Cuddalore", "Dindigul", "Erode", "Kanchipuram", "Karur",
    "Madurai", "Namakkal", "Salem", "Thanjavur", "Thoothukudi",
    "Tirunelveli", "Trichy", "Vellore", "Villupuram",
]

BANANA_VARIETIES = ["Nendran", "Poovan", "Rasthali", "Red Banana", "Robusta"]

IRRIGATION_TYPES = [
    "Drip Irrigation", "Canal Irrigation", "Sprinkler Irrigation", "Rain-fed",
]

# fertilizer_usage values in model: low, moderate (high = baseline)
FERTILIZER_USAGE = ["low", "moderate", "high"]

EDUCATION_LEVELS = [
    "Primary School", "Secondary School", "Higher Secondary",
    "Undergraduate", "No Formal Education",
]

USAGE_FREQUENCY = ["Daily", "Weekly", "Monthly", "Rarely", "Never"]

GENDER_OPTIONS  = ["Male", "Female"]
YES_NO          = ["Yes", "No"]
LOAN_STATUS     = ["Active", "Paid", "No Loan"]

# Market / Logistics dropdowns
VEHICLE_TYPES = ["Lorry", "Mini Truck", "Tempo", "Truck", "Van"]

SOURCE_DISTRICTS = list(SOURCE_DISTRICT_ENCODE.keys())
DEST_MARKETS     = list(DEST_MARKET_ENCODE.keys())

BUYER_TYPES    = ["Retailer", "Wholesaler", "Processor", "Exporter", "Direct Consumer"]
QUALITY_GRADES = ["A", "B", "C", "D"]
PRODUCT_TYPES  = ["Fresh Banana", "Banana Chips", "Banana Powder", "Banana Fiber", "Dried Banana"]
WASTE_TYPES    = ["Peel", "Stem", "Leaf", "Fiber", "Mixed"]
FESTIVAL_SEASONS = ["Yes", "No"]

MARKET_NAMES = [
    "Chennai", "Coimbatore", "Dindigul", "Erode",
    "Madurai", "Namakkal", "Salem", "Thanjavur", "Tirunelveli", "Trichy",
]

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

SEASONS = ["Summer", "Winter", "Monsoon", "Post-Monsoon"]
