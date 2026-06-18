# streamlit_app_TV.py
import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Terminal Value Sandbox", layout="centered")

DISCOUNT_RATE = 0.20
LINE_COLOR = "#AF1A1D"

# ---------- Instructions ----------
st.markdown("""
### How to use this tool
- Select how the terminal value should be calculated.
- For the growth method, choose a terminal growth rate.
- For the exit multiple method, choose an exit multiple.
- The tool shows how the terminal value assumption affects the total valuation.
""")

# ---------- Fixed cash flow assumptions ----------
cash_flows = [2760, 3150, 3530, 3900, 4140]
years = [1, 2, 3, 4, 5]

cf_n = cash_flows[-1]
cf_1 = cash_flows[0]

# Linear extrapolation for CF(n+1)
average_annual_increase = (cf_n - cf_1) / (len(cash_flows) - 1)
cf_n_plus_1 = cf_n + average_annual_increase

# ---------- User inputs ----------
st.subheader("Terminal value assumptions")

method = st.selectbox(
    "Select terminal value method",
    ["Growth method", "Exit multiple method"]
)

if method == "Growth method":
    g_pct = st.number_input(
        "Terminal growth rate [%]",
        min_value=0.0,
        value=2.0,
        step=0.1,
        format="%.2f",
    )

    g = g_pct / 100

    if g >= DISCOUNT_RATE:
        st.warning(
            "The terminal growth rate must be lower than the discount rate. "
            "Please choose a lower growth rate."
        )
        st.stop()

    terminal_value = cf_n * (1 + g) / (DISCOUNT_RATE - g)

else:
    exit_multiple = st.number_input(
        "Exit multiple",
        min_value=0.0,
        value=10.0,
        step=0.5,
        format="%.1f",
    )

    terminal_value = cf_n_plus_1 * exit_multiple

# ---------- Valuation ----------
present_values = [
    cf / ((1 + DISCOUNT_RATE) ** (year - 1))
    for cf, year in zip(cash_flows, years)
]

explicit_value = sum(present_values)

# Terminal value is discounted as if received in year 5.
# Under the old convention, year 5 is discounted by 4 periods.
discounted_terminal_value = terminal_value / ((1 + DISCOUNT_RATE) ** 4)

valuation = explicit_value + discounted_terminal_value

# ---------- Output ----------
st.subheader("Valuation")
st.metric("Total valuation", f"USD {valuation:,.0f}k")

# ---------- Chart ----------
st.subheader("Valuation composition")

stack_df = pd.DataFrame(
    {
        "Category": ["Valuation", "Valuation"],
        "Component": ["Explicit cash flows", "Terminal value"],
        "Value": [explicit_value, discounted_terminal_value],
        "stack_order": [0, 1],
    }
)

bar = (
    alt.Chart(stack_df)
    .mark_bar()
    .encode(
        x=alt.X("Category:N", title=""),
        y=alt.Y("sum(Value):Q", title="Present value (thousand USD)"),
        color=alt.Color("Component:N", title=""),
        order=alt.Order("stack_order:Q"),
        tooltip=[
            alt.Tooltip("Component:N", title="Component"),
            alt.Tooltip("Value:Q", title="Value", format=",.0f"),
        ],
    )
)

total_df = pd.DataFrame(
    {
        "Category": ["Valuation"],
        "Total": [valuation],
    }
)

label = (
    alt.Chart(total_df)
    .mark_text(dy=-10)
    .encode(
        x=alt.X("Category:N"),
        y=alt.Y("Total:Q"),
        text=alt.Text("Total:Q", format=",.0f"),
    )
)

st.altair_chart(bar + label, use_container_width=True)