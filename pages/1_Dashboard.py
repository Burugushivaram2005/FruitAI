
import streamlit as st
import auth
import pandas as pd

# ==========================================
# INITIALIZATION
# ==========================================

auth.init_db()

# ==========================================
# SAME FRUITAI THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #F5F2E8;
    color: #142D26;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #142D26;
}

.subtitle {
    color: #527466;
    font-size: 16px;
}

[data-testid="stSidebar"] {
    background: #142D26;
}

[data-testid="stSidebar"] * {
    color: #F5F2E8;
}

div.stButton > button {
    background: #236B50;
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background: #174B38;
    color: white;
    border: 1px solid #A7F3D0;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #D7E6DC;
}

div.stDownloadButton > button {
    background: #236B50;
    color: white;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
    width: 100%;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOGIN CHECK
# ==========================================

if not st.session_state.get("logged_in", False):
    st.warning("Please login through the main FruitAI app first.")
    st.stop()

user = st.session_state.user

# ==========================================
# DASHBOARD HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📊 FruitAI Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="subtitle">Welcome, {user["username"]}! '
    'Your personal prediction overview.</div>',
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# FETCH PREDICTION HISTORY
# ==========================================

records = auth.get_prediction_history(user["id"])

if records:

    df = pd.DataFrame(
        records,
        columns=["Fruit", "Condition", "Confidence", "Time"]
    )

    df["Confidence"] = pd.to_numeric(df["Confidence"])

    total = len(df)

    fresh = (df["Condition"] == "Fresh").sum()
    rotten = (df["Condition"] == "Rotten").sum()
    formalin = (df["Condition"] == "Formalin-mixed").sum()

    avg_confidence = df["Confidence"].mean() * 100

    # ======================================
    # OVERALL STATISTICS
    # ======================================

    st.subheader("📈 Overall Statistics")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Predictions", total)
    c2.metric("Fresh", int(fresh))
    c3.metric("Rotten", int(rotten))
    c4.metric("Average Confidence", f"{avg_confidence:.2f}%")

    st.divider()

    # ======================================
    # FRUIT-WISE ANALYTICS
    # ======================================

    st.subheader("🍎 Fruit-wise Predictions")

    fruit_order = [
        "Apple", "Banana", "Grape", "Mango", "Orange"
    ]

    fruit_counts = (
        df["Fruit"]
        .value_counts()
        .reindex(fruit_order, fill_value=0)
    )

    fruit_df = pd.DataFrame({
        "Fruit": fruit_counts.index,
        "Predictions": fruit_counts.values
    })

    st.bar_chart(
        fruit_df.set_index("Fruit")
    )

    st.divider()

    # ======================================
    # CONDITION-WISE ANALYTICS
    # ======================================

    st.subheader("🧪 Condition-wise Predictions")

    condition_order = [
        "Fresh", "Rotten", "Formalin-mixed"
    ]

    condition_counts = (
        df["Condition"]
        .value_counts()
        .reindex(condition_order, fill_value=0)
    )

    condition_df = pd.DataFrame({
        "Condition": condition_counts.index,
        "Predictions": condition_counts.values
    })

    st.bar_chart(
        condition_df.set_index("Condition")
    )

    st.divider()

    # ======================================
    # RECENT PREDICTIONS
    # ======================================

    st.subheader("📋 Recent Prediction Records")

    recent_df = df.head(10).copy()

    recent_df["Confidence"] = (
        recent_df["Confidence"] * 100
    ).round(2).astype(str) + "%"

    st.dataframe(
        recent_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No predictions found yet. "
        "Go to Disease Detection and upload a fruit image."
    )

st.divider()

st.caption(
    "FruitAI | CNN-Based Fruit Condition Classification | "
    "Academic AI & ML Project"
)
