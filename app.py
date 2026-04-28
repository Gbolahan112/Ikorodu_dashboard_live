import streamlit as st
import pandas as pd

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(page_title="Ikorodu E-commerce Dashboard", layout="wide")

st.title("🛒 Ikorodu E-commerce Intelligence Dashboard")
st.markdown("Analyze business performance, identify opportunities, and drive growth using real data.")

# ---------------- LOAD DATA ---------------- #

@st.cache_data
def load_data():
    return pd.read_csv("ikorodu_ecommerce.csv")  

df = load_data()

# ---------------- SIDEBAR FILTERS ---------------- #

st.sidebar.header("🔎 Filters")

min_rating = st.sidebar.slider("Minimum Rating", 0.0, 5.0, 3.0, 0.1)
search = st.sidebar.text_input("Search Business")

cities = df["city"].dropna().unique() if "city" in df.columns else []
selected_city = st.sidebar.selectbox("Select City", ["All"] + list(cities))

# ---------------- APPLY FILTERS ---------------- #

filtered_df = df.copy()

if "totalScore" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["totalScore"] >= min_rating]

if search and "title" in filtered_df.columns:
    filtered_df = filtered_df[
        filtered_df["title"].str.contains(search, case=False, na=False)
    ]

if selected_city != "All" and "city" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["city"] == selected_city]

# ---------------- KPIs ---------------- #

col1, col2, col3 = st.columns(3)

col1.metric("📍 Total Businesses", len(filtered_df))

if "totalScore" in filtered_df.columns and not filtered_df.empty:
    col2.metric("⭐ Average Rating", round(filtered_df["totalScore"].mean(), 2))
    col3.metric("🏆 Highest Rating", filtered_df["totalScore"].max())
else:
    col2.metric("⭐ Average Rating", "N/A")
    col3.metric("🏆 Highest Rating", "N/A")

# ---------------- TABLE ---------------- #

st.subheader("📊 Business Data")

cols = [col for col in ["title", "totalScore", "reviewsCount", "street", "city"] if col in filtered_df.columns]
st.dataframe(filtered_df[cols], use_container_width=True)

# ---------------- TOP BUSINESSES ---------------- #

st.subheader("🏆 Top Performing Businesses")

if "totalScore" in filtered_df.columns and not filtered_df.empty:
    top = filtered_df.sort_values(by="totalScore", ascending=False).head(10)
    top_cols = [col for col in ["title", "totalScore", "reviewsCount"] if col in top.columns]
    st.dataframe(top[top_cols], use_container_width=True)

# ---------------- CATEGORY INSIGHT ---------------- #

st.subheader("📦 Business Categories")

if "categoryName" in filtered_df.columns and not filtered_df.empty:
    category_counts = filtered_df["categoryName"].value_counts().head(10)
    st.bar_chart(category_counts)

# ---------------- INSIGHTS ---------------- #

st.subheader("🧠 Key Insights")

if "totalScore" in filtered_df.columns and not filtered_df.empty:
    avg = filtered_df["totalScore"].mean()

    if avg >= 4:
        st.write("• Most businesses are performing well overall.")
    else:
        st.write("• Many businesses have room for improvement.")

    low = filtered_df[filtered_df["totalScore"] < 3.5]
    st.write(f"• {len(low)} businesses are underperforming (rating < 3.5).")

if "city" in filtered_df.columns and not filtered_df.empty:
    try:
        top_city = filtered_df["city"].mode()[0]
        st.write(f"• Highest business concentration in: {top_city}")
    except:
        pass

# ---------------- LEAD SCORING SYSTEM ---------------- #

st.subheader("💰 Smart Business Opportunities (Ranked Leads)")

if "totalScore" in filtered_df.columns and "reviewsCount" in filtered_df.columns and not filtered_df.empty:

    def calculate_score(row):
        rating_score = (5 - row["totalScore"]) * 20
        review_score = max(0, (50 - row["reviewsCount"]))
        return round(rating_score + review_score, 2)

    filtered_df["opportunityScore"] = filtered_df.apply(calculate_score, axis=1)

    leads = filtered_df.sort_values(by="opportunityScore", ascending=False).head(50)

    st.write(f"🔎 Top {len(leads)} high-priority leads identified")

    lead_cols = [col for col in ["title", "totalScore", "reviewsCount", "city", "opportunityScore"] if col in leads.columns]
    st.dataframe(leads[lead_cols], use_container_width=True)

    csv = leads.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download High-Value Leads",
        csv,
        "ikorodu_top_leads.csv",
        "text/csv"
    )

# ---------------- HIGH VALUE TARGETS ---------------- #

st.subheader("🔥 High-Potential Businesses")

if "totalScore" in filtered_df.columns and "reviewsCount" in filtered_df.columns and not filtered_df.empty:

    high_value = filtered_df[
        (filtered_df["totalScore"] >= 4.0) &
        (filtered_df["reviewsCount"] > 100)
    ]

    st.write(f"🚀 {len(high_value)} high-performing businesses")

    hv_cols = [col for col in ["title", "totalScore", "reviewsCount", "city"] if col in high_value.columns]
    st.dataframe(high_value[hv_cols], use_container_width=True)