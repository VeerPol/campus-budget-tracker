from __future__ import annotations

import io
import sqlite3
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DB_PATH = DATA_DIR / "budget.db"
CURRENCY = "₹"

st.set_page_config(
    page_title="Campus Budget Tracker",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f6f8fc; }
    [data-testid="stSidebar"] { background: #101b35; }
    [data-testid="stSidebar"] * { color: #edf2ff !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 7px 10px; border-radius: 9px; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #17233f; }
    .hero { background: linear-gradient(120deg,#172b52,#284d83); padding: 25px 28px; border-radius: 18px; color: white; margin-bottom: 20px; }
    .hero h1 { color: white; margin: 0; font-size: 30px; }
    .hero p { color: #d7e4ff; margin: 6px 0 0 0; }
    .metric-card { background: white; border: 1px solid #e8edf5; border-radius: 15px; padding: 17px 19px; min-height: 112px; box-shadow: 0 3px 14px rgba(20,40,80,.035); }
    .metric-label { color: #74809a; font-size: 13px; font-weight: 600; }
    .metric-value { color: #17233f; font-family: 'Manrope',sans-serif; font-size: 25px; font-weight: 800; margin-top: 8px; }
    .metric-note { color: #8b96aa; font-size: 12px; margin-top: 2px; }
    .section-note { color: #74809a; font-size: 13px; }
    div[data-testid="stDataFrame"] { background: white; border-radius: 12px; }
    .stButton button, .stDownloadButton button, button[kind="primary"] { border-radius: 10px; font-weight: 600; }
    hr { border-color: #e7ecf4; }
</style>
""", unsafe_allow_html=True)


def db_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tx_date TEXT NOT NULL,
                tx_type TEXT NOT NULL CHECK(tx_type IN ('Income','Expense')),
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                note TEXT DEFAULT ''
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount >= 0),
                UNIQUE(month, category)
            )
        """)


def load_transactions():
    with db_connection() as conn:
        rows = conn.execute(
            "SELECT id, tx_date, tx_type, category, amount, note FROM transactions ORDER BY tx_date DESC, id DESC"
        ).fetchall()
    df = pd.DataFrame([dict(r) for r in rows])
    if not df.empty:
        df["tx_date"] = pd.to_datetime(df["tx_date"])
        df["amount"] = pd.to_numeric(df["amount"])
    return df


def load_budgets(month: str | None = None):
    query = "SELECT id, month, category, amount FROM budgets"
    params = ()
    if month:
        query += " WHERE month = ?"
        params = (month,)
    query += " ORDER BY category"
    with db_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return pd.DataFrame([dict(r) for r in rows])


def money(value):
    return f"{CURRENCY}{value:,.2f}"


def metric_card(label, value, note, accent="#17233f"):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value" style="color:{accent}">{value}</div>'
        f'<div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def month_label(month_value):
    return datetime.strptime(month_value, "%Y-%m").strftime("%B %Y")


init_db()
transactions = load_transactions()

with st.sidebar:
    st.markdown("## 💸 Campus Wallet")
    st.caption("Your money, in focus.")
    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Add transaction", "Transactions", "Monthly budgets", "About"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**Made for student life**")
    st.caption("A simple way to build better money habits.")
    st.caption("🔒 Your records stay on this device.")

today = date.today()
selected_month = st.session_state.get("selected_month", today.strftime("%Y-%m"))
if not transactions.empty:
    transactions["month"] = transactions["tx_date"].dt.strftime("%Y-%m")
    month_choices = sorted(set(transactions["month"].tolist() + [selected_month]), reverse=True)
else:
    month_choices = [selected_month]

st.markdown(
    '<div class="hero"><h1>Campus Budget Tracker</h1>'
    '<p>Spend mindfully. Save consistently. Stay in control.</p></div>',
    unsafe_allow_html=True,
)

if page == "Overview":
    col_filter, col_spacer = st.columns([1, 3])
    with col_filter:
        selected_month = st.selectbox(
            "Reporting month",
            month_choices,
            index=month_choices.index(selected_month) if selected_month in month_choices else 0,
            format_func=month_label,
            key="overview_month",
        )
    month_df = transactions[transactions["month"] == selected_month] if not transactions.empty else pd.DataFrame()
    income = float(month_df.loc[month_df["tx_type"] == "Income", "amount"].sum()) if not month_df.empty else 0.0
    expenses = float(month_df.loc[month_df["tx_type"] == "Expense", "amount"].sum()) if not month_df.empty else 0.0
    balance = income - expenses
    savings_rate = (balance / income * 100) if income > 0 else 0

    cards = st.columns(4)
    with cards[0]: metric_card("TOTAL INCOME", money(income), "Money received", "#16845b")
    with cards[1]: metric_card("TOTAL EXPENSES", money(expenses), "Money spent", "#d45a55")
    with cards[2]: metric_card("NET BALANCE", money(balance), "Income minus expenses", "#315b9a" if balance >= 0 else "#d45a55")
    with cards[3]: metric_card("SAVINGS RATE", f"{savings_rate:.1f}%", "Of recorded income", "#16845b")

    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Spending by category")
        expense_df = month_df[month_df["tx_type"] == "Expense"] if not month_df.empty else pd.DataFrame()
        if not expense_df.empty:
            category_totals = expense_df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
            st.bar_chart(category_totals.set_index("category"), color="#5278bd")
        else:
            st.info("No expenses recorded for this month yet. Add a transaction to see your spending breakdown.")
    with right:
        st.subheader("Budget progress")
        budgets = load_budgets(selected_month)
        if budgets.empty:
            st.info("No budgets set for this month yet. Create category limits in Monthly budgets.")
        else:
            for _, budget in budgets.iterrows():
                spent = 0.0
                if not month_df.empty:
                    spent = float(month_df.loc[(month_df["tx_type"] == "Expense") & (month_df["category"] == budget["category"]), "amount"].sum())
                limit = float(budget["amount"])
                ratio = min(spent / limit, 1.0) if limit > 0 else 0.0
                st.markdown(f"**{budget['category']}** <span style='color:#7b879b'>· {money(spent)} / {money(limit)}</span>", unsafe_allow_html=True)
                st.progress(ratio)
                if limit > 0 and spent > limit:
                    st.caption(f"Over budget by {money(spent - limit)}")
    st.write("")
    st.subheader("Recent activity")
    if not month_df.empty:
        recent = month_df.head(6)[["tx_date", "tx_type", "category", "note", "amount"]].copy()
        recent["tx_date"] = recent["tx_date"].dt.strftime("%d %b %Y")
        recent["amount"] = recent.apply(lambda r: ("+" if r["tx_type"] == "Income" else "−") + money(r["amount"]), axis=1)
        recent.columns = ["Date", "Type", "Category", "Note", "Amount"]
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.caption("Your recent transactions will appear here.")

elif page == "Add transaction":
    st.subheader("Add a transaction")
    st.markdown('<p class="section-note">Record money coming in or going out.</p>', unsafe_allow_html=True)
    with st.form("transaction_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            tx_type = st.selectbox("Transaction type", ["Expense", "Income"])
            tx_date = st.date_input("Date", value=today, max_value=date(2100, 1, 1))
            amount = st.number_input("Amount (₹)", min_value=0.01, value=100.0, step=10.0, format="%.2f")
        with c2:
            if tx_type == "Expense":
                categories = ["Food", "Transport", "Education", "Mobile & Internet", "Shopping", "Entertainment", "Health", "Rent & Bills", "Other"]
            else:
                categories = ["Allowance", "Part-time job", "Scholarship", "Gift", "Refund", "Other"]
            category = st.selectbox("Category", categories)
            note = st.text_input("Note (optional)", placeholder="e.g. Lunch with friends")
        submitted = st.form_submit_button("Save transaction", type="primary", use_container_width=True)
        if submitted:
            with db_connection() as conn:
                conn.execute(
                    "INSERT INTO transactions (tx_date, tx_type, category, amount, note) VALUES (?, ?, ?, ?, ?)",
                    (tx_date.isoformat(), tx_type, category, float(amount), note.strip()),
                )
            st.success(f"{tx_type} of {money(float(amount))} saved.")
            st.rerun()

elif page == "Transactions":
    st.subheader("All transactions")
    st.markdown('<p class="section-note">Search, filter and export your records.</p>', unsafe_allow_html=True)
    if transactions.empty:
        st.info("No transactions yet. Add your first transaction to get started.")
    else:
        f1, f2, f3 = st.columns([1, 1, 1.3])
        with f1:
            type_filter = st.selectbox("Type", ["All", "Income", "Expense"])
        with f2:
            month_filter = st.selectbox("Month", ["All"] + month_choices, format_func=lambda x: "All months" if x == "All" else month_label(x))
        with f3:
            search_text = st.text_input("Search note or category", placeholder="Type to search...")
        filtered = transactions.copy()
        if type_filter != "All":
            filtered = filtered[filtered["tx_type"] == type_filter]
        if month_filter != "All":
            filtered = filtered[filtered["month"] == month_filter]
        if search_text.strip():
            term = search_text.strip().lower()
            filtered = filtered[
                filtered["category"].str.lower().str.contains(term, na=False)
                | filtered["note"].str.lower().str.contains(term, na=False)
            ]
        display = filtered[["id", "tx_date", "tx_type", "category", "note", "amount"]].copy()
        display["tx_date"] = display["tx_date"].dt.strftime("%d %b %Y")
        display["amount"] = display["amount"].map(money)
        display.columns = ["ID", "Date", "Type", "Category", "Note", "Amount"]
        st.dataframe(display, use_container_width=True, hide_index=True)
        csv_data = filtered.drop(columns=["month"], errors="ignore").to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇ Download filtered transactions (CSV)", data=csv_data, file_name="campus_budget_transactions.csv", mime="text/csv")
        st.divider()
        st.markdown("**Delete a transaction**")
        ids = filtered["id"].astype(int).tolist()
        if ids:
            delete_id = st.selectbox("Select transaction ID", ids)
            if st.button("Delete selected transaction", type="secondary"):
                with db_connection() as conn:
                    conn.execute("DELETE FROM transactions WHERE id = ?", (int(delete_id),))
                st.success("Transaction deleted.")
                st.rerun()

elif page == "About":
    st.subheader("About Campus Budget Tracker")
    st.markdown(
        """
        Campus Budget Tracker is a simple, local-first personal finance app designed
        to help students understand where their money goes and build healthier
        spending habits.

        **The goal:** make everyday budgeting easy without needing a complicated
        spreadsheet or sharing personal financial data with an online service.
        """
    )
    st.markdown("### What you can do")
    feature_cols = st.columns(2)
    with feature_cols[0]:
        st.markdown(
            """
            - **Track income and expenses** with dates, categories and notes.
            - **Understand your cash flow** with monthly income, spending,
              balance and savings-rate summaries.
            - **Set category budgets** and see how much of each limit you have used.
            """
        )
    with feature_cols[1]:
        st.markdown(
            """
            - **Find transactions quickly** using month, type and text filters.
            - **Export records to CSV** for your own spreadsheet analysis.
            - **Keep your data local** in a SQLite database on this computer.
            """
        )
    st.markdown("### Screenshots")
    st.caption("Interface previews below use illustrative sample transactions, not real personal financial data.")
    screenshot_dir = APP_DIR / "assets" / "screenshots"
    screenshot_tabs = st.tabs(["Dashboard", "Transactions", "Monthly budgets"])
    screenshot_files = ["dashboard.svg", "transactions.svg", "budgets.svg"]
    for tab, filename in zip(screenshot_tabs, screenshot_files):
        with tab:
            screenshot_path = screenshot_dir / filename
            if screenshot_path.exists():
                st.image(screenshot_path.read_text(encoding="utf-8"), use_container_width=True)
            else:
                st.info(f"Screenshot preview {filename} will appear here after the project assets are installed.")
    st.markdown("### Technology")
    st.markdown("**Python** · **Streamlit** · **SQLite** · **Pandas**")
    st.markdown("### Privacy")
    st.info(
        "Your transactions and budgets are stored in the local data/budget.db file. "
        "The app does not send your financial records to a remote service. "
        "Back up this file yourself and keep it out of public Git repositories."
    )
    st.markdown("### Run the project")
    st.code(
        "git clone https://github.com/VeerPol/campus-budget-tracker.git\\n"
        "cd campus-budget-tracker\\n"
        "pip install -r requirements.txt\\n"
        "streamlit run app.py",
        language="bash",
    )

elif page == "Monthly budgets":
    st.subheader("Monthly budgets")
    st.markdown('<p class="section-note">Set a spending limit for each category and track your progress.</p>', unsafe_allow_html=True)
    budget_month = st.date_input("Choose a month", value=date(today.year, today.month, 1), key="budget_month")
    month_key = budget_month.strftime("%Y-%m")
    expense_categories = ["Food", "Transport", "Education", "Mobile & Internet", "Shopping", "Entertainment", "Health", "Rent & Bills", "Other"]
    with st.form("budget_form"):
        category = st.selectbox("Expense category", expense_categories)
        limit = st.number_input("Monthly limit (₹)", min_value=0.0, value=1000.0, step=100.0)
        save_budget = st.form_submit_button("Save budget", type="primary")
        if save_budget:
            with db_connection() as conn:
                conn.execute(
                    "INSERT INTO budgets (month, category, amount) VALUES (?, ?, ?) "
                    "ON CONFLICT(month, category) DO UPDATE SET amount = excluded.amount",
                    (month_key, category, float(limit)),
                )
            st.success(f"Budget for {category} saved for {month_label(month_key)}.")
            st.rerun()

    budgets = load_budgets(month_key)
    st.divider()
    st.markdown(f"**Your limits for {month_label(month_key)}**")
    if budgets.empty:
        st.info("No category budgets set for this month.")
    else:
        month_tx = transactions[transactions["month"] == month_key] if not transactions.empty else pd.DataFrame()
        for _, budget in budgets.iterrows():
            spent = 0.0
            if not month_tx.empty:
                spent = float(month_tx.loc[(month_tx["tx_type"] == "Expense") & (month_tx["category"] == budget["category"]), "amount"].sum())
            limit_value = float(budget["amount"])
            ratio = min(spent / limit_value, 1.0) if limit_value > 0 else 0.0
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"**{budget['category']}** · {money(spent)} spent of {money(limit_value)}")
                st.progress(ratio)
                if limit_value > 0 and spent > limit_value:
                    st.caption(f"Exceeded by {money(spent - limit_value)}")
            with c2:
                if st.button("Remove", key=f"remove_budget_{int(budget['id'])}"):
                    with db_connection() as conn:
                        conn.execute("DELETE FROM budgets WHERE id = ?", (int(budget["id"]),))
                    st.rerun()

st.divider()
st.caption("Campus Budget Tracker · Local-first student finance tool · Amounts shown in Indian Rupees (₹)")
