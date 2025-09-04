import streamlit as st
from portfolio import PortfolioUI
from budget import BudgetUI
from expenses import ExpensesUI
from loan import LoanUI, LoanCalculator
from sip import SIPCalculator    #only change this cuz this is sip calculator
from currency_converter import CurrencyConverter
from calendar_ui import CalendarUI
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime

# Page settings
st.set_page_config(
    page_title="💰 Finance Toolkit", 
    layout="wide",
    initial_sidebar_state="collapsed"  # Start with collapsed sidebar
)

# Custom CSS for collapsible sidebar
st.markdown("""
<style>
    /* Hide the sidebar completely when collapsed */
    .css-1d391kg {
        width: 0px !important;
        min-width: 0px !important;
    }
    
    /* Main content area adjustments */
    .css-18e3th9 {
        padding-left: 1rem;
        padding-right: 1rem;
    }
    
    /* Sidebar content styling */
    .css-1lcbmhc {
        padding-top: 1rem;
    }
    
    /* Navigation button styling */
    .nav-button {
        width: 100%;
        margin-bottom: 0.5rem;
        text-align: left;
        border: none;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .nav-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Active tab styling */
    .active-tab {
        background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%) !important;
        font-weight: bold;
    }
    
    /* Sidebar toggle button */
    .sidebar-toggle {
        position: fixed;
        top: 60px;
        left: 10px;
        z-index: 999;
        background: #667eea;
        color: white;
        border: none;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        cursor: pointer;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    }
    
    /* Chart containers */
    .chart-container {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "current_tab" not in st.session_state:
    st.session_state.current_tab = "Portfolio"
if "sidebar_collapsed" not in st.session_state:
    st.session_state.sidebar_collapsed = True

# Title
st.markdown("<h1 style='text-align: center;'>💰 Finance Toolkit</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Your Complete Personal Finance Management Solution</p>", unsafe_allow_html=True)

# Top navigation bar (alternative to sidebar)
st.markdown("### 🧭 Navigation")
col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
tabs = ["📊 Portfolio", "📝 Budget", "💳 Expenses", "🏦 Loan", "📈 SIP", "💱 Currency", "🗓 Calendar"]

with col1:
    if st.button("📊 Portfolio", key="nav_portfolio", use_container_width=True):
        st.session_state.current_tab = "Portfolio"
with col2:
    if st.button("📝 Budget", key="nav_budget", use_container_width=True):
        st.session_state.current_tab = "Budget"
with col3:
    if st.button("💳 Expenses", key="nav_expenses", use_container_width=True):
        st.session_state.current_tab = "Expenses"
with col4:
    if st.button("🏦 Loan", key="nav_loan", use_container_width=True):
        st.session_state.current_tab = "Loan"
with col5:
    if st.button("📈 SIP", key="nav_sip", use_container_width=True):
        st.session_state.current_tab = "SIP"
with col6:
    if st.button("💱 Currency", key="nav_currency", use_container_width=True):
        st.session_state.current_tab = "Currency"
with col7:
    if st.button("🗓 Calendar", key="nav_calendar", use_container_width=True):
        st.session_state.current_tab = "Calendar"

st.markdown("---")

# Sidebar with collapsible functionality
with st.sidebar:
    st.title("🔧 Finance Tools")
    
    # Navigation in sidebar
    st.markdown("### Navigation")
    for tab in tabs:
        tab_name = tab.split(" ", 1)[1]  # Remove emoji
        is_active = st.session_state.current_tab == tab_name
        button_class = "active-tab" if is_active else ""
        
        if st.button(tab, key=f"sidebar_{tab}", use_container_width=True):
            st.session_state.current_tab = tab_name
    
    st.markdown("---")
    
    # Quick Stats Section
    st.markdown("### 📊 Quick Stats")
    
    # Portfolio stats
    if "portfolio" in st.session_state and st.session_state.portfolio.items:
        portfolio_df = st.session_state.portfolio.to_df()
        st.metric("📈 Portfolio Value", f"₹{portfolio_df['Value'].sum():,.0f}")
        st.metric("📊 Total P/L", f"₹{portfolio_df['P/L'].sum():,.0f}")
        st.metric("🏢 Stocks", len(portfolio_df))
    
    # Expense stats
    if "expenses_df" in st.session_state and not st.session_state.expenses_df.empty:
        total_expenses = st.session_state.expenses_df["Amount"].sum()
        st.metric("💳 Total Expenses", f"₹{total_expenses:,.0f}")
        
        # This month's expenses
        current_month = datetime.date.today().replace(day=1)
        expenses_df = st.session_state.expenses_df.copy()
        expenses_df['Date'] = pd.to_datetime(expenses_df['Date'])
        this_month_expenses = expenses_df[expenses_df['Date'] >= pd.to_datetime(current_month)]['Amount'].sum()
        st.metric("📅 This Month", f"₹{this_month_expenses:,.0f}")
    
    # Budget stats
    if "budget" in st.session_state:
        total_budget = sum(st.session_state.budget.values())
        st.metric("💰 Total Budget", f"₹{total_budget:,.0f}")
    
    st.markdown("---")
    
    # Tips section
    st.markdown("### 💡 Tips")
    tips = [
        "💾 Save your data regularly",
        "📈 Update stock prices often", 
        "🎯 Set realistic budgets",
        "📊 Track expenses daily",
        "💰 Review portfolio monthly"
    ]
    for tip in tips:
        st.markdown(f"• {tip}")

# Main content area
current_tab = st.session_state.current_tab

# Portfolio Tracker
if current_tab == "Portfolio":
    portfolio_ui = PortfolioUI()
    portfolio_ui.render()
    
    # Add portfolio visualization
    if "portfolio" in st.session_state and st.session_state.portfolio.items:
        st.markdown("### 📊 Portfolio Visualizations")
        
        portfolio_df = st.session_state.portfolio.to_df()
        
        if not portfolio_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Portfolio composition pie chart
                fig_pie = px.pie(
                    portfolio_df, 
                    values='Value', 
                    names='Ticker',
                    title='📊 Portfolio Composition by Value',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                fig_pie.update_layout(
                    font_size=12,
                    title_font_size=16,
                    showlegend=True,
                    height=400
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # P&L bar chart
                colors = ['red' if x < 0 else 'green' for x in portfolio_df['P/L']]
                fig_bar = go.Figure(data=[
                    go.Bar(
                        x=portfolio_df['Ticker'], 
                        y=portfolio_df['P/L'],
                        marker_color=colors,
                        text=portfolio_df['P/L'].round(2),
                        textposition='auto'
                    )
                ])
                fig_bar.update_layout(
                    title='💰 Profit/Loss by Stock',
                    xaxis_title='Stock Ticker',
                    yaxis_title='P/L Amount (₹)',
                    showlegend=False,
                    height=400
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            
            # Stock performance comparison
            st.markdown("#### 📈 Stock Performance Metrics")
            col3, col4 = st.columns(2)
            
            with col3:
                # Current vs Buy Price comparison
                fig_comparison = go.Figure()
                fig_comparison.add_trace(go.Bar(
                    name='Buy Price',
                    x=portfolio_df['Ticker'],
                    y=portfolio_df['Buy Price'],
                    marker_color='lightblue'
                ))
                fig_comparison.add_trace(go.Bar(
                    name='Current Price',
                    x=portfolio_df['Ticker'],
                    y=portfolio_df['Current Price'],
                    marker_color='darkblue'
                ))
                fig_comparison.update_layout(
                    title='💹 Buy vs Current Price',
                    barmode='group',
                    height=400
                )
                st.plotly_chart(fig_comparison, use_container_width=True)
            
            with col4:
                # Portfolio allocation by value
                fig_treemap = px.treemap(
                    portfolio_df,
                    path=['Ticker'],
                    values='Value',
                    title='🌳 Portfolio Allocation (Treemap)',
                    color='P/L',
                    color_continuous_scale='RdYlGn'
                )
                fig_treemap.update_layout(height=400)
                st.plotly_chart(fig_treemap, use_container_width=True)

# Budget Tracker
elif current_tab == "Budget":
    budget_ui = BudgetUI()
    budget_ui.render()
    
    # Add budget visualization
    if "budget" in st.session_state:
        st.markdown("### 📊 Budget Analysis & Visualizations")
        
        budget = st.session_state.budget
        expenses_df = st.session_state.expenses_df if "expenses_df" in st.session_state else pd.DataFrame()
        
        if not expenses_df.empty:
            spent = expenses_df.groupby("Category")["Amount"].sum().reindex(budget.keys(), fill_value=0)
            
            # Create budget vs spent comparison
            budget_data = pd.DataFrame({
                'Category': list(budget.keys()),
                'Budget': list(budget.values()),
                'Spent': [spent.get(cat, 0) for cat in budget.keys()],
                'Remaining': [budget[cat] - spent.get(cat, 0) for cat in budget.keys()],
                'Utilization': [(spent.get(cat, 0) / budget[cat] * 100) if budget[cat] > 0 else 0 for cat in budget.keys()]
            })
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Budget vs Spent bar chart
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    name='Budget', 
                    x=budget_data['Category'], 
                    y=budget_data['Budget'], 
                    marker_color='lightblue',
                    text=budget_data['Budget'],
                    textposition='auto'
                ))
                fig.add_trace(go.Bar(
                    name='Spent', 
                    x=budget_data['Category'], 
                    y=budget_data['Spent'], 
                    marker_color='coral',
                    text=budget_data['Spent'],
                    textposition='auto'
                ))
                fig.update_layout(
                    title='💰 Budget vs Actual Spending',
                    barmode='group',
                    xaxis_title='Category',
                    yaxis_title='Amount (₹)',
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Budget utilization heatmap
                fig_heatmap = go.Figure(data=go.Heatmap(
                    z=[budget_data['Utilization'].values],
                    x=budget_data['Category'],
                    y=['Utilization %'],
                    colorscale='RdYlGn_r',
                    text=budget_data['Utilization'].round(1),
                    texttemplate="%{text}%",
                    textfont={"size": 12},
                    colorbar=dict(title="Utilization %")
                ))
                fig_heatmap.update_layout(
                    title='🎯 Budget Utilization Heatmap',
                    height=400
                )
                st.plotly_chart(fig_heatmap, use_container_width=True)
            
            # Detailed utilization gauges
            st.markdown("#### 🎛️ Category-wise Budget Utilization")
            gauge_cols = st.columns(3)
            
            for idx, category in enumerate(budget.keys()):
                with gauge_cols[idx % 3]:
                    spent_amt = spent.get(category, 0)
                    budget_amt = budget[category]
                    utilization = (spent_amt / budget_amt * 100) if budget_amt > 0 else 0
                    
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number+delta",
                        value=utilization,
                        delta={'reference': 80},
                        title={'text': f"{category}<br>₹{spent_amt:,.0f} / ₹{budget_amt:,.0f}"},
                        gauge={
                            'axis': {'range': [None, 100]},
                            'bar': {'color': "darkblue"},
                            'steps': [
                                {'range': [0, 50], 'color': "lightgreen"},
                                {'range': [50, 80], 'color': "yellow"},
                                {'range': [80, 100], 'color': "orange"},
                                {'range': [100, 150], 'color': "red"}
                            ],
                            'threshold': {
                                'line': {'color': "red", 'width': 4},
                                'thickness': 0.75,
                                'value': 90
                            }
                        }
                    ))
                    fig_gauge.update_layout(height=300, font={'size': 10})
                    st.plotly_chart(fig_gauge, use_container_width=True)

# Expense Tracker
elif current_tab == "Expenses":
    expenses_ui = ExpensesUI()
    expenses_ui.render()
    
    # Add expense visualization
    if "expenses_df" in st.session_state and not st.session_state.expenses_df.empty:
        st.markdown("### 📊 Expense Analytics & Trends")
        
        expenses_df = st.session_state.expenses_df.copy()
        expenses_df['Date'] = pd.to_datetime(expenses_df['Date'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Monthly expense trend
            monthly_expenses = expenses_df.groupby(expenses_df['Date'].dt.to_period('M'))['Amount'].sum().reset_index()
            monthly_expenses['Date'] = monthly_expenses['Date'].astype(str)
            
            fig_line = px.line(
                monthly_expenses, 
                x='Date', 
                y='Amount',
                title='📈 Monthly Expense Trend',
                markers=True,
                line_shape='spline'
            )
            fig_line.update_traces(line_color='#FF6B6B', line_width=3, marker_size=8)
            fig_line.update_layout(
                xaxis_title='Month', 
                yaxis_title='Amount (₹)',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig_line, use_container_width=True)
        
        with col2:
            # Category-wise expense distribution
            category_expenses = expenses_df.groupby('Category')['Amount'].sum().reset_index()
            fig_pie = px.pie(
                category_expenses, 
                values='Amount', 
                names='Category',
                title='🥧 Expense Distribution by Category',
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # Additional analytics
        col3, col4 = st.columns(2)
        
        with col3:
            # Daily expense pattern
            expenses_df['Day_of_Week'] = expenses_df['Date'].dt.day_name()
            daily_pattern = expenses_df.groupby('Day_of_Week')['Amount'].mean().reset_index()
            # Sort by day of week
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            daily_pattern['Day_of_Week'] = pd.Categorical(daily_pattern['Day_of_Week'], categories=day_order, ordered=True)
            daily_pattern = daily_pattern.sort_values('Day_of_Week')
            
            fig_daily = px.bar(
                daily_pattern,
                x='Day_of_Week',
                y='Amount',
                title='📅 Average Daily Spending Pattern',
                color='Amount',
                color_continuous_scale='Blues'
            )
            fig_daily.update_layout(height=400)
            st.plotly_chart(fig_daily, use_container_width=True)
        
        with col4:
            # Category-wise monthly trend
            monthly_category = expenses_df.groupby([expenses_df['Date'].dt.to_period('M'), 'Category'])['Amount'].sum().reset_index()
            monthly_category['Date'] = monthly_category['Date'].astype(str)
            
            fig_stacked = px.bar(
                monthly_category,
                x='Date',
                y='Amount',
                color='Category',
                title='📊 Monthly Category-wise Expenses',
                barmode='stack'
            )
            fig_stacked.update_layout(height=400)
            st.plotly_chart(fig_stacked, use_container_width=True)

# Loan Calculator
elif current_tab == "Loan":
    st.subheader("🏦 Loan EMI & Amortization Calculator")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Loan Parameters")
        principal = st.number_input("Principal Amount (₹)", min_value=0.0, step=10000.0, value=1000000.0)
        rate = st.number_input("Annual Interest Rate (%)", min_value=0.0, max_value=50.0, step=0.1, value=8.5)
        years = st.number_input("Loan Tenure (Years)", min_value=1, max_value=50, step=1, value=20)
        
        calculate_btn = st.button("💰 Calculate Loan", type="primary")
    
    with col2:
        if calculate_btn:
            # Calculate amortization
            df = LoanCalculator.amortization(principal, rate/100.0, int(years))
            
            # Key metrics
            st.markdown("#### 📊 Loan Summary")
            col2_1, col2_2, col2_3 = st.columns(3)
            
            with col2_1:
                st.metric("Monthly EMI", f"₹{df['EMI'].iloc[0]:,.0f}")
            with col2_2:
                st.metric("Total Interest", f"₹{df['Interest'].sum():,.0f}")
            with col2_3:
                st.metric("Total Payment", f"₹{(df['EMI'].iloc[0] * len(df)):,.0f}")
    
    if calculate_btn:
        st.markdown("### 📈 Loan Visualizations")
        
        # Add year column for better visualization
        df['Year'] = ((df['Month'] - 1) // 12) + 1
        
        col3, col4 = st.columns(2)
        
        with col3:
            # Outstanding balance over time
            fig_balance = px.line(
                df, 
                x='Month', 
                y='Balance',
                title='💰 Outstanding Loan Balance Over Time',
                markers=True
            )
            fig_balance.update_traces(line_color='#FF6B6B', line_width=3)
            fig_balance.update_layout(
                xaxis_title='Month',
                yaxis_title='Outstanding Balance (₹)',
                height=400
            )
            st.plotly_chart(fig_balance, use_container_width=True)
        
        with col4:
            # Principal vs Interest payment over time
            fig_split = go.Figure()
            fig_split.add_trace(go.Scatter(
                x=df['Month'], y=df['Principal'],
                mode='lines', name='Principal Payment',
                line=dict(color='green', width=3),
                fill='tonexty'
            ))
            fig_split.add_trace(go.Scatter(
                x=df['Month'], y=df['Interest'],
                mode='lines', name='Interest Payment',
                line=dict(color='red', width=3),
                fill='tozeroy'
            ))
            fig_split.update_layout(
                title='📊 Principal vs Interest Payment Over Time',
                xaxis_title='Month',
                yaxis_title='Amount (₹)',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig_split, use_container_width=True)
        
        # Yearly summary
        yearly_summary = df.groupby('Year').agg({
            'Principal': 'sum',
            'Interest': 'sum',
            'Balance': 'last'
        }).reset_index()
        
        col5, col6 = st.columns(2)
        
        with col5:
            # Yearly principal vs interest
            fig_yearly = go.Figure()
            fig_yearly.add_trace(go.Bar(
                name='Principal',
                x=yearly_summary['Year'],
                y=yearly_summary['Principal'],
                marker_color='lightgreen'
            ))
            fig_yearly.add_trace(go.Bar(
                name='Interest',
                x=yearly_summary['Year'],
                y=yearly_summary['Interest'],
                marker_color='lightcoral'
            ))
            fig_yearly.update_layout(
                title='📊 Yearly Principal vs Interest Payments',
                barmode='stack',
                xaxis_title='Year',
                yaxis_title='Amount (₹)',
                height=400
            )
            st.plotly_chart(fig_yearly, use_container_width=True)
        
        with col6:
            # Cumulative payments
            df['Cumulative_Principal'] = df['Principal'].cumsum()
            df['Cumulative_Interest'] = df['Interest'].cumsum()
            
            fig_cumulative = go.Figure()
            fig_cumulative.add_trace(go.Scatter(
                x=df['Month'], y=df['Cumulative_Principal'],
                mode='lines', name='Cumulative Principal',
                line=dict(color='green', width=3)
            ))
            fig_cumulative.add_trace(go.Scatter(
                x=df['Month'], y=df['Cumulative_Interest'],
                mode='lines', name='Cumulative Interest',
                line=dict(color='red', width=3)
            ))
            fig_cumulative.update_layout(
                title='📈 Cumulative Payments Over Time',
                xaxis_title='Month',
                yaxis_title='Cumulative Amount (₹)',
                height=400
            )
            st.plotly_chart(fig_cumulative, use_container_width=True)
        
        # Amortization table
        st.markdown("#### 📋 Amortization Schedule (First 24 months)")
        st.dataframe(
            df.head(24).round(2),
            use_container_width=True,
            hide_index=True
        )
        
        # Download option
        if st.button("⬇️ Download Complete Amortization Schedule"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="📄 Download CSV",
                data=csv,
                file_name=f"loan_amortization_{datetime.date.today()}.csv",
                mime="text/csv"
            )

# SIP Calculator
elif current_tab == "SIP":
    st.subheader("📈 SIP Calculator with Advanced Analytics")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Investment Parameters")
        monthly = st.number_input("Monthly Investment (₹)", min_value=0.0, step=500.0, value=5000.0)
        rate = st.number_input("Expected Annual Return (%)", min_value=0.0, max_value=50.0, step=0.5, value=12.0)
        years = st.number_input("Investment Period (Years)", min_value=1, max_value=50, step=1, value=10)
        step_up = st.number_input("Annual Step-up (%)", min_value=0.0, max_value=20.0, step=1.0, value=5.0)
        
        calculate_sip_btn = st.button("💰 Calculate SIP", type="primary")
    
    with col2:
        if calculate_sip_btn:
            sip = SIPCalculator(monthly, rate, years, step_up)
            result = sip.calculate_sip()
            
            # Display metrics
            st.markdown("#### 📊 SIP Results")
            col2_1, col2_2, col2_3 = st.columns(3)
            with col2_1:
                st.metric("💵 Total Invested", f"₹{result['total_investment']:,.0f}")
            with col2_2:
                st.metric("📈 Future Value", f"₹{result['future_value']:,.0f}")
            with col2_3:
                st.metric("💎 Profit", f"₹{result['profit']:,.0f}")
    
    if calculate_sip_btn:
        st.markdown("### 📊 SIP Growth Visualizations")
        
        # Convert yearly_summary to DataFrame
        sip_df = pd.DataFrame(result['yearly_summary'])
        
        col3, col4 = st.columns(2)
        
        with col3:
            # Total Invested vs Corpus
            fig_growth = go.Figure()
            fig_growth.add_trace(go.Scatter(
                x=sip_df['year'], y=sip_df['total_invested'],
                mode='lines+markers', name='Total Invested',
                line=dict(color='blue', width=3)
            ))
            fig_growth.add_trace(go.Scatter(
                x=sip_df['year'], y=sip_df['corpus'],
                mode='lines+markers', name='Corpus',
                line=dict(color='green', width=3)
            ))
            fig_growth.update_layout(
                title='💰 Investment Growth Over Years',
                xaxis_title='Year',
                yaxis_title='Amount (₹)',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig_growth, use_container_width=True)
        
        with col4:
            # Profit over time
            fig_profit = px.area(
                sip_df,
                x='year',
                y='profit',
                title='📈 Profit Growth Over Years',
                color_discrete_sequence=['lightgreen']
            )
            fig_profit.update_traces(line_color='darkgreen', line_width=3)
            fig_profit.update_layout(height=400)
            st.plotly_chart(fig_profit, use_container_width=True)
        
        col5, col6 = st.columns(2)
        
        with col5:
            # Step-up effect on monthly SIP
            fig_yearly_investment = px.bar(
                sip_df,
                x='year',
                y='monthly_sip',
                title='📊 Yearly Monthly SIP (Step-up Effect)',
                color='monthly_sip',
                color_continuous_scale='Blues'
            )
            fig_yearly_investment.update_layout(height=400)
            st.plotly_chart(fig_yearly_investment, use_container_width=True)
        
        with col6:
            # Final portfolio composition
            final_values = {
                'Total Invested': result['total_investment'],
                'Profit/Returns': result['profit']
            }
            fig_pie_final = px.pie(
                values=list(final_values.values()),
                names=list(final_values.keys()),
                title='🥧 Final Portfolio Composition',
                color_discrete_sequence=['lightblue', 'lightgreen']
            )
            fig_pie_final.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie_final.update_layout(height=400)
            st.plotly_chart(fig_pie_final, use_container_width=True)
        
        # Key insights
        st.markdown("#### 💡 Key Insights")
        wealth_multiplier = result['future_value'] / result['total_investment']
        annual_return_achieved = ((result['future_value'] / result['total_investment']) ** (1/years) - 1) * 100
        
        insight_col1, insight_col2, insight_col3, insight_col4 = st.columns(4)
        
        with insight_col1:
            st.metric("🔢 Wealth Multiplier", f"{wealth_multiplier:.1f}x")
        with insight_col2:
            st.metric("📊 Effective Annual Return", f"{annual_return_achieved:.1f}%")
        with insight_col3:
            st.metric("⏱️ Total Years", f"{years}")
        with insight_col4:
            st.metric("📈 Step-up Benefit", f"₹{result['profit'] * (step_up/100 if step_up > 0 else 0):,.0f}")


# Currency Converter
elif current_tab == "Currency":
    st.subheader("💱 Currency Converter")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Convert Currency")
        amount = st.number_input("Amount", min_value=0.0, step=1.0, value=100.0)
        
        # Common currencies
        common_currencies = ["USD", "EUR", "GBP", "INR", "JPY", "CAD", "AUD", "CHF", "CNY", "SGD"]
        
        col1_1, col1_2 = st.columns(2)
        with col1_1:
            from_curr = st.selectbox("From Currency", common_currencies, index=0)
        with col1_2:
            to_curr = st.selectbox("To Currency", common_currencies, index=3)
        
        # Custom currency option
        use_custom = st.checkbox("Use custom currency codes")
        if use_custom:
            col1_3, col1_4 = st.columns(2)
            with col1_3:
                from_curr = st.text_input("From Currency Code", value=from_curr).upper()
            with col1_4:
                to_curr = st.text_input("To Currency Code", value=to_curr).upper()
    
    with col2:
        st.markdown("### Conversion Result")
        if st.button("🔄 Convert Currency", type="primary"):
            if amount > 0 and from_curr and to_curr:
                try:
                    API_KEY = "157281a08ccdd4387540577a"
                    converter = CurrencyConverter(API_KEY)
                    result = converter.convert(amount, from_curr, to_curr)
                    
                    # Display result
                    st.success(f"💰 **Conversion Result:**")
                    st.metric(
                        f"{from_curr} → {to_curr}", 
                        f"{result:,.2f} {to_curr}",
                        delta=f"From {amount:,.2f} {from_curr}"
                    )
                    
                    # Exchange rate
                    rate = result / amount if amount > 0 else 0
                    st.info(f"📊 **Exchange Rate:** 1 {from_curr} = {rate:.4f} {to_curr}")
                    
                    # Visualization
                    if amount > 0:
                        fig_conversion = go.Figure(go.Bar(
                            x=[f"{amount:,.2f} {from_curr}", f"{result:,.2f} {to_curr}"],
                            y=[amount, result],
                            marker_color=['lightblue', 'lightgreen'],
                            text=[f"{amount:,.2f}", f"{result:,.2f}"],
                            textposition='auto'
                        ))
                        fig_conversion.update_layout(
                            title=f'Currency Conversion: {from_curr} to {to_curr}',
                            yaxis_title='Amount',
                            showlegend=False,
                            height=300
                        )
                        st.plotly_chart(fig_conversion, use_container_width=True)
                    
                except Exception as e:
                    st.error(f"❌ Conversion Error: {str(e)}")
            else:
                st.warning("Please enter valid amount and currencies.")

# Calendar & Alerts
elif current_tab == "Calendar":
    from calendar_ui import CalendarUI
    calendar_ui = CalendarUI()
    calendar_ui.render()


# Real Estate Estimator
elif current_tab == "Real Estate":
    from real_estate import RealEstateEstimator
    real_estate_ui = RealEstateEstimator()
    real_estate_ui.render()

# Add this function near the top of main.py
def format_inr(num):
    """Format number in Indian numbering system (e.g., 12,34,567.89)."""
    num = round(num, 2)
    s, *d = str(num).partition(".")
    r = ",".join([s[-3:]] + [s[:-3][max(i-2, 0):i] for i in range(len(s[:-3]), 0, -2)][::-1])
    return r + "".join(d)

# Usage:
# format_inr(1234567.89) -> '12,34,567.89'


# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("🏠 **Finance Toolkit v2.0**")
with col2:
    st.markdown(f"📅 **Today:** {datetime.date.today().strftime('%B %d, %Y')}")
with col3:
    st.markdown("💡 **Enhanced with Interactive Charts!**")
