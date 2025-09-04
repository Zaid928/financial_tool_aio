import streamlit as st
import pandas as pd
import numpy as np
from utils import save_dataframe_csv, money

class LoanCalculator:
    @staticmethod
    def amortization(principal, annual_rate, years):
        n = years * 12
        r = annual_rate / 12.0
        if r == 0:
            emi = principal / n
        else:
            emi = principal * (r * (1 + r)**n) / ((1 + r)**n - 1)
        rows, bal = [], principal
        for m in range(1, n + 1):
            if r == 0:
                interest = 0
            else:
                interest = bal * r
            principal_pay = emi - interest
            bal = max(0.0, bal - principal_pay)
            rows.append({
                "Month": m,
                "EMI": emi,
                "Interest": interest,
                "Principal": principal_pay,
                "Balance": bal
            })
        return pd.DataFrame(rows)

class LoanUI:
    def render(self):
        st.subheader("🏦 Loan EMI & Amortization")

        c1, c2, c3 = st.columns(3)
        with c1:
            principal = st.number_input("Principal", min_value=0.0, step=1000.0, value=100000.0)
        with c2:
            rate = st.number_input("Annual Interest %", min_value=0.0, max_value=100.0, step=0.1, value=9.0)
        with c3:
            years = st.number_input("Years", min_value=1, step=1, value=15)

        if st.button("Compute EMI"):
            df = LoanCalculator.amortization(principal, rate/100.0, int(years))
            st.dataframe(df.head(24), use_container_width=True)
            st.metric("Monthly EMI", money(df["EMI"].iloc[0]))
            st.metric("Total Interest", money(df["Interest"].sum()))
            st.metric("Total Payment", money(df["EMI"].sum()))
            st.line_chart(df.set_index("Month")[["Balance"]])
            if st.button("⬇️ Download Amortization CSV"):
                path = save_dataframe_csv(df, "loan_amortization")
                st.success(f"Saved: {path}")
