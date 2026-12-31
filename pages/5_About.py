
import streamlit as st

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

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #D7E6DC;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# PAGE HEADER
# ==========================================

st.markdown(
    '<div class="main-title">ℹ️ About FruitAI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Learn about the project, technology and development.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# PROJECT OVERVIEW
# ==========================================

st.subheader("🍎 Project Overview")

st.write("""
FruitAI is an AI-powered fruit condition classification
application developed using Python, Deep Learning and Streamlit.

The application uses a Convolutional Neural Network (CNN)
to classify uploaded fruit images into three dataset categories:

- Fresh
- Rotten
- Formalin-mixed

It provides an interactive interface where users can upload
images, view predictions, access prediction history and
download reports.
""")

st.divider()


# ==========================================
# PROJECT OBJECTIVES
# ==========================================

st.subheader("🎯 Project Objectives")

st.markdown("""
1. Develop an AI-based fruit image classification system.
2. Apply CNN for automatic visual feature extraction.
3. Classify fruit images into 15 dataset classes.
4. Provide an easy-to-use Streamlit interface.
5. Store user accounts and prediction history.
6. Generate downloadable prediction reports.
7. Provide analytics through interactive dashboards.
""")

st.divider()


# ==========================================
# TECHNOLOGIES
# ==========================================

st.subheader("💻 Technologies Used")

technology_data = {
    "Technology": [
        "Python",
        "TensorFlow",
        "Keras",
        "NumPy",
        "Pandas",
        "Streamlit",
        "SQLite",
        "Pillow",
        "ReportLab"
    ],
    "Purpose": [
        "Programming language",
        "Deep learning framework",
        "CNN model development",
        "Numerical processing",
        "Data analysis",
        "Web application interface",
        "Database management",
        "Image processing",
        "PDF report generation"
    ]
}

import pandas as pd

tech_df = pd.DataFrame(technology_data)

st.dataframe(
    tech_df,
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==========================================
# MODEL ARCHITECTURE
# ==========================================

st.subheader("🧠 CNN Model Architecture")

st.write("""
The FruitAI classification model uses a Convolutional Neural
Network to learn visual features from fruit images.
""")

architecture = [
    ["Layer", "Configuration"],
    ["Input Layer", "128 × 128 × 3"],
    ["Rescaling", "Pixel normalization"],
    ["Conv2D Layer 1", "32 filters"],
    ["MaxPooling 1", "2 × 2"],
    ["Conv2D Layer 2", "64 filters"],
    ["MaxPooling 2", "2 × 2"],
    ["Conv2D Layer 3", "128 filters"],
    ["MaxPooling 3", "2 × 2"],
    ["Flatten", "Feature conversion"],
    ["Dense Layer", "128 neurons"],
    ["Dropout", "0.5"],
    ["Output Layer", "15 classes with Softmax"]
]

architecture_df = pd.DataFrame(
    architecture[1:],
    columns=architecture[0]
)

st.dataframe(
    architecture_df,
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==========================================
# DATASET INFORMATION
# ==========================================

st.subheader("📚 Dataset Information")

c1, c2, c3 = st.columns(3)

c1.metric("Training Images", "2,100")
c2.metric("Validation Images", "450")
c3.metric("Testing Images", "450")

st.write("""
**Total Images:** 3,000

**Fruit Types:**
- Apple
- Banana
- Grape
- Mango
- Orange

**Condition Categories:**
- Fresh
- Rotten
- Formalin-mixed

**Total Classes:** 15
""")

st.caption(
    "Dataset: FruitVision dataset from Mendeley Data. "
    "Refer to the original dataset licence for usage restrictions."
)

st.divider()


# ==========================================
# MODEL PERFORMANCE
# ==========================================

st.subheader("📊 Model Performance")

c1, c2 = st.columns(2)

c1.metric("Test Accuracy", "81.78%")

c2.metric("Test Loss", "0.513")

st.info("""
The reported accuracy and loss were measured on the separate
450-image test dataset. Actual predictions may vary depending
on the uploaded image.
""")

st.divider()


# ==========================================
# APPLICATION FEATURES
# ==========================================

st.subheader("✨ Application Features")

features = [
    "🔐 User Registration and Login",
    "🍎 CNN-Based Fruit Classification",
    "📊 Personal Dashboard",
    "📁 Prediction History",
    "🔍 Fruit and Condition Filters",
    "📄 PDF Prediction Reports",
    "📥 CSV History Downloads",
    "🛡️ Administrator Dashboard",
    "👥 User and Prediction Management",
    "📈 Interactive Analytics"
]

for feature in features:
    st.write("• " + feature)

st.divider()


# ==========================================
# PROJECT LIMITATIONS
# ==========================================

st.subheader("⚠️ Project Limitations")

st.warning("""
- The system performs image classification only.
- It cannot chemically detect formalin.
- It cannot determine whether food is safe to eat.
- Predictions can be incorrect.
- Model confidence is not a guarantee of correctness.
- Results depend on the quality and characteristics of
  the uploaded image and the training dataset.
""")

st.divider()


# ==========================================
# DEVELOPER INFORMATION
# ==========================================

st.subheader("👨‍💻 Developer Information")

st.markdown("""
**Project Name:** FruitAI – Smart Fruit Condition Detection

**Developer:** Burugu Shivaram

**Domain:** Artificial Intelligence and Machine Learning

**Programming Language:** Python

**Project Type:** Academic AI & ML Project
""")

st.divider()


# ==========================================
# FOOTER
# ==========================================

st.caption(
    "FruitAI | Smart Fruit Condition Detection | "
    "Developed as an Academic AI & ML Project"
)
