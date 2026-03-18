import streamlit as st
import pandas as pd
import sqlite3
from datetime import date

# --- Page Configuration ---
st.set_page_config(page_title="Varna Crafts Dashboard", layout="wide", initial_sidebar_state="expanded")

# --- Database Connection ---
def get_data():
    conn = sqlite3.connect('varna_finances.db')
    # Use pandas to quickly grab the whole table
    df = pd.read_sql_query("SELECT * FROM transactions ORDER BY id DESC", conn)
    conn.close()
    return df

def add_record(t_date, t_type, t_category, t_payment, t_amount, t_notes):
    conn = sqlite3.connect('varna_finances.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO transactions (date, type, category, payment_method, amount, notes) VALUES (?, ?, ?, ?, ?, ?)", 
                  (t_date, t_type, t_category, t_payment, t_amount, t_notes))
    conn.commit()
    conn.close()

# --- Sidebar: Add Entry Form ---
st.sidebar.header("Add New Transaction")

with st.sidebar.form("entry_form", clear_on_submit=True):
    t_type = st.radio("Transaction Type", ["Income", "Expense"], horizontal=True)
    t_amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
    t_category = st.text_input("Category (e.g., Acrylics, Amazon Sales)")
    t_payment = st.selectbox("Payment Method", ["UPI", "Bank Transfer", "Cash", "Amazon Payout"])
    t_notes = st.text_input("Notes / Order ID")
    
    submitted = st.form_submit_button("Save Record")
    
    if submitted:
        if t_amount > 0 and t_category:
            add_record(date.today().strftime("%Y-%m-%d"), t_type, t_category, t_payment, t_amount, t_notes)
            st.sidebar.success("Record saved successfully!")
        else:
            st.sidebar.error("Please enter a valid amount and category.")

# --- Main Dashboard ---
st.title("Varna Crafts - Executive Dashboard")

# Fetch data
df = get_data()

# Calculate Metrics
if not df.empty:
    total_income = df[df['type'] == 'Income']['amount'].sum()
    total_expense = df[df['type'] == 'Expense']['amount'].sum()
    net_profit = total_income - total_expense
else:
    total_income, total_expense, net_profit = 0, 0, 0

# Display Top Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Income", f"₹{total_income:,.2f}")
col2.metric("Total Expenses", f"₹{total_expense:,.2f}")
col3.metric("Net Profit", f"₹{net_profit:,.2f}", delta=f"₹{net_profit:,.2f}" if net_profit >= 0 else f"-₹{abs(net_profit):,.2f}")

st.divider()

# Display Data Table
st.subheader("Recent Transactions")
if not df.empty:
    # Format the dataframe for display
    display_df = df.copy()
    display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:,.2f}")
    st.dataframe(display_df, use_container_width=True, hide_index=True)
else:
    st.info("No transactions found. Add one using the sidebar!")