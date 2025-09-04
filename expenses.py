import streamlit as st
import pandas as pd
from utils import save_dataframe_csv, money

class Expenses:
    def __init__(self):
        if "expenses_df" not in st.session_state:
            st.session_state.expenses_df = pd.DataFrame(columns=["Date", "Category", "Note", "Amount"])

    def add(self, date, category, note, amount):
        df = st.session_state.expenses_df
        st.session_state.expenses_df = pd.concat([
            df,
            pd.DataFrame([{"Date": date, "Category": category, "Note": note, "Amount": float(amount)}])
        ], ignore_index=True)

    def df(self):
        return st.session_state.expenses_df

class ExpensesUI:
    def __init__(self):
        self.model = Expenses()

    def render(self):
        st.subheader("🧾 Expense Tracker")

        c1, c2, c3, c4 = st.columns([1.2,1,2,1])
        with c1:
            date = st.date_input("Date")
        with c2:
            cat = st.selectbox("Category", ["Food", "Transport", "Bills", "Shopping", "Health", "Other"])
        with c3:
            note = st.text_input("Note (optional)", "")
        with c4:
            amount = st.number_input("Amount", min_value=0.0, step=10.0, value=0.0)

        if st.button("Add Expense"):
            if amount > 0:
                self.model.add(date, cat, note, amount)
                st.success("Expense added.")
            else:
                st.error("Enter a positive amount.")

        df = self.model.df()
        if not df.empty:
            st.dataframe(df.sort_values("Date"), use_container_width=True)
            total = df["Amount"].sum()
            st.metric("Total Spent", money(total))

            grp = df.groupby("Category")["Amount"].sum().reset_index()
            col1, col2 = st.columns(2)
            with col1:
                st.bar_chart(grp.set_index("Category"))
            with col2:
                if st.button("⬇️ Download Expenses CSV"):
                    path = save_dataframe_csv(df, "expenses")
                    st.success(f"Saved: {path}")
        else:
            st.info("No expenses yet.")
