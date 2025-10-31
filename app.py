# app.py
"""
Student Expense Manager (Single-file Streamlit app)
Glass Dark UI (Option A) with Categories, Add/View/Filter, Summary with Pie/Bar/Line,
Edit/Delete (simple index selection), CSV persistence.

Run:
    pip install streamlit pandas plotly
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime, timedelta

CSV_FILE = "expenses.csv"

DEFAULT_CATEGORIES = [
    "Food 🍔",
    "Travel 🚌",
    "Supplies 📚",
    "Rent 🏠",
    "Entertainment 🎬",
    "Health 💊",
    "College 🧑‍🎓",
    "Misc 🧾",
    "Other (Custom)"
]

# -------------------------
# Utility functions
# -------------------------
def init_csv():
    if not os.path.exists(CSV_FILE):
        df = pd.DataFrame(columns=["Date", "Category", "Amount", "Description"])
        df.to_csv(CSV_FILE, index=False)

def load_data():
    init_csv()
    df = pd.read_csv(CSV_FILE)
    # Ensure Date column is datetime
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    else:
        df["Date"] = pd.to_datetime(df["Date"].astype(str), errors="coerce")
    # Ensure Amount is float
    if "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    else:
        df["Amount"] = 0.0
    # Ensure Description and Category exist
    if "Description" not in df.columns:
        df["Description"] = ""
    if "Category" not in df.columns:
        df["Category"] = ""
    return df

def save_df(df):
    # Save with consistent date format
    df_to_save = df.copy()
    df_to_save["Date"] = pd.to_datetime(df_to_save["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_to_save.to_csv(CSV_FILE, index=False)

def add_row(date, category, amount, description=""):
    df = load_data()
    new_row = {
        "Date": pd.to_datetime(date),
        "Category": category,
        "Amount": float(amount),
        "Description": description
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_df(df)

def clear_data():
    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)
    init_csv()

def get_last_n_days(df, n):
    today = pd.to_datetime(datetime.now()).normalize()
    start = today - pd.Timedelta(days=n)
    return df[df["Date"] >= start]

def get_date_range(df, start_date, end_date):
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    return df[(df["Date"] >= start) & (df["Date"] <= end)]

# -------------------------
# UI: Glass Dark CSS
# -------------------------
def apply_glass_css():
    css = """
    <style>
    :root {
      --glass-bg: rgba(255,255,255,0.03);
      --glass-border: rgba(255,255,255,0.06);
      --accent: #60a5fa;
      --neon: rgba(96,165,250,0.15);
    }
    /* App background gradient */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(120deg,#071124, #0b1e2f);
        color: #e6eef8;
    }
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#071422,#0b1724);
        color: #cfe9ff;
    }
    /* Glass card */
    .section {
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        backdrop-filter: blur(6px) saturate(120%);
        -webkit-backdrop-filter: blur(6px) saturate(120%);
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 6px 20px rgba(2,6,23,0.6);
        margin-bottom: 18px;
    }
    /* Neon button */
    div.stButton > button {
        background: linear-gradient(90deg, rgba(96,165,250,1), rgba(59,130,246,1));
        color: white;
        border-radius: 8px;
        padding: 8px 12px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    /* Input fields */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stDateInput>div>div>input {
        background: rgba(255,255,255,0.02) !important;
        color: #e6eef8 !important;
    }
    /* Dataframe header dark */
    .stDataFrame table { color: #dbeafe; }
    /* Small captions */
    .muted { color: #9fb7d6; font-size:12px; }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# -------------------------
# App config & theme
# -------------------------
st.set_page_config(page_title="Student Expense Manager", page_icon="💰", layout="wide")

if "theme" not in st.session_state:
    st.session_state.theme = "glass_dark"  # fixed for Option A

apply_glass_css()

# Sidebar
st.sidebar.title("💼 Expense Manager")
st.sidebar.markdown("")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "➕ Add Expense", "📊 Summary", "🕓 Filter", "✏️ Edit / Delete", "📁 All Records"]
)

st.sidebar.markdown("---")
# Budget tracker
monthly_budget = st.sidebar.number_input("Monthly budget (₹)", min_value=0.0, value=0.0, step=100.0)
st.sidebar.caption("Set 0 to disable budget tracking")
st.sidebar.markdown("---")

# Download and clear controls
df_for_download = load_data()
csv_bytes = df_for_download.to_csv(index=False).encode("utf-8")
st.sidebar.download_button("⬇ Download CSV", csv_bytes, file_name="expenses.csv", mime="text/csv")

if st.sidebar.button("🧹 Clear all data"):
    if st.sidebar.checkbox("Confirm clear ALL data"):
        clear_data()
        st.experimental_rerun()

st.sidebar.markdown("### 📚 Tips")
st.sidebar.write("- Use Add to insert expenses\n- Use Filter to inspect ranges\n- Use Edit / Delete to modify entries")

# -------------------------
# Page: Dashboard
# -------------------------
if menu == "🏠 Dashboard":
    st.title("🏠 Dashboard")
    st.markdown('<div class="section">', unsafe_allow_html=True)
    st.write("Welcome — quick snapshot of your expenses.")
    st.markdown('</div>', unsafe_allow_html=True)

    df = load_data()
    st.markdown('<div class="section">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2,1,1])
    with col1:
        st.subheader("Recent transactions")
        if df.empty:
            st.info("No transactions yet — add one from Add Expense page.")
        else:
            st.dataframe(df.sort_values("Date", ascending=False).head(8).reset_index(drop=True), use_container_width=True)
    with col2:
        total = df["Amount"].sum() if not df.empty else 0.0
        st.metric("💰 Total Spent", f"₹{total:,.2f}")
        st.metric("🧾 Transactions", len(df))
    with col3:
        categories_used = df["Category"].nunique() if not df.empty else 0
        st.metric("📂 Categories", categories_used)
    st.markdown('</div>', unsafe_allow_html=True)

    # Budget tracker
    if monthly_budget > 0:
        st.markdown('<div class="section">', unsafe_allow_html=True)
        now = datetime.now()
        start_of_month = pd.to_datetime(datetime(now.year, now.month, 1))
        month_df = df[df["Date"] >= start_of_month] if not df.empty else pd.DataFrame(columns=df.columns)
        spent_month = month_df["Amount"].sum() if not month_df.empty else 0.0
        remain = monthly_budget - spent_month
        st.subheader("📊 Budget Tracker (This Month)")
        progress = min(max(spent_month / monthly_budget, 0.0), 1.0) if monthly_budget > 0 else 0.0
        st.progress(progress)
        st.write(f"Budget: ₹{monthly_budget:,.2f}")
        st.write(f"Spent: ₹{spent_month:,.2f}")
        if remain >= 0:
            st.success(f"Remaining: ₹{remain:,.2f}")
        else:
            st.error(f"Overspent by: ₹{abs(remain):,.2f}")
        st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Page: Add Expense
# -------------------------
elif menu == "➕ Add Expense":
    st.title("➕ Add Expense")
    st.markdown('<div class="section">', unsafe_allow_html=True)

    with st.form("add_form", clear_on_submit=True):
        date = st.date_input("Date", datetime.now())
        category_choice = st.selectbox("Category", DEFAULT_CATEGORIES)
        custom_category = ""
        if category_choice == "Other (Custom)":
            custom_category = st.text_input("Enter custom category", "")
        amount = st.number_input("Amount (₹)", min_value=0.0, value=0.0, step=10.0, format="%.2f")
        description = st.text_input("Description (optional)")
        submitted = st.form_submit_button("Save Expense")

        if submitted:
            category_final = custom_category.strip() if custom_category.strip() else category_choice
            if amount <= 0:
                st.warning("Enter an amount greater than 0.")
            else:
                add_row(date, category_final, amount, description)
                st.success("✅ Expense saved!")
                st.experimental_rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Page: Summary
# -------------------------
elif menu == "📊 Summary":
    st.title("📊 Summary & Insights")
    st.markdown('<div class="section">', unsafe_allow_html=True)

    df = load_data()
    if df.empty:
        st.info("No data to summarize yet.")
    else:
        total_all = df["Amount"].sum()
        # safe guards for idxmax/idxmin
        cat_sum_all = df.groupby("Category")["Amount"].sum()
        most_cat = cat_sum_all.idxmax() if not cat_sum_all.empty else "N/A"
        least_cat = cat_sum_all.idxmin() if not cat_sum_all.empty else "N/A"
        avg_daily = df.groupby(df["Date"].dt.date)["Amount"].sum().mean() if not df.empty else 0.0

        st.metric("💰 Total Spent", f"₹{total_all:,.2f}")
        st.write(f"🏆 Most spent category: *{most_cat}*")
        st.write(f"💡 Least spent category: *{least_cat}*")
        st.write(f"📉 Average daily spend: ₹{avg_daily:.2f}")

        # Aggregate by category
        cat_sum = cat_sum_all.reset_index().rename(columns={"Amount": "Amount"})
        if not cat_sum.empty:
            fig_pie = px.pie(cat_sum, names="Category", values="Amount",
                             title="Spending Distribution (All Time)")
            st.plotly_chart(fig_pie, use_container_width=True)

            fig_bar = px.bar(cat_sum.sort_values("Amount", ascending=False), x="Category", y="Amount",
                             title="Amount per Category", labels={"Amount":"Amount (₹)"})
            fig_bar.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_bar, use_container_width=True)

        # Monthly trend line
        df_month = df.copy()
        df_month = df_month.dropna(subset=["Date"])
        if not df_month.empty:
            df_month["Month"] = df_month["Date"].dt.to_period("M").astype(str)
            month_sum = df_month.groupby("Month")["Amount"].sum().reset_index()
            # ensure chronological order
            month_sum = month_sum.sort_values("Month")
            line_fig = px.line(month_sum, x="Month", y="Amount", title="📈 Monthly Spending Trend", markers=True)
            st.plotly_chart(line_fig, use_container_width=True)
        else:
            st.info("No dated data to plot monthly trend yet.")

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Page: Filter (Last N days or custom range)
# -------------------------
elif menu == "🕓 Filter":
    st.title("🔎 Filter & Explore")
    st.markdown('<div class="section">', unsafe_allow_html=True)

    df = load_data()
    filter_mode = st.radio("Filter Mode", ["Last N days", "Custom Date Range"], index=0)
    if df.empty:
        st.info("No data available.")
    else:
        if filter_mode == "Last N days":
            n = st.slider("Last N days", min_value=1, max_value=365, value=7)
            filtered = get_last_n_days(df, n)
        else:
            col_start, col_end = st.columns(2)
            with col_start:
                start_d = st.date_input("Start date", datetime.now() - timedelta(days=30))
            with col_end:
                end_d = st.date_input("End date", datetime.now())
            if start_d > end_d:
                st.error("Start date must be before end date.")
                filtered = pd.DataFrame(columns=df.columns)
            else:
                filtered = get_date_range(df, start_d, end_d)

        if filtered.empty:
            st.warning("No transactions in selected range.")
        else:
            st.write(f"Showing {len(filtered)} transactions")
            st.dataframe(filtered.sort_values("Date", ascending=False).reset_index(drop=True), use_container_width=True)

            # Charts for filtered range
            cat_sum = filtered.groupby("Category")["Amount"].sum().reset_index()
            if not cat_sum.empty:
                fig_pie_f = px.pie(cat_sum, names="Category", values="Amount", title="Distribution (Filtered)")
                fig_bar_f = px.bar(cat_sum.sort_values("Amount", ascending=False), x="Category", y="Amount",
                                   title="Amount per Category (Filtered)")
                st.plotly_chart(fig_pie_f, use_container_width=True)
                st.plotly_chart(fig_bar_f, use_container_width=True)

            st.info(f"Total in range: ₹{filtered['Amount'].sum():,.2f}")

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Page: Edit / Delete (Simple index selection)
# -------------------------
elif menu == "✏️ Edit / Delete":
    st.title("✏️ Edit or Delete Transactions")
    st.markdown('<div class="section">', unsafe_allow_html=True)

    df = load_data()

    if df.empty:
        st.info("No records available to modify.")
    else:
        # Prepare display frame with original index preserved
        df_display = df.reset_index().rename(columns={"index": "orig_index"})
        df_display = df_display.sort_values("Date", ascending=False).reset_index(drop=True)
        st.write("Table (use row number below to select a record):")
        st.dataframe(df_display.reset_index().rename(columns={"index": "row_no"}), use_container_width=True)

        max_row = len(df_display) - 1
        row_index = st.number_input("Enter Row Number to Modify (row_no)", min_value=0, max_value=max_row, value=0, step=1)
        selected_row = df_display.loc[row_index]

        st.markdown("**Selected Record:**")
        st.write(selected_row[["Date", "Category", "Amount", "Description"]])

        col1, col2 = st.columns(2)

        with col1:
            if st.button("❌ Delete This Entry"):
                orig_idx = int(selected_row["orig_index"])
                df2 = df.drop(index=orig_idx).reset_index(drop=True)
                save_df(df2)
                st.success("Deleted Successfully!")
                st.experimental_rerun()

        with col2:
            # Pre-fill edit fields
            edit_date = st.date_input("Edit Date", value=pd.to_datetime(selected_row["Date"]).date())
            edit_category = st.selectbox("Edit Category", DEFAULT_CATEGORIES, index=DEFAULT_CATEGORIES.index(selected_row["Category"]) if selected_row["Category"] in DEFAULT_CATEGORIES else len(DEFAULT_CATEGORIES)-1)
            edit_custom = ""
            if edit_category == "Other (Custom)":
                edit_custom = st.text_input("Custom Category", value=(selected_row["Category"] if selected_row["Category"] not in DEFAULT_CATEGORIES else ""))

            edit_amount = st.number_input("Edit Amount (₹)", min_value=0.0, value=float(selected_row["Amount"]), step=10.0, format="%.2f")
            edit_description = st.text_input("Edit Description", value=str(selected_row["Description"]))

            if st.button("💾 Save Changes"):
                orig_idx = int(selected_row["orig_index"])
                df.at[orig_idx, "Date"] = pd.to_datetime(edit_date)
                df.at[orig_idx, "Category"] = edit_custom.strip() if (edit_category == "Other (Custom)" and edit_custom.strip()) else edit_category
                df.at[orig_idx, "Amount"] = float(edit_amount)
                df.at[orig_idx, "Description"] = edit_description
                save_df(df)
                st.success("Record Updated Successfully!")
                st.experimental_rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Page: All Records
# -------------------------
elif menu == "📁 All Records":
    st.title("📂 All Transactions")
    st.markdown('<div class="section">', unsafe_allow_html=True)

    df = load_data()
    if df.empty:
        st.info("No transactions yet.")
    else:
        st.dataframe(df.sort_values("Date", ascending=False).reset_index(drop=True), use_container_width=True)

        csv_bytes2 = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Download CSV", csv_bytes2, file_name="expenses.csv", mime="text/csv")

        if st.button("🧹 Clear all data (shortcut)"):
            if st.checkbox("Confirm clear ALL data here"):
                clear_data()
                st.success("All data cleared.")
                st.experimental_rerun()

    st.markdown('</div>', unsafe_allow_html=True)
