
import streamlit as st
import auth
import pandas as pd

# ==========================================
# INITIALIZATION
# ==========================================

auth.init_db()

# ==========================================
# FRUITAI THEME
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

div.stButton > button,
div.stDownloadButton > button {
    background: #236B50;
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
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
# PAGE HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📁 Prediction History</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'View, filter and download your saved fruit predictions.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# FETCH USER HISTORY
# ==========================================

records = auth.get_prediction_history(user["id"])

if records:

    df = pd.DataFrame(
        records,
        columns=[
            "Fruit",
            "Condition",
            "Confidence",
            "Prediction Time"
        ]
    )

    df["Confidence"] = pd.to_numeric(df["Confidence"])

    # ======================================
    # SUMMARY
    # ======================================

    st.subheader("📊 Prediction Summary")

    total = len(df)

    fresh = (df["Condition"] == "Fresh").sum()
    rotten = (df["Condition"] == "Rotten").sum()
    formalin = (df["Condition"] == "Formalin-mixed").sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Predictions", total)
    c2.metric("Fresh", int(fresh))
    c3.metric("Rotten", int(rotten))
    c4.metric("Formalin-mixed", int(formalin))

    st.divider()

    # ======================================
    # FILTERS
    # ======================================

    st.subheader("🔍 Filter Prediction History")

    col1, col2 = st.columns(2)

    with col1:
        selected_fruit = st.selectbox(
            "Filter by Fruit",
            [
                "All Fruits",
                "Apple",
                "Banana",
                "Grape",
                "Mango",
                "Orange"
            ]
        )

    with col2:
        selected_condition = st.selectbox(
            "Filter by Condition",
            [
                "All Conditions",
                "Fresh",
                "Rotten",
                "Formalin-mixed"
            ]
        )

    filtered_df = df.copy()

    if selected_fruit != "All Fruits":
        filtered_df = filtered_df[
            filtered_df["Fruit"] == selected_fruit
        ]

    if selected_condition != "All Conditions":
        filtered_df = filtered_df[
            filtered_df["Condition"] == selected_condition
        ]

    # ======================================
    # DISPLAY RECORDS
    # ======================================

    st.divider()

    st.subheader("📋 Prediction Records")

    st.metric("Matching Predictions", len(filtered_df))

    display_df = filtered_df.copy()

    display_df["Confidence"] = (
        display_df["Confidence"] * 100
    ).round(2).astype(str) + "%"

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # CSV DOWNLOAD
    # ======================================

    st.divider()

    st.subheader("📥 Download History")

    csv_df = filtered_df.copy()

    csv_df["Confidence"] = (
        csv_df["Confidence"] * 100
    ).round(2)

    csv_data = csv_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Prediction History (CSV)",
        data=csv_data,
        file_name="FruitAI_Prediction_History.csv",
        mime="text/csv"
    )

    # ======================================
    # CLEAR HISTORY
    # ======================================

    st.divider()

    st.subheader("🗑️ Clear Prediction History")

    if "history_page_confirm" not in st.session_state:
        st.session_state.history_page_confirm = False

    if not st.session_state.history_page_confirm:

        if st.button("🗑️ Clear All History"):
            st.session_state.history_page_confirm = True
            st.rerun()

    else:

        st.warning(
            "Are you sure? This permanently deletes "
            "your prediction records."
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Yes, Clear History"):

                auth.clear_prediction_history(user["id"])

                st.session_state.history = []
                st.session_state.result = None
                st.session_state.probabilities = None
                st.session_state.history_page_confirm = False

                st.success("Prediction history cleared.")
                st.rerun()

        with col2:

            if st.button("Cancel"):
                st.session_state.history_page_confirm = False
                st.rerun()

else:

    st.info(
        "No prediction history available. "
        "Go to Disease Detection and analyze a fruit image."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FruitAI | Prediction History | Academic AI & ML Project"
)
