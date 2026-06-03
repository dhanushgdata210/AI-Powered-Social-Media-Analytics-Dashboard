# ==========================================
# AI-Powered Social Media Analytics Dashboard
# ==========================================
import streamlit as st
import pandas as pd
import altair as alt

# Streamlit Page Setup
st.set_page_config(
    page_title="AI Social Media Analytics",
    page_icon="📊",
    layout="wide"
)

# ---- Load Data ----
@st.cache_data
def load_data():
    df = pd.read_csv("data/processed_mock.csv", parse_dates=["created_at"])
    # ✅ Convert the date column right here inside the function
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df

# Call the function and assign to df
df = load_data()

# ---- Title ----
st.title("📊 AI-Powered Social Media Analytics Dashboard")
st.caption("Real-time insights from mock social media data using AI sentiment analysis (TextBlob/VADER).")

# ---- Sidebar Filters ----
st.sidebar.header("🔍 Filter Options")
selected_platform = st.sidebar.multiselect(
    "Select Platform(s):", options=df["platform"].unique(), default=list(df["platform"].unique())
)
selected_sentiment = st.sidebar.multiselect(
    "Select Sentiment(s):", options=df["sentiment_label"].unique(), default=list(df["sentiment_label"].unique())
)
date_range = st.sidebar.date_input(
    "Select Date Range:", [df["date"].min(), df["date"].max()]
)

# ---- Filter Data ----
df_filtered = df[
    (df["platform"].isin(selected_platform)) &
    (df["sentiment_label"].isin(selected_sentiment)) &
    (df["date"].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
]

# ---- Top Metrics ----
total_posts = len(df_filtered)
avg_engagement = df_filtered["engagement_rate"].mean()
avg_sentiment = df_filtered["sentiment_score"].mean()
unique_users = df_filtered["username"].nunique()

col1, col2, col3, col4 = st.columns(4)
col1.metric("📝 Total Posts", total_posts)
col2.metric("⭐ Avg Engagement Rate", f"{avg_engagement:.3f}")
col3.metric("💬 Avg Sentiment Score", f"{avg_sentiment:.3f}")
col4.metric("👥 Unique Users", unique_users)

st.markdown("---")

# ---- Charts Section ----
st.subheader("📈 Visual Analytics")

# Sentiment Distribution
sent_counts = df_filtered["sentiment_label"].value_counts().reset_index()
sent_counts.columns = ["Sentiment", "Count"]
chart1 = alt.Chart(sent_counts).mark_arc(innerRadius=60).encode(
    theta="Count",
    color="Sentiment",
    tooltip=["Sentiment", "Count"]
).properties(title="Sentiment Distribution")

# Engagement by Platform
chart2 = alt.Chart(df_filtered).mark_bar().encode(
    x=alt.X("platform:N", title="Platform"),
    y=alt.Y("engagement:Q", title="Total Engagement", aggregate="sum"),
    color="platform:N",
    tooltip=["platform", "engagement"]
).properties(title="Engagement by Platform")

# Engagement Over Time
eng_over_time = df_filtered.groupby("date", as_index=False)["engagement"].sum()
chart3 = alt.Chart(eng_over_time).mark_line(point=True, color="#4E79A7").encode(
    x="date:T",
    y="engagement:Q",
    tooltip=["date", "engagement"]
).properties(title="Engagement Over Time")

colA, colB = st.columns([1, 1])
colA.altair_chart(chart1, use_container_width=True)
colB.altair_chart(chart2, use_container_width=True)
st.altair_chart(chart3, use_container_width=True)

st.markdown("---")

# ---- Top Posts Table ----
st.subheader("🏆 Top 10 Engaging Posts")
top_posts = df_filtered.sort_values("engagement_rate", ascending=False).head(10)
st.dataframe(top_posts[[
    "platform", "username", "post_text", "likes", "comments", "shares",
    "engagement_rate", "sentiment_label"
]])

# ---- Download Section ----
st.download_button(
    "⬇ Download Filtered Data as CSV",
    data=df_filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_social_media_data.csv",
    mime="text/csv"
)

st.caption("Built with ❤ using Streamlit + Pandas + Altair")