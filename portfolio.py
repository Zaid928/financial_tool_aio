import streamlit as st
import pandas as pd
from dataclasses import dataclass, field
from utils import save_text, save_dataframe_csv, money

@dataclass
class Stock:
    ticker: str
    shares: float
    buy_price: float
    current_price: float = None

    def value(self) -> float:
        p = self.current_price if self.current_price is not None else self.buy_price
        return self.shares * p

    def pl(self) -> float:
        p = self.current_price if self.current_price is not None else self.buy_price
        return (p - self.buy_price) * self.shares

@dataclass
class Portfolio:
    items: list[Stock] = field(default_factory=list)
    history: list[str] = field(default_factory=list)

    def add(self, s: Stock):
        self.items.append(s)
        self.history.append(f"Added {s.shares} of {s.ticker} @ {money(s.buy_price)}")

    def remove(self, ticker: str):
        before = len(self.items)
        self.items = [x for x in self.items if x.ticker.upper() != ticker.upper()]
        if len(self.items) < before:
            self.history.append(f"Removed all positions in {ticker}")
            return True
        return False

    def update_price(self, ticker: str, new_price: float):
        for s in self.items:
            if s.ticker.upper() == ticker.upper():
                s.current_price = new_price
                self.history.append(f"Updated {ticker} price to {money(new_price)}")
                return True
        return False

    def to_df(self) -> pd.DataFrame:
        rows = []
        for s in self.items:
            cp = s.current_price if s.current_price is not None else s.buy_price
            rows.append({
                "Ticker": s.ticker,
                "Shares": s.shares,
                "Buy Price": s.buy_price,
                "Current Price": cp,
                "Value": s.shares * cp,
                "P/L": (cp - s.buy_price) * s.shares
            })
        return pd.DataFrame(rows)

class PortfolioUI:
    def __init__(self):
        if "portfolio" not in st.session_state:
            st.session_state.portfolio = Portfolio()

    def render(self):
        p: Portfolio = st.session_state.portfolio

        st.subheader("📊 Portfolio Tracker")

        with st.expander("➕ Add a Stock", expanded=True):
            c1, c2, c3, c4 = st.columns([2,1,1,1])
            with c1:
                ticker = st.text_input("Ticker", placeholder="AAPL").upper().strip()
            with c2:
                shares = st.number_input("Shares", min_value=0.0, step=1.0, value=0.0)
            with c3:
                buy_price = st.number_input("Buy Price", min_value=0.0, step=0.01, value=0.0)
            with c4:
                add = st.button("Add")
            if add and ticker and shares > 0 and buy_price > 0:
                p.add(Stock(ticker, shares, buy_price))
                st.success(f"Added {shares} {ticker} @ {money(buy_price)}")

        with st.expander("💹 Update Price / Remove", expanded=False):
            c1, c2, c3, c4 = st.columns([2,1,1,1])
            with c1:
                ticker_u = st.text_input("Ticker to Update/Remove", key="pt_u").upper().strip()
            with c2:
                new_price = st.number_input("New Price", min_value=0.0, step=0.01, value=0.0)
            with c3:
                if st.button("Update Price"):
                    ok = p.update_price(ticker_u, new_price)
                    st.success("Updated.") if ok else st.error("Ticker not found.")
            with c4:
                if st.button("Remove Position"):
                    ok = p.remove(ticker_u)
                    st.success("Removed.") if ok else st.error("Ticker not found.")

        df = p.to_df()
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📦 Positions", len(df))
            with col2:
                st.metric("💰 Total Value", money(df["Value"].sum()))
            with col3:
                st.metric("📊 Total P/L", money(df["P/L"].sum()))
            c1, c2 = st.columns(2)
            with c1:
                if st.button("⬇️ Download Portfolio CSV"):
                    path = save_dataframe_csv(df, "portfolio")
                    st.success(f"Saved: {path}")
            with c2:
                if st.button("📝 Save History"):
                    path = save_text(p.history, "portfolio_history")
                    st.success(f"Saved: {path}")
        else:
            st.info("No positions yet. Add your first stock above.")
