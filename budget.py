import streamlit as st
import pandas as pd
from utils import money

class BudgetModel:
    def __init__(self):
        if "budget" not in st.session_state:
            st.session_state.budget = {"Food": 10000, "Transport": 4000, "Bills": 8000, "Shopping": 6000, "Health": 3000, "Other": 3000}
        if "expenses_df" not in st.session_state:
            st.session_state.expenses_df = pd.DataFrame(columns=["Date", "Category", "Note", "Amount"])

    def set_budget(self, category, amount):
        st.session_state.budget[category] = amount

    def get_summary(self):
        budget = st.session_state.budget
        df = st.session_state.expenses_df
        spent = df.groupby("Category")["Amount"].sum().reindex(budget.keys(), fill_value=0)
        rows = []
        for cat, limit in budget.items():
            s = float(spent.get(cat, 0.0))
            rows.append({
                "Category": cat,
                "Budget": limit,
                "Spent": s,
                "Remaining": limit - s,
                "Used %": (s/limit*100) if limit > 0 else 0.0
            })
        return pd.DataFrame(rows)

class BudgetUI:
    def __init__(self):
        self.model = BudgetModel()

    def render(self):
        st.subheader("🗓 Monthly Budget & Summary")

        with st.expander("Set Monthly Budgets", expanded=True):
            cols = st.columns(3)
            cats = list(st.session_state.budget.keys())
            for i, cat in enumerate(cats):
                with cols[i % 3]:
                    val = st.number_input(f"{cat} Budget", min_value=0.0, step=500.0, value=float(st.session_state.budget[cat]))
                    self.model.set_budget(cat, val)

        df_summary = self.model.get_summary()
        if not df_summary.empty:
            st.dataframe(df_summary, use_container_width=True)
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Total Budget", money(df_summary["Budget"].sum()))
            with c2:
                st.metric("Total Spent", money(df_summary["Spent"].sum()))
            with c3:
                st.metric("Remaining", money(df_summary["Remaining"].sum()))
            st.bar_chart(df_summary.set_index("Category")[["Budget", "Spent"]])
        else:
            st.info("Add expenses in the Expenses tab to see the summary.")
