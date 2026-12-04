
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Customer Shopping Analytics",
    page_icon="🛍️",
    layout="wide"
)

# ================= CUSTOM DESIGN =================
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background-color: #1c2333;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30394d;
}
h1, h2, h3 {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

# ================= LOAD DATA =================
@st.cache_data
def load_data():
    return pd.read_csv("data/shopping_trends.csv")

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# ================= TITLE =================
st.title("🛍️ Customer Shopping Behaviour Analysis")
st.caption("Advanced Retail Analytics | Python • Pandas • Streamlit • Plotly")
st.markdown("---")

# ================= SIDEBAR FILTERS =================
st.sidebar.title("🎛️ Dashboard Filters")

categories = sorted(df["Category"].dropna().unique())
genders = sorted(df["Gender"].dropna().unique())
seasons = sorted(df["Season"].dropna().unique())

selected_category = st.sidebar.multiselect(
    "Product Category",
    categories,
    default=categories
)

selected_gender = st.sidebar.multiselect(
    "Gender",
    genders,
    default=genders
)

selected_season = st.sidebar.multiselect(
    "Shopping Season",
    seasons,
    default=seasons
)

subscription_options = sorted(
    df["Subscription Status"].dropna().unique()
)

selected_subscription = st.sidebar.multiselect(
    "Subscription Status",
    subscription_options,
    default=subscription_options
)

# Apply filters
filtered_df = df[
    (df["Category"].isin(selected_category)) &
    (df["Gender"].isin(selected_gender)) &
    (df["Season"].isin(selected_season)) &
    (df["Subscription Status"].isin(selected_subscription))
].copy()

if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# ================= KPI METRICS =================
st.subheader("📊 Business Overview")

total_revenue = filtered_df["Purchase Amount (USD)"].sum()
total_customers = filtered_df["Customer ID"].nunique()
total_transactions = len(filtered_df)
average_purchase = filtered_df["Purchase Amount (USD)"].mean()
average_rating = filtered_df["Review Rating"].mean()

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Revenue", f"${total_revenue:,.0f}")
c2.metric("Customers", f"{total_customers:,}")
c3.metric("Transactions", f"{total_transactions:,}")
c4.metric("Average Purchase", f"${average_purchase:,.2f}")
c5.metric("Average Rating", f"{average_rating:.2f}/5")

st.markdown("---")

# ================= REVENUE ANALYSIS =================
st.subheader("💰 Revenue Analysis")

col1, col2 = st.columns(2)

with col1:
    category_revenue = (
        filtered_df.groupby("Category")["Purchase Amount (USD)"]
        .sum().reset_index()
        .sort_values("Purchase Amount (USD)", ascending=False)
    )

    fig1 = px.bar(
        category_revenue,
        x="Category",
        y="Purchase Amount (USD)",
        color="Category",
        title="Revenue by Product Category",
        text_auto=".2s"
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    season_revenue = (
        filtered_df.groupby("Season")["Purchase Amount (USD)"]
        .sum().reset_index()
    )

    fig2 = px.pie(
        season_revenue,
        names="Season",
        values="Purchase Amount (USD)",
        hole=0.45,
        title="Revenue Distribution by Season"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ================= PRODUCT ANALYSIS =================
st.subheader("🛒 Product Performance")

col1, col2 = st.columns(2)

with col1:
    top_products = (
        filtered_df["Item Purchased"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    top_products.columns = ["Product", "Purchases"]

    fig3 = px.bar(
        top_products.sort_values("Purchases"),
        x="Purchases",
        y="Product",
        orientation="h",
        title="Top 10 Most Purchased Products",
        color="Purchases"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    category_rating = (
        filtered_df.groupby("Category")["Review Rating"]
        .mean().reset_index()
    )

    fig4 = px.bar(
        category_rating,
        x="Category",
        y="Review Rating",
        color="Category",
        title="Average Product Rating by Category"
    )
    st.plotly_chart(fig4, use_container_width=True)

# ================= CUSTOMER ANALYSIS =================
st.subheader("👥 Customer Behaviour")

col1, col2 = st.columns(2)

with col1:
    fig5 = px.histogram(
        filtered_df,
        x="Age",
        nbins=20,
        title="Customer Age Distribution",
        color_discrete_sequence=["#636EFA"]
    )
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    age_df = filtered_df.copy()
    age_df["Age Group"] = pd.cut(
        age_df["Age"],
        bins=[0, 20, 30, 40, 50, 60, 100],
        labels=["Under 20", "20-30", "31-40", "41-50", "51-60", "60+"]
    )

    age_sales = (
        age_df.groupby("Age Group", observed=False)
        ["Purchase Amount (USD)"].sum()
        .reset_index()
    )

    fig6 = px.bar(
        age_sales,
        x="Age Group",
        y="Purchase Amount (USD)",
        color="Age Group",
        title="Revenue by Customer Age Group"
    )
    st.plotly_chart(fig6, use_container_width=True)

# ================= GENDER & SUBSCRIPTION =================
st.subheader("📌 Customer Segmentation")

col1, col2 = st.columns(2)

with col1:
    gender_data = filtered_df["Gender"].value_counts().reset_index()
    gender_data.columns = ["Gender", "Customers"]

    fig7 = px.pie(
        gender_data,
        names="Gender",
        values="Customers",
        hole=0.4,
        title="Customer Distribution by Gender"
    )
    st.plotly_chart(fig7, use_container_width=True)

with col2:
    subscription_data = filtered_df[
        "Subscription Status"
    ].value_counts().reset_index()

    subscription_data.columns = ["Subscription", "Customers"]

    fig8 = px.bar(
        subscription_data,
        x="Subscription",
        y="Customers",
        color="Subscription",
        title="Subscription Status Distribution"
    )
    st.plotly_chart(fig8, use_container_width=True)

# ================= DISCOUNT ANALYSIS =================
st.subheader("🏷️ Discount Analysis")

col1, col2 = st.columns(2)

with col1:
    discount_data = (
        filtered_df.groupby("Discount Applied")
        ["Purchase Amount (USD)"].mean()
        .reset_index()
    )

    fig9 = px.bar(
        discount_data,
        x="Discount Applied",
        y="Purchase Amount (USD)",
        color="Discount Applied",
        title="Average Purchase Amount by Discount Status"
    )
    st.plotly_chart(fig9, use_container_width=True)

with col2:
    promo_data = filtered_df["Promo Code Used"].value_counts().reset_index()
    promo_data.columns = ["Promo Code Used", "Transactions"]

    fig10 = px.pie(
        promo_data,
        names="Promo Code Used",
        values="Transactions",
        hole=0.4,
        title="Promotional Code Usage"
    )
    st.plotly_chart(fig10, use_container_width=True)

# ================= PAYMENT ANALYSIS =================
st.subheader("💳 Payment & Shopping Frequency")

col1, col2 = st.columns(2)

with col1:
    payment_data = filtered_df["Payment Method"].value_counts().reset_index()
    payment_data.columns = ["Payment Method", "Transactions"]

    fig11 = px.bar(
        payment_data,
        x="Payment Method",
        y="Transactions",
        color="Payment Method",
        title="Popular Payment Methods"
    )
    st.plotly_chart(fig11, use_container_width=True)

with col2:
    frequency_data = (
        filtered_df["Frequency of Purchases"]
        .value_counts()
        .reset_index()
    )
    frequency_data.columns = ["Frequency", "Customers"]

    fig12 = px.pie(
        frequency_data,
        names="Frequency",
        values="Customers",
        hole=0.4,
        title="Shopping Frequency Distribution"
    )
    st.plotly_chart(fig12, use_container_width=True)

# ================= DATA EXPLORER =================
st.markdown("---")
st.subheader("📋 Detailed Data Explorer")

with st.expander("View complete filtered dataset"):
    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Data",
        data=csv,
        file_name="customer_shopping_analysis.csv",
        mime="text/csv"
    )

# ================= DATA QUALITY =================
with st.expander("Dataset Quality Report"):
    q1, q2, q3 = st.columns(3)
    q1.metric("Missing Values", int(df.isnull().sum().sum()))
    q2.metric("Duplicate Records", int(df.duplicated().sum()))
    q3.metric("Total Columns", df.shape[1])

    st.write("Missing values by column:")
    st.dataframe(df.isnull().sum().rename("Missing Values"))


# ================= BUSINESS INSIGHTS =================

st.markdown("---")
st.header("💡 Automated Business Insights")

# 1. Best performing category
category_revenue = filtered_df.groupby("Category")[
    "Purchase Amount (USD)"
].sum()

best_category = category_revenue.idxmax()

# 2. Most purchased product
best_product = filtered_df["Item Purchased"].value_counts().idxmax()

# 3. Highest spending age group
insight_df = filtered_df.copy()

insight_df["Age Group"] = pd.cut(
    insight_df["Age"],
    bins=[0, 20, 30, 40, 50, 60, 100],
    labels=["Under 20", "20-30", "31-40", "41-50", "51-60", "60+"]
)

age_revenue = insight_df.groupby(
    "Age Group", observed=False
)["Purchase Amount (USD)"].sum()

best_age_group = age_revenue.idxmax()

# 4. Most popular payment method
best_payment = filtered_df["Payment Method"].value_counts().idxmax()

# 5. Discount comparison
discount_comparison = filtered_df.groupby(
    "Discount Applied"
)["Purchase Amount (USD)"].mean()

# Display insights
col1, col2 = st.columns(2)

with col1:
    st.success(f"🏆 Highest revenue category: {best_category}")
    st.info(f"🛍️ Most purchased product: {best_product}")
    st.info(f"👥 Highest revenue age group: {best_age_group}")

with col2:
    st.success(f"💳 Most popular payment method: {best_payment}")

    st.write("**Average purchase by discount status:**")
    st.dataframe(discount_comparison.reset_index())

st.caption(
    "Insights are calculated dynamically from the currently selected filters. "
    "Revenue and purchase amount are not the same as profit."
)

# ================= ADVANCED DATA ANALYSIS =================

st.markdown("---")
st.header("📈 Advanced Data Science Analysis")

# 1. Customer spending by gender
st.subheader("Customer Spending by Gender")

gender_spending = filtered_df.groupby("Gender")[
    "Purchase Amount (USD)"
].mean().reset_index()

fig13 = px.bar(
    gender_spending,
    x="Gender",
    y="Purchase Amount (USD)",
    color="Gender",
    title="Average Spending by Gender",
    text_auto=".2f"
)

st.plotly_chart(fig13, use_container_width=True)

# 2. Product revenue and purchase count
st.subheader("Product Performance Analysis")

product_analysis = filtered_df.groupby("Item Purchased").agg(
    Total_Revenue=("Purchase Amount (USD)", "sum"),
    Total_Purchases=("Customer ID", "count"),
    Average_Rating=("Review Rating", "mean")
).reset_index()

product_analysis = product_analysis.sort_values(
    "Total_Revenue", ascending=False
)

st.dataframe(
    product_analysis.head(10),
    use_container_width=True
)

# 3. Discount effectiveness
st.subheader("Discount vs Non-Discount Purchases")

discount_analysis = filtered_df.groupby("Discount Applied").agg(
    Average_Purchase=("Purchase Amount (USD)", "mean"),
    Total_Purchases=("Customer ID", "count")
).reset_index()

fig14 = px.bar(
    discount_analysis,
    x="Discount Applied",
    y="Average_Purchase",
    color="Discount Applied",
    title="Average Purchase Amount: Discount Comparison",
    text_auto=".2f"
)

st.plotly_chart(fig14, use_container_width=True)

# 4. Customer age and spending relationship
st.subheader("Age vs Purchase Amount")

fig15 = px.scatter(
    filtered_df,
    x="Age",
    y="Purchase Amount (USD)",
    color="Gender",
    title="Customer Age vs Purchase Amount",
    hover_data=["Category", "Item Purchased"]
)

st.plotly_chart(fig15, use_container_width=True)

# 5. Shopping frequency analysis
st.subheader("Shopping Frequency vs Spending")

frequency_spending = filtered_df.groupby(
    "Frequency of Purchases"
).agg(
    Average_Spending=("Purchase Amount (USD)", "mean"),
    Total_Customers=("Customer ID", "count")
).reset_index()

st.dataframe(frequency_spending, use_container_width=True)


# ================= PROJECT SUMMARY =================

st.markdown("---")
st.header("📌 Project Summary")

st.write("""
This project analyses customer shopping behaviour using Python,
Pandas, NumPy, and Streamlit.

The dashboard explores customer demographics, product preferences,
purchase amounts, seasonal shopping patterns, payment methods,
discount usage, and customer ratings.

The objective is to identify shopping trends and generate
data-driven business insights.
""")

# Download product analysis
st.subheader("📥 Download Analysis Reports")

summary_data = filtered_df.groupby("Category").agg(
    Total_Revenue=("Purchase Amount (USD)", "sum"),
    Average_Purchase=("Purchase Amount (USD)", "mean"),
    Total_Transactions=("Customer ID", "count"),
    Average_Rating=("Review Rating", "mean")
).reset_index()

st.download_button(
    label="Download Category Analysis CSV",
    data=summary_data.to_csv(index=False).encode("utf-8"),
    file_name="category_analysis.csv",
    mime="text/csv"
)

st.download_button(
    label="Download Complete Filtered Dataset",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_customer_data.csv",
    mime="text/csv"
)


# ================= FOOTER =================
st.markdown("---")
st.caption(
    "Customer Shopping Behaviour Analysis | "
    "Built with Python, Pandas, Streamlit and Plotly"
)
