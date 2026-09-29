import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from datetime import date

DB_NAME = "expenses.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_date TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_expense(expense_date, category, description, amount):
    conn = get_connection()
    conn.execute(
        "INSERT INTO expenses (expense_date, category, description, amount) VALUES (?, ?, ?, ?)",
        (str(expense_date), category, description, amount)
    )
    conn.commit()
    conn.close()

def get_expenses():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT id, expense_date, category, description, amount FROM expenses ORDER BY expense_date DESC, id DESC",
        conn
    )
    conn.close()
    return df

def delete_expense(expense_id):
    conn = get_connection()
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

init_db()

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Expense Tracker")
st.caption("Track, analyze and understand your spending with Python + SQLite.")

# Sidebar
st.sidebar.header("➕ Add Expense")

with st.sidebar.form("expense_form", clear_on_submit=True):
    expense_date = st.date_input("Date", value=date.today())
    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Education", "Bills", "Entertainment", "Health", "Other"]
    )
    description = st.text_input("Description", placeholder="e.g. College canteen")
    amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if description.strip():
            add_expense(expense_date, category, description.strip(), amount)
            st.success("Expense added successfully!")
            st.rerun()
        else:
            st.error("Please enter a description.")

df = get_expenses()

# Dashboard
if df.empty:
    st.info("No expenses yet. Add your first expense from the sidebar.")
else:
    df["expense_date"] = pd.to_datetime(df["expense_date"])
    total = df["amount"].sum()
    average = df["amount"].mean()
    highest = df["amount"].max()
    categories = df.groupby("category")["amount"].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💸 Total Spent", f"₹{total:,.2f}")
    col2.metric("🧾 Transactions", len(df))
    col3.metric("📊 Average Expense", f"₹{average:,.2f}")
    col4.metric("🔝 Highest Expense", f"₹{highest:,.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("📊 Spending by Category")
        category_df = categories.reset_index()
        category_df.columns = ["Category", "Amount"]
        fig = px.pie(
            category_df,
            names="Category",
            values="Amount",
            hole=0.45,
            title="Where is your money going?"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("📈 Spending Trend")
        daily = df.groupby("expense_date", as_index=False)["amount"].sum()
        fig2 = px.line(
            daily,
            x="expense_date",
            y="amount",
            markers=True,
            title="Daily Spending"
        )
        fig2.update_yaxes(title="Amount (₹)")
        fig2.update_xaxes(title="Date")
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # Budget warning
    st.subheader("🎯 Monthly Budget")
    budget = st.number_input(
        "Set your monthly budget (₹)",
        min_value=1000.0,
        value=10000.0,
        step=500.0
    )

    current_month = pd.Timestamp.today().to_period("M")
    month_df = df[df["expense_date"].dt.to_period("M") == current_month]
    monthly_total = month_df["amount"].sum()

    progress = min(monthly_total / budget, 1.0)
    st.progress(progress)

    if monthly_total > budget:
        st.error(f"⚠️ Budget exceeded! You spent ₹{monthly_total:,.2f} this month.")
    else:
        remaining = budget - monthly_total
        st.success(
            f"✅ This month's spending: ₹{monthly_total:,.2f} | "
            f"Remaining: ₹{remaining:,.2f}"
        )

    st.divider()

    # Search and filter
    st.subheader("🔎 Expense History")

    f1, f2 = st.columns(2)
    with f1:
        search = st.text_input("Search description")
    with f2:
        selected_category = st.selectbox(
            "Filter by category",
            ["All"] + sorted(df["category"].unique().tolist())
        )

    filtered = df.copy()

    if search:
        filtered = filtered[
            filtered["description"].str.contains(search, case=False, na=False)
        ]

    if selected_category != "All":
        filtered = filtered[filtered["category"] == selected_category]

    display_df = filtered.copy()
    display_df["expense_date"] = display_df["expense_date"].dt.strftime("%Y-%m-%d")
    display_df["amount"] = display_df["amount"].map(lambda x: f"₹{x:,.2f}")

    st.dataframe(
        display_df[["id", "expense_date", "category", "description", "amount"]],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Delete expense
    st.subheader("🗑️ Delete an Expense")
    ids = filtered["id"].tolist()

    if ids:
        selected_id = st.selectbox("Select expense ID", ids)
        if st.button("Delete Selected Expense"):
            delete_expense(int(selected_id))
            st.success("Expense deleted.")
            st.rerun()

    # Download CSV
    st.subheader("📥 Export Data")
    csv_data = df.copy()
    csv_data["expense_date"] = csv_data["expense_date"].dt.strftime("%Y-%m-%d")
    st.download_button(
        "Download Expenses as CSV",
        data=csv_data.to_csv(index=False),
        file_name="expenses.csv",
        mime="text/csv"
    )

st.caption("Built with Python • Streamlit • SQLite • Pandas • Plotly")
