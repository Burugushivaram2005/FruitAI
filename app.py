

import streamlit as st
import tensorflow as tf
import auth
import numpy as np
import json
import pandas as pd
import base64

from io import BytesIO
from PIL import Image
from datetime import datetime

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FruitAI | Smart Detection",
    page_icon="🍎",
    layout="wide"
)


# ==========================================
# CUSTOM CSS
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
div.stDownloadButton > button:hover {
    background: #174B38;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

auth.init_db()


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "user": None,
    "history": [],
    "result": None,
    "probabilities": None,
    "confirm_clear": False,
    "page": "🍎 Fruit Detection",
    "admin_verified": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# LOAD USER HISTORY
# ==========================================

def load_user_history(user_id):

    saved_records = auth.get_prediction_history(user_id)

    history = []

    for record in saved_records:
        history.append({
            "fruit": record[0],
            "condition": record[1],
            "confidence": float(record[2]),
            "time": record[3]
        })

    return history


# ==========================================
# AUTHENTICATION SCREEN
# ==========================================

if (
    not st.session_state.logged_in
    or st.session_state.user is None
):

    st.markdown(
        '<div class="main-title">🍎 FruitAI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Smart Fruit Condition Detection</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.divider()

    auth_col1, auth_col2, auth_col3 = st.columns([1, 2, 1])

    with auth_col2:

        auth_choice = st.radio(
            "Welcome! Select an option",
            ["Login", "Register"],
            horizontal=True
        )

        # REGISTRATION
        if auth_choice == "Register":

            st.subheader("📝 Create Your Account")

            with st.form("registration_form"):

                username = st.text_input("Username")
                email = st.text_input("Email Address")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_submit = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if register_submit:

                if (
                    not username.strip()
                    or not email.strip()
                    or not password
                ):
                    st.error("Please fill in all fields.")

                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:

                    success, message = auth.register_user(
                        username,
                        email,
                        password
                    )

                    if success:
                        st.success(message)
                        st.info(
                            "Your account has been created. "
                            "Select Login to continue."
                        )
                    else:
                        st.error(message)

        # LOGIN
        else:

            st.subheader("🔐 Login to FruitAI")

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                login_submit = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

            if login_submit:

                if not email.strip() or not password:
                    st.error("Enter your email and password.")

                else:

                    user = auth.login_user(email, password)

                    if user:

                        st.session_state.logged_in = True
                        st.session_state.user = user

                        st.session_state.history = load_user_history(
                            user["id"]
                        )

                        st.session_state.result = None
                        st.session_state.probabilities = None
                        st.session_state.confirm_clear = False
                        st.session_state.page = "🍎 Fruit Detection"
                        st.session_state.admin_verified = False

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

    st.stop()


# ==========================================
# PDF REPORT GENERATOR
# ==========================================

def generate_pdf(result):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("FruitAI - Prediction Report", styles["Title"])
    )

    content.append(Spacer(1, 15))

    content.append(
        Paragraph(
            "Smart Fruit Condition Detection",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 20))

    report_data = [
        ["Report Information", "Details"],
        ["Username", st.session_state.user["username"]],
        ["Fruit Type", result["fruit"]],
        ["Condition Category", result["condition"]],
        [
            "Model Confidence",
            f'{result["confidence"] * 100:.2f}%'
        ],
        ["Model Test Accuracy", "81.78%"],
        ["Prediction Time", result["time"]],
        ["Report Date", datetime.now().strftime("%d-%m-%Y")]
    ]

    table = Table(report_data, colWidths=[200, 250])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#236B50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F2E8"))
    ]))

    content.append(table)
    content.append(Spacer(1, 25))

    content.append(
        Paragraph(
            "Disclaimer: This application classifies fruit images "
            "into dataset categories. It cannot chemically detect "
            "formalin or determine whether food is safe to eat.",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            "Generated by FruitAI | Academic AI & ML Project",
            styles["Italic"]
        )
    )

    document.build(content)
    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# LOAD MODEL
# ==========================================

@st.cache_resource
def load_model():

    return tf.keras.models.load_model(
        "fruit_condition_model.keras"
    )


model = load_model()


# ==========================================
# LOAD CLASS NAMES
# ==========================================

with open("class_names.json", "r") as file:
    class_names = json.load(file)


# ==========================================
# SIDEBAR - SINGLE NAVIGATION AND LOGOUT
# ==========================================

is_admin = bool(
    st.session_state.user.get("is_admin", False)
)

with st.sidebar:

    st.title("🍎 FruitAI")

    st.write(
        "Welcome, "
        + st.session_state.user["username"]
        + "!"
    )

    st.divider()

    st.subheader("Project Information")

    st.write("**Model:** CNN")
    st.write("**Framework:** TensorFlow")
    st.write("**Interface:** Streamlit")
    st.write("**Fruit Types:** 5")
    st.write("**Classes:** 15")

    st.divider()

    st.subheader("Model Performance")

    st.metric("Test Accuracy", "81.78%")

    st.caption(
        "Measured on the separate 450-image test dataset."
    )

    st.divider()

    # ADMIN NAVIGATION - ONLY ONE RADIO WIDGET
    if is_admin:

        st.subheader("Navigation")

        st.radio(
            "Choose Page",
            [
                "🍎 Fruit Detection",
                "🛡️ Admin Dashboard"
            ],
            key="page"
        )

        # Reset verification when user returns to detection
        if st.session_state.page == "🍎 Fruit Detection":
            st.session_state.admin_verified = False

    else:

        st.write("🍎 Fruit Detection")

    st.divider()

    # SINGLE LOGOUT BUTTON
    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.history = []
        st.session_state.result = None
        st.session_state.probabilities = None
        st.session_state.confirm_clear = False
        st.session_state.admin_verified = False

        # Do not change st.session_state.page here.
        st.rerun()


# ==========================================
# ADMIN DASHBOARD - ACCESS CONTROL
# ==========================================

if (
    is_admin
    and st.session_state.page == "🛡️ Admin Dashboard"
):

    if not st.session_state.admin_verified:

        st.markdown(
            '<div class="main-title">🔐 Admin Authentication</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">'
            'Verify your administrator credentials to continue.'
            '</div>',
            unsafe_allow_html=True
        )

        st.divider()

        with st.form("admin_verification_form"):

            admin_email = st.text_input(
                "Admin Email",
                value=st.session_state.user.get("email", "")
            )

            admin_password = st.text_input(
                "Admin Password",
                type="password"
            )

            verify_admin = st.form_submit_button(
                "🔐 Verify Admin Login",
                use_container_width=True
            )

        if verify_admin:

            verified_user = auth.login_user(
                admin_email,
                admin_password
            )

            if (
                verified_user
                and verified_user.get("is_admin", False)
                and verified_user["id"] == st.session_state.user["id"]
            ):

                st.session_state.admin_verified = True

                st.success("Admin authentication successful!")
                st.rerun()

            else:

                st.error(
                    "Invalid administrator credentials. "
                    "Use the credentials of your logged-in admin account."
                )

        st.stop()

    # ======================================
    # ADMIN DASHBOARD CONTENT
    # ======================================

    st.markdown(
        '<div class="main-title">🛡️ Admin Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'FruitAI System Overview and Analytics'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    stats = auth.get_admin_statistics()

    # OVERALL STATISTICS
    st.subheader("📊 Overall Statistics")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Registered Users",
            stats["total_users"]
        )

    with col2:
        st.metric(
            "Total Predictions",
            stats["total_predictions"]
        )

    st.divider()

    # FRUIT-WISE STATISTICS
    st.subheader("🍎 Fruit-wise Predictions")

    fruit_stats = stats["fruit_stats"]

    if fruit_stats:

        fruit_df = pd.DataFrame(
            fruit_stats,
            columns=["Fruit", "Predictions"]
        )

        st.bar_chart(fruit_df.set_index("Fruit"))

    else:
        st.info("No prediction records available.")

    st.divider()

    # CONDITION-WISE STATISTICS
    st.subheader("🧪 Condition-wise Predictions")

    condition_stats = stats["condition_stats"]

    if condition_stats:

        condition_df = pd.DataFrame(
            condition_stats,
            columns=["Condition", "Predictions"]
        )

        st.bar_chart(condition_df.set_index("Condition"))

    else:
        st.info("No prediction records available.")

    st.divider()

    # REGISTERED USERS
    st.subheader("👥 Registered Users")

    users = auth.get_all_users()

    if users:

        users_df = pd.DataFrame(
            users,
            columns=[
                "User ID",
                "Username",
                "Email",
                "Registered Date",
                "Total Predictions"
            ]
        )

        st.dataframe(
            users_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No registered users found.")

    st.divider()

    # ALL PREDICTION RECORDS
    st.subheader("📋 All Prediction Records")

    predictions = auth.get_all_predictions()

    if predictions:

        predictions_df = pd.DataFrame(
            predictions,
            columns=[
                "Prediction ID",
                "Username",
                "Email",
                "Fruit",
                "Condition",
                "Confidence",
                "Prediction Time"
            ]
        )

        predictions_df["Confidence"] = (
            predictions_df["Confidence"] * 100
        ).round(2).astype(str) + "%"

        st.dataframe(
            predictions_df,
            width="stretch",
            hide_index=True
        )

        # ADMIN CSV DOWNLOAD
        admin_csv = pd.DataFrame(
            predictions,
            columns=[
                "Prediction ID",
                "Username",
                "Email",
                "Fruit",
                "Condition",
                "Confidence",
                "Prediction Time"
            ]
        )

        admin_csv["Confidence"] = (
            admin_csv["Confidence"] * 100
        ).round(2)

        st.download_button(
            "📥 Download All Prediction Records",
            data=admin_csv.to_csv(index=False).encode("utf-8"),
            file_name="FruitAI_Admin_Predictions.csv",
            mime="text/csv"
        )

    else:
        st.info("No prediction records found.")

    st.divider()

    st.caption("FruitAI | Administrator Control Panel")

    st.stop()


# ==========================================
# NORMAL USER FRUIT DETECTION
# ==========================================

st.markdown(
    '<div class="main-title">'
    '🍎 Smart Fruit Condition Detection'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze fruit images using Artificial Intelligence and Deep Learning.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

st.info(
    "This application classifies fruit images into Fresh, Rotten, "
    "and Formalin-mixed dataset categories. It cannot chemically "
    "detect formalin or determine whether food is safe to eat."
)


# ==========================================
# IMAGE UPLOAD
# ==========================================

st.subheader("📸 Upload Fruit Image")

uploaded_file = st.file_uploader(
    "Choose a fruit image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")
    image.load()

    col1, col2 = st.columns([1, 1])

    # IMAGE PREVIEW
    with col1:

        preview_image = image.copy()
        preview_image.thumbnail((600, 600))

        preview_buffer = BytesIO()

        preview_image.save(
            preview_buffer,
            format="JPEG",
            quality=85
        )

        encoded_image = base64.b64encode(
            preview_buffer.getvalue()
        ).decode("utf-8")

        st.markdown(
            f"""
            <img
                src="data:image/jpeg;base64,{encoded_image}"
                width="350"
                style="
                    border-radius: 12px;
                    max-width: 100%;
                    height: auto;
                "
            />
            """,
            unsafe_allow_html=True
        )

        st.caption("Uploaded Fruit")

    # ANALYSIS
    with col2:

        st.markdown("### Ready for Analysis")

        st.write(
            "Your image is ready. Click below to run the CNN model."
        )

        if st.button("🔍 Analyze Fruit"):

            resized_image = image.resize((128, 128))
            image_array = np.array(resized_image)

            image_array = np.expand_dims(
                image_array,
                axis=0
            )

            predictions = model.predict(
                image_array,
                verbose=0
            )[0]

            predicted_index = int(np.argmax(predictions))
            confidence = float(predictions[predicted_index])
            predicted_class = class_names[predicted_index]

            fruit_name, condition = predicted_class.split("_", 1)

            prediction_time = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            result = {
                "fruit": fruit_name,
                "condition": condition,
                "confidence": confidence,
                "time": prediction_time
            }

            # SAVE PREDICTION
            auth.save_prediction(
                st.session_state.user["id"],
                fruit_name,
                condition,
                confidence,
                prediction_time
            )

            st.session_state.result = result
            st.session_state.probabilities = predictions

            st.session_state.history = load_user_history(
                st.session_state.user["id"]
            )

            st.success("Prediction saved to your account!")


# ==========================================
# DISPLAY RESULTS
# ==========================================

if st.session_state.result is not None:

    result = st.session_state.result

    st.divider()

    st.subheader("📊 Prediction Results")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Fruit Type", result["fruit"])

    with c2:
        st.metric("Condition Category", result["condition"])

    with c3:
        st.metric(
            "Model Confidence",
            f'{result["confidence"] * 100:.2f}%'
        )

    st.progress(result["confidence"])

    st.success("Image classification completed!")

    # PDF REPORT
    st.divider()

    st.subheader("📄 Download Prediction Report")

    try:

        pdf_data = generate_pdf(result)

        st.download_button(
            label="📥 Download PDF Report",
            data=pdf_data,
            file_name="FruitAI_Prediction_Report.pdf",
            mime="application/pdf",
            key="download_fruitai_report",
            type="primary",
            use_container_width=True
        )

    except Exception as e:
        st.error(f"PDF generation error: {e}")

    # CLASS PROBABILITY ANALYSIS
    st.subheader("Class Probability Analysis")

    if st.session_state.probabilities is not None:

        probability_df = pd.DataFrame({
            "Class": class_names,
            "Probability (%)": (
                st.session_state.probabilities * 100
            )
        })

        probability_df = probability_df.sort_values(
            by="Probability (%)",
            ascending=False
        )

        st.bar_chart(
            probability_df.set_index("Class")
        )


# ==========================================
# PREDICTION HISTORY AND ANALYTICS
# ==========================================

st.divider()

st.subheader("📁 Prediction History")

st.session_state.history = load_user_history(
    st.session_state.user["id"]
)

if st.session_state.history:

    history_df = pd.DataFrame(st.session_state.history)

    # PREDICTION SUMMARY
    total_predictions = len(history_df)

    fresh_count = (
        history_df["condition"] == "Fresh"
    ).sum()

    rotten_count = (
        history_df["condition"] == "Rotten"
    ).sum()

    formalin_count = (
        history_df["condition"] == "Formalin-mixed"
    ).sum()

    st.markdown("### 📈 Prediction Summary")

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric("Total Predictions", total_predictions)

    with m2:
        st.metric("Fresh", int(fresh_count))

    with m3:
        st.metric("Rotten", int(rotten_count))

    with m4:
        st.metric("Formalin-mixed", int(formalin_count))

    st.divider()

    # FRUIT-WISE ANALYTICS
    st.markdown("### 🍎 Fruit-wise Analytics")

    fruit_order = [
        "Apple",
        "Banana",
        "Grape",
        "Mango",
        "Orange"
    ]

    fruit_counts = (
        history_df["fruit"]
        .value_counts()
        .reindex(fruit_order, fill_value=0)
    )

    fruit_chart_df = pd.DataFrame({
        "Fruit": fruit_counts.index,
        "Number of Predictions": fruit_counts.values
    })

    st.bar_chart(
        fruit_chart_df.set_index("Fruit"),
        y="Number of Predictions"
    )

    st.caption(
        "This chart displays saved predictions for your account."
    )

    st.divider()

    # CONDITION-WISE ANALYTICS
    st.markdown("### 🧪 Condition-wise Analytics")

    condition_order = [
        "Fresh",
        "Rotten",
        "Formalin-mixed"
    ]

    condition_counts = (
        history_df["condition"]
        .value_counts()
        .reindex(condition_order, fill_value=0)
    )

    condition_col1, condition_col2, condition_col3 = st.columns(3)

    with condition_col1:
        st.metric("Fresh", int(condition_counts["Fresh"]))

    with condition_col2:
        st.metric("Rotten", int(condition_counts["Rotten"]))

    with condition_col3:
        st.metric(
            "Formalin-mixed",
            int(condition_counts["Formalin-mixed"])
        )

    st.caption(
        "This section displays saved condition counts for your account."
    )

    st.divider()

    # PREDICTION HISTORY FILTERS
    st.markdown("### 🔍 Filter Prediction History")

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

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

    with filter_col2:

        selected_condition = st.selectbox(
            "Filter by Condition",
            [
                "All Conditions",
                "Fresh",
                "Rotten",
                "Formalin-mixed"
            ]
        )

    filtered_df = history_df.copy()

    if selected_fruit != "All Fruits":

        filtered_df = filtered_df[
            filtered_df["fruit"] == selected_fruit
        ]

    if selected_condition != "All Conditions":

        filtered_df = filtered_df[
            filtered_df["condition"] == selected_condition
        ]

    st.markdown("### 📋 Filtered Results")

    st.metric(
        "Matching Predictions",
        len(filtered_df)
    )

    display_df = filtered_df.copy()

    display_df.columns = [
        "Fruit",
        "Condition",
        "Confidence",
        "Time"
    ]

    display_df["Confidence"] = (
        display_df["Confidence"] * 100
    ).round(2).astype(str) + "%"

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )

    # CSV DOWNLOAD
    csv_df = history_df.copy()

    csv_df["confidence"] = (
        csv_df["confidence"] * 100
    ).round(2)

    csv_data = csv_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Prediction History (CSV)",
        data=csv_data,
        file_name="FruitAI_Prediction_History.csv",
        mime="text/csv",
        key="download_history_csv",
        use_container_width=True
    )

    # CLEAR HISTORY
    st.divider()

    st.markdown("### 🗑️ Clear Prediction History")

    if not st.session_state.confirm_clear:

        if st.button("🗑️ Clear All History"):

            st.session_state.confirm_clear = True
            st.rerun()

    else:

        st.warning(
            "Are you sure? This will permanently delete "
            "your saved prediction records."
        )

        confirm_col1, confirm_col2 = st.columns(2)

        with confirm_col1:

            if st.button("Yes, Clear History"):

                auth.clear_prediction_history(
                    st.session_state.user["id"]
                )

                st.session_state.history = []
                st.session_state.result = None
                st.session_state.probabilities = None
                st.session_state.confirm_clear = False

                st.success("Your prediction history has been cleared.")
                st.rerun()

        with confirm_col2:

            if st.button("Cancel"):

                st.session_state.confirm_clear = False
                st.rerun()

else:

    st.write(
        "No saved predictions yet. Upload an image to get started."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FruitAI | CNN-Based Fruit Condition Classification | "
    "Academic AI & ML Project"
)
