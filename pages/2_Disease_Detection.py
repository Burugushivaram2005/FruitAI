

import streamlit as st
import tensorflow as tf
import auth
import numpy as np
import json
import pandas as pd
import hashlib
import base64

from pathlib import Path
from PIL import Image, UnidentifiedImageError
from datetime import datetime
from io import BytesIO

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
# INITIALIZATION
# ==========================================

st.set_page_config(
    page_title="FruitAI | Disease Detection",
    page_icon="🍎",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent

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

    st.warning(
        "Please login through the main FruitAI app first."
    )

    st.stop()

user = st.session_state.user


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "disease_result": None,
    "disease_probabilities": None,
    "disease_image_signature": None
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ==========================================
# LOAD CNN MODEL
# ==========================================

@st.cache_resource
def load_model():

    model_path = BASE_DIR / "fruit_condition_model.keras"

    if not model_path.exists():

        raise FileNotFoundError(
            f"Model file not found: {model_path}"
        )

    return tf.keras.models.load_model(model_path)


try:

    model = load_model()

except Exception as e:

    st.error(
        f"Unable to load CNN model: {e}"
    )

    st.stop()


# ==========================================
# LOAD CLASS NAMES
# ==========================================

try:

    with open(
        BASE_DIR / "class_names.json",
        "r"
    ) as file:

        class_names = json.load(file)

    if len(class_names) != model.output_shape[-1]:

        st.error(
            "The number of class names does not match "
            "the CNN model output."
        )

        st.stop()

except Exception as e:

    st.error(
        f"Unable to load class names: {e}"
    )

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
        Paragraph(
            "FruitAI - Prediction Report",
            styles["Title"]
        )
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
        ["Username", str(user["username"])],
        ["Fruit Type", result["fruit"]],
        ["Condition Category", result["condition"]],
        [
            "Model Confidence",
            f'{result["confidence"] * 100:.2f}%'
        ],
        ["Model Test Accuracy", "81.78%"],
        ["Prediction Time", result["time"]],
        [
            "Report Date",
            datetime.now().strftime("%d-%m-%Y")
        ]
    ]

    table = Table(
        report_data,
        colWidths=[200, 250]
    )

    table.setStyle(TableStyle([
        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            colors.HexColor("#236B50")
        ),
        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            colors.white
        ),
        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.5,
            colors.grey
        ),
        (
            "PADDING",
            (0, 0),
            (-1, -1),
            10
        ),
        (
            "BACKGROUND",
            (0, 1),
            (-1, -1),
            colors.HexColor("#F5F2E8")
        )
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
# PAGE HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🍎 Disease Detection</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload or capture a fruit image and analyze it using '
    'the trained CNN model.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

st.info(
    "FruitAI classifies images into Fresh, Rotten and "
    "Formalin-mixed dataset categories. It cannot chemically "
    "detect formalin or determine whether food is safe to eat."
)


# ==========================================
# IMAGE INPUT OPTIONS
# ==========================================

st.subheader("📸 Choose Image Input Method")

image_option = st.radio(
    label="Select how you want to provide the fruit image:",
    options=[
        "Upload Image",
        "Capture Using Camera"
    ],
    horizontal=True,
    key="fruit_image_input_method"
)

uploaded_file = None

if image_option == "Upload Image":

    uploaded_file = st.file_uploader(
        "Choose a fruit image",
        type=["jpg", "jpeg", "png"],
        key="disease_detection_upload"
    )

else:

    st.info(
        "Allow camera permission when your browser asks."
    )

    uploaded_file = st.camera_input(
        "Capture a fruit image using your camera",
        key="disease_detection_camera"
    )


# ==========================================
# IMAGE SIGNATURE AND RESULT RESET
# ==========================================

image_bytes = None

if uploaded_file is not None:

    image_bytes = uploaded_file.getvalue()

    image_signature = hashlib.sha256(
        image_bytes
    ).hexdigest()

else:

    image_signature = None


current_signature = f"{image_option}_{image_signature}"

if (
    st.session_state.disease_image_signature
    != current_signature
):

    st.session_state.disease_result = None

    st.session_state.disease_probabilities = None

    st.session_state.disease_image_signature = current_signature


# ==========================================
# IMAGE PREVIEW AND ANALYSIS
# ==========================================

if image_bytes is not None:

    try:

        image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

        # ==================================
        # BASE64 IMAGE PREVIEW
        # ==================================

        preview_buffer = BytesIO()

        image.save(
            preview_buffer,
            format="PNG"
        )

        preview_bytes = preview_buffer.getvalue()

        encoded_image = base64.b64encode(
            preview_bytes
        ).decode("utf-8")

        # ==================================
        # DISPLAY IMAGE
        # ==================================

        st.divider()

        st.subheader("🖼️ Selected Image")

        col1, col2 = st.columns([1, 1])

        with col1:

            image_html = (
                '<div style="background:#FFFFFF;'
                'padding:15px;'
                'border-radius:14px;'
                'border:1px solid #D7E6DC;'
                'text-align:center;">'

                f'<img src="data:image/png;base64,{encoded_image}" '
                'alt="Uploaded Fruit Image" '
                'style="display:block;'
                'width:100%;'
                'max-width:400px;'
                'max-height:400px;'
                'height:auto;'
                'object-fit:contain;'
                'margin:10px auto;'
                'border-radius:12px;"/>'

                '<p style="color:#527466;'
                'font-size:14px;'
                'font-weight:600;">'
                'Uploaded / Captured Image'
                '</p>'

                '</div>'
            )

            st.markdown(
                image_html,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown("### Ready for Analysis")

            st.write(
                "Your image has been successfully loaded. "
                "Click the button below to run the CNN model."
            )

            analyze = st.button(
                "🔍 Analyze Fruit",
                key="disease_analyze_button",
                use_container_width=True
            )

        # ==================================
        # CNN PREDICTION
        # ==================================

        if analyze:

            with st.spinner(
                "Analyzing fruit image..."
            ):

                resized_image = image.resize(
                    (128, 128)
                )

                image_array = np.asarray(
                    resized_image,
                    dtype=np.float32
                )

                image_array = np.expand_dims(
                    image_array,
                    axis=0
                )

                predictions = model.predict(
                    image_array,
                    verbose=0
                )[0]

                predicted_index = int(
                    np.argmax(predictions)
                )

                confidence = float(
                    predictions[predicted_index]
                )

                predicted_class = class_names[
                    predicted_index
                ]

                if "_" not in predicted_class:

                    st.error(
                        "Unexpected class name format. "
                        "Please check class_names.json."
                    )

                    st.stop()

                fruit_name, condition = predicted_class.split(
                    "_",
                    1
                )

                prediction_time = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                result = {
                    "fruit": fruit_name,
                    "condition": condition,
                    "confidence": confidence,
                    "time": prediction_time
                }

                # Save prediction to database

                auth.save_prediction(
                    user["id"],
                    fruit_name,
                    condition,
                    confidence,
                    prediction_time
                )

                st.session_state.disease_result = result

                st.session_state.disease_probabilities = (
                    predictions.tolist()
                )

                st.success(
                    "Prediction completed and saved successfully!"
                )

        # ==================================
        # DISPLAY PREDICTION
        # ==================================

        result = st.session_state.disease_result

        probabilities = st.session_state.disease_probabilities

        if result is not None:

            st.divider()

            st.subheader("📊 Prediction Results")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Fruit Type",
                result["fruit"]
            )

            c2.metric(
                "Condition",
                result["condition"]
            )

            c3.metric(
                "Model Confidence",
                f'{result["confidence"] * 100:.2f}%'
            )

            st.progress(
                max(
                    0.0,
                    min(1.0, result["confidence"])
                )
            )

            st.success(
                "Image classification completed!"
            )

            st.warning(
                "This CNN has 15 fruit-condition classes only. "
                "It is not trained to recognize faces or other "
                "objects. Non-fruit images may receive incorrect "
                "fruit predictions."
            )

            # ==================================
            # PDF REPORT
            # ==================================

            st.divider()

            st.subheader("📄 Download Prediction Report")

            pdf_data = generate_pdf(result)

            st.download_button(
                "📥 Download PDF Report",
                data=pdf_data,
                file_name="FruitAI_Prediction_Report.pdf",
                mime="application/pdf",
                key="disease_pdf_download",
                use_container_width=True
            )

            # ==================================
            # PROBABILITY CHART
            # ==================================

            st.divider()

            st.subheader("📈 Class Probability Analysis")

            if probabilities is not None:

                probability_df = pd.DataFrame({
                    "Class": class_names,
                    "Probability (%)": (
                        np.array(probabilities) * 100
                    )
                })

                probability_df = probability_df.sort_values(
                    "Probability (%)",
                    ascending=False
                )

                st.bar_chart(
                    probability_df.set_index("Class")
                )

    except (
        UnidentifiedImageError,
        OSError,
        ValueError
    ):

        st.error(
            "Unable to read this image. Please upload a valid "
            "JPG, JPEG or PNG image."
        )

    except Exception as e:

        st.error(
            f"Image processing error: {e}"
        )

else:

    st.info(
        "Please upload an image or capture a fruit image "
        "using your camera."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FruitAI | CNN-Based Fruit Condition Classification | "
    "Academic AI & ML Project"
)
