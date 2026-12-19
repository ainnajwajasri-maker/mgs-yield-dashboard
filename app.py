
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Malaysia Government Securities Yield Dashboard",
    page_icon="📊",
    layout="wide"
)

# Title
st.title("Malaysia Government Securities (MGS) Yield Dashboard")
st.write("Introduction to Financial Mathematics – BSMS 2386")

# Load data
@st.cache_data
def load_data():
    df = pd.read_excel(
        "ASSIGNMENT II BSMS 2386.xlsx",
        sheet_name="FINAL DATA"
    )
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()

# Sidebar
st.sidebar.header("Dashboard Information")
st.sidebar.write("Data Source: Bank Negara Malaysia")
st.sidebar.write("Period: 1 December 2025 – 30 November 2026")

# Yield curve
st.header("1. MGS Yield Curve")

selected_tenures = ["3y", "5y", "7y", "10y"]
curve_data = df[
    (df["tenure"].isin(selected_tenures)) &
    (df["date"].isin([
        pd.Timestamp("2025-12-01"),
        pd.Timestamp("2026-11-30")
    ]))
].copy()

curve_data["Date"] = curve_data["date"].dt.strftime("%d %b %Y")

fig1 = px.line(
    curve_data,
    x="tenure",
    y="close",
    color="Date",
    markers=True,
    title="MGS Yield Curve: 1 December 2025 vs 30 November 2026",
    labels={
        "tenure": "Bond Tenure",
        "close": "Yield (% p.a.)"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# Time series
st.header("2. Yield Movement Over Time")

time_data = df[df["tenure"].isin(["3y", "10y"])].copy()

fig2 = px.line(
    time_data,
    x="date",
    y="close",
    color="tenure",
    title="3-Year and 10-Year MGS Yield Movement",
    labels={
        "date": "Date",
        "close": "Yield (% p.a.)",
        "tenure": "Bond Tenure"
    }
)

st.plotly_chart(fig2, use_container_width=True)

# Slope calculation
st.header("3. Yield Curve Slope")

def get_yield(date, tenure):
    result = df[
        (df["date"] == pd.Timestamp(date)) &
        (df["tenure"] == tenure)
    ]["close"]

    return float(result.iloc[0])

slope_2025 = (
    get_yield("2025-12-01", "10y") -
    get_yield("2025-12-01", "3y")
) * 100

slope_2026 = (
    get_yield("2026-11-30", "10y") -
    get_yield("2026-11-30", "3y")
) * 100

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Slope on 1 December 2025",
        f"{slope_2025:.0f} bps"
    )

with col2:
    st.metric(
        "Slope on 30 November 2026",
        f"{slope_2026:.0f} bps",
        delta=f"{slope_2026 - slope_2025:.0f} bps"
    )

st.caption(
    "Source: Bank Negara Malaysia. "
    "Yields are expressed as percentages per annum."
)

# Bond Price Calculation
st.header("4. Bond Price Calculation")

FACE_VALUE = 1_000_000
COUPON_RATE = 0.04
PAYMENTS_PER_YEAR = 2

def calculate_bond_price(face_value, coupon_rate, yield_rate, years):
    coupon_payment = face_value * coupon_rate / PAYMENTS_PER_YEAR
    periods = years * PAYMENTS_PER_YEAR
    half_year_yield = yield_rate / PAYMENTS_PER_YEAR

    price = sum(
        coupon_payment / (1 + half_year_yield) ** t
        for t in range(1, periods + 1)
    )

    price += face_value / (1 + half_year_yield) ** periods

    return price

bond_results = []

for date, label in [
    ("2025-12-01", "1 December 2025"),
    ("2026-11-30", "30 November 2026")
]:
    for tenure, years in [("3y", 3), ("10y", 10)]:
        market_yield = get_yield(date, tenure) / 100

        price = calculate_bond_price(
            FACE_VALUE,
            COUPON_RATE,
            market_yield,
            years
        )

        bond_results.append({
            "Date": label,
            "Bond": f"{years}-Year",
            "Yield (%)": market_yield * 100,
            "Bond Price (RM)": price
        })

bond_df = pd.DataFrame(bond_results)

st.dataframe(
    bond_df.style.format({
        "Yield (%)": "{:.2f}%",
        "Bond Price (RM)": "RM {:,.2f}"
    }),
    use_container_width=True
)

st.caption(
    "Assumption: Face value RM1,000,000, "
    "annual coupon 4%, semi-annual payments."
)

# Percentage Change in Bond Prices
st.header("5. Percentage Change in Bond Prices")

price_comparison = bond_df.pivot(
    index="Bond",
    columns="Date",
    values="Bond Price (RM)"
)

price_comparison["Price Change (%)"] = (
    (
        price_comparison["30 November 2026"]
        - price_comparison["1 December 2025"]
    )
    / price_comparison["1 December 2025"]
) * 100

st.dataframe(
    price_comparison.style.format({
        "1 December 2025": "RM {:,.2f}",
        "30 November 2026": "RM {:,.2f}",
        "Price Change (%)": "{:.4f}%"
    }),
    use_container_width=True
)

# Observed price sensitivity per basis point
st.subheader("Price Sensitivity per Basis Point")

sensitivity_results = []

for tenure, years in [("3y", 3), ("10y", 10)]:
    yield_start = get_yield("2025-12-01", tenure)
    yield_end = get_yield("2026-11-30", tenure)

    yield_change_bps = abs(yield_end - yield_start) * 100

    price_change = abs(
        price_comparison.loc[f"{years}-Year", "Price Change (%)"]
    )

    sensitivity_results.append({
        "Bond": f"{years}-Year",
        "Yield Change (bps)": yield_change_bps,
        "Price Change (%)": price_change,
        "Price Change per 1 bp (%)": price_change / yield_change_bps
    })

sensitivity_df = pd.DataFrame(sensitivity_results)

st.dataframe(
    sensitivity_df.style.format({
        "Yield Change (bps)": "{:.0f}",
        "Price Change (%)": "{:.4f}%",
        "Price Change per 1 bp (%)": "{:.5f}%"
    }),
    use_container_width=True
)

# Dashboard Interpretation
st.header("6. Dashboard Interpretation")

st.write(
    f"Between 1 December 2025 and 30 November 2026, "
    f"the 3-year MGS yield increased from "
    f"{get_yield('2025-12-01', '3y'):.2f}% to "
    f"{get_yield('2026-11-30', '3y'):.2f}%. "
)

st.write(
    f"The 10-year MGS yield increased from "
    f"{get_yield('2025-12-01', '10y'):.2f}% to "
    f"{get_yield('2026-11-30', '10y'):.2f}%. "
)

st.write(
    f"The yield curve slope increased from "
    f"{slope_2025:.0f} bps to {slope_2026:.0f} bps, "
    f"indicating a slight steepening of the yield curve."
)

st.write(
    "When market yields increase, existing fixed-coupon bond prices "
    "generally decrease. Longer-maturity bonds usually have greater "
    "interest rate sensitivity than shorter-maturity bonds."
)
