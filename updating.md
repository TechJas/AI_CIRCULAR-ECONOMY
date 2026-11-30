# Update Notes

Changes implemented for the **AI Circular Economy - Banana Agricultural Intelligence Platform**.

Scope covered:

- Image 1 / Image 4: **Logistics -> Predict Spoilage Risk** (auto-calculated `Distance (km)`)
- Image 3: **Home** KPI card (`Waste Profit` percentage fix)

---

## 1. Logistics - Auto-calculated Distance (km)

### Problem

The `Distance (km)` number input always started at a fixed `150.00` and did not react to the
`Source District` / `Destination Market` selections.

### Solution

Distance is now derived from the selected route through `estimate_route_distance_km()` and bound to
`st.session_state["l_dis"]`. Changing either dropdown recalculates the value on the next rerun, so
no manual page reload is required.

Logic lives in:

- `app/utils/helpers.py` -> `estimate_route_distance_km(source, destination)` plus the route data
  (`LOCATION_COORDS`, `ROUTE_DISTANCE_OVERRIDES`, `ROAD_DISTANCE_FACTOR`) embedded as a safe fallback
- `app/utils/constants.py` -> optional central copies of the same route data (preferred when present)
- `app/modules/logistics_module.py` -> widget state + `on_change` callback

Resolution order:

1. Exact route override from `ROUTE_DISTANCE_OVERRIDES` (e.g. `Cuddalore -> Chennai = 186 km`).
2. Reverse route override.
3. Haversine great-circle distance from `LOCATION_COORDS` multiplied by `ROAD_DISTANCE_FACTOR` (1.15).
4. Fallback `150.0` if coordinates are unknown.

### Key implementation

```python
# app/modules/logistics_module.py
def _refresh_logistics_distance():
    source = st.session_state.get("l_src", SOURCE_DISTRICTS[0])
    destination = st.session_state.get("l_dst", DEST_MARKETS[0])
    st.session_state["l_dis"] = estimate_route_distance_km(source, destination)
    st.session_state["l_auto_route"] = (source, destination)

st.session_state.setdefault("l_src", SOURCE_DISTRICTS[0])
st.session_state.setdefault("l_dst", DEST_MARKETS[0])
current_route = (st.session_state["l_src"], st.session_state["l_dst"])
if (st.session_state.get("l_auto_route") != current_route
        or "l_dis" not in st.session_state):
    st.session_state["l_dis"] = estimate_route_distance_km(*current_route)
    st.session_state["l_auto_route"] = current_route

source_dist = st.selectbox("Source District", SOURCE_DISTRICTS, key="l_src", on_change=_refresh_logistics_distance)
dest_market = st.selectbox("Destination Market", DEST_MARKETS, key="l_dst", on_change=_refresh_logistics_distance)
distance = st.number_input("Distance (km)", 1.0, 2000.0, key="l_dis", step=10.0, format="%.2f")
```

### Behaviour

- **Auto-fill:** selecting `Cuddalore` + `Chennai` populates `186.00 km`.
- **Dynamic update:** changing either dropdown immediately refreshes the number input.
- **Manual override:** the field remains editable with the `-` / `+` step controls.
- **Reset rule:** a manual value is preserved until the source or destination changes; a route change
  resets it to the auto-calculated distance.
- **Downstream compatibility:** the resolved `distance` value is passed unchanged into the prediction
  payload (`distance_km`), so derived features (cost per km, efficiency scores) are computed from the
  auto-populated value when **Analyse Spoilage Risk** is clicked.

---

## 2. Home - Waste Profit KPI percentage fix

### Problem

The `Waste Profit` card displayed `137457.2%`.

Root cause: the `profit_margin` column in the waste dataset is an **absolute rupee profit**
(`revenue - cost`), not a percentage. Its mean (~`137457`) was passed straight into the percentage
formatter, producing an out-of-range value.

### Solution

Added `compute_waste_profit_margin()` in `app/utils/helpers.py` which derives a true margin and clamps
it to `0-100`:

```text
profit_margin_% = ((revenue - cost) / revenue) * 100
```

Where `revenue = resale_value` (falls back to `profit_margin + processing_cost`), the result is
clamped with `clip(0, 100)`, averaged, and formatted to one decimal place.

### Key implementation

```python
# app/utils/helpers.py
def compute_waste_profit_margin(df):
    ...  # derives percentage from resale_value / processing_cost, clamped 0-100
```

```python
# app/app.py
with col4:
    waste_margin = compute_waste_profit_margin(df_waste)
    st.markdown(kpi_card_html("Waste Profit", format_percentage(waste_margin), "♻️"), unsafe_allow_html=True)
```

### Result

- Before: `Waste Profit 137457.2%`
- After: `Waste Profit 90.2%`

The existing dark card layout, green recycle icon, label, and styling are unchanged.

---

## 3. Deployment hotfix - ImportError on Streamlit Cloud

After the first deploy the app failed to start with:

```text
File "/mount/src/ai_circular-economy/app/app.py", line 18, in <module>
    from app.utils.helpers import (
ImportError: cannot import name 'LOCATION_COORDS' from 'app.utils.constants'
```

Cause: the running container had the new `helpers.py` but a stale `constants.py` that did not
define `LOCATION_COORDS` / `ROUTE_DISTANCE_OVERRIDES` / `ROAD_DISTANCE_FACTOR`.

Fix: `helpers.py` no longer imports those names directly. The route data is embedded in
`helpers.py` as a fallback and is only overridden from `constants.py` when those names exist. This
makes the module self-contained, so the app boots even when `constants.py` has not been refreshed,
and auto-distance keeps working.

Verified against the stale-`constants.py` scenario:

```text
IMPORT OK; dist Cuddalore->Chennai = 186.0
```

---

## Files Changed

| File | Change |
| --- | --- |
| `app/modules/logistics_module.py` | Distance auto-calculation + session-state binding + reset guard |
| `app/utils/helpers.py` | Self-contained route data (fallback) + `estimate_route_distance_km()` + `compute_waste_profit_margin()` |
| `app/utils/constants.py` | Optional central copies of coordinates, route overrides, road-distance factor |
| `app/app.py` | Home `Waste Profit` card now uses the clamped percentage helper |

---

## Verification

Verified with Streamlit `AppTest` (Streamlit 1.66.0):

Home KPIs:

```text
Active Farmers  => 790
Avg Market Price => 2.9K
Avg Spoilage    => 5.8%
Waste Profit    => 90.2%
```

Logistics distance:

```text
initial Cuddalore -> Chennai          = 186.0
change source to Vellore              = 137.0
change destination to Madurai         = 402.0
manual override to 222.0              = 222.0 (preserved)
change vehicle type (route unchanged) = 222.0 (preserved)
```

No runtime exceptions.

---

## How to run

```bash
streamlit run app/app.py
```

Deploy the updated files to `https://aicircular-economy-2026.streamlit.app/` via your usual
Streamlit Community Cloud Git workflow.
