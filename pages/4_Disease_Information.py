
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
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #D7E6DC;
}

div.stButton > button {
    background: #236B50;
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# PAGE HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🧪 Disease Information</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Learn about the fruit condition categories used in FruitAI.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# INTRODUCTION
# ==========================================

st.subheader("🍎 About Fruit Conditions")

st.write("""
FruitAI uses a Convolutional Neural Network (CNN) to classify
fruit images into three dataset condition categories:

1. Fresh
2. Rotten
3. Formalin-mixed

The model recognizes visual patterns learned from its training
dataset. Its predictions are classifications, not laboratory tests.
""")

st.divider()


# ==========================================
# FRESH FRUIT
# ==========================================

st.subheader("🟢 1. Fresh Fruit")

st.write("""
Fresh fruit generally has characteristics associated with
normal appearance and quality.
""")

st.markdown("""
**Common visual characteristics:**
- Natural-looking colour.
- Relatively firm appearance.
- No obvious visible decay.
- Surface appearance typical of the fruit variety.

**General handling:**
- Store fruit according to its variety.
- Keep fruit clean and handle it carefully.
- Follow appropriate food-storage guidance.
""")

st.divider()


# ==========================================
# ROTTEN FRUIT
# ==========================================

st.subheader("🟤 2. Rotten Fruit")

st.write("""
Rotten fruit may show visible signs of deterioration.
""")

st.markdown("""
**Possible visual characteristics:**
- Discoloured areas.
- Visible mould or unusual surface growth.
- Wrinkled or damaged skin.
- Unusual texture or appearance.
- Signs of decomposition.

**General handling:**
- Do not taste fruit that appears spoiled.
- Avoid consuming visibly mouldy or decomposed fruit.
- Keep questionable food separate from fresh food.
- Follow local food-safety guidance.
""")

st.divider()


# ==========================================
# FORMALIN-MIXED DATASET CATEGORY
# ==========================================

st.subheader("🟠 3. Formalin-mixed Dataset Category")

st.write("""
Formalin-mixed is a label used in the dataset for a particular
image category.
""")

st.warning("""
Important: A fruit image alone cannot establish whether formalin
or another chemical is present. This CNN model does not perform
chemical detection and cannot verify food safety.
""")

st.markdown("""
**Important information:**
- Formalin is a chemical solution containing formaldehyde.
- Chemical contamination cannot be reliably identified by ordinary
  visual inspection.
- Laboratory testing is needed to investigate suspected chemical
  contamination.
- Do not interpret the model's prediction as proof of contamination.
""")

st.divider()


# ==========================================
# SUPPORTED FRUIT TYPES
# ==========================================

st.subheader("🍇 Supported Fruit Types")

fruit_data = [
    ["Apple", "Fruit image classification"],
    ["Banana", "Fruit image classification"],
    ["Grape", "Fruit image classification"],
    ["Mango", "Fruit image classification"],
    ["Orange", "Fruit image classification"]
]

import pandas as pd

fruit_df = pd.DataFrame(
    fruit_data,
    columns=["Fruit", "Application"]
)

st.dataframe(
    fruit_df,
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==========================================
# HOW THE CNN WORKS
# ==========================================

st.subheader("🤖 How FruitAI Works")

st.markdown("""
**Step 1:** User uploads a fruit image.

**Step 2:** The image is resized to 128 × 128 pixels.

**Step 3:** The CNN extracts visual features using convolutional
and pooling layers.

**Step 4:** The final classification layer calculates class scores.

**Step 5:** FruitAI displays the predicted fruit category and
model confidence.
""")

st.divider()


# ==========================================
# MODEL LIMITATIONS
# ==========================================

st.subheader("⚠️ Important Model Limitations")

st.info("""
- FruitAI is an academic image-classification application.
- Its test accuracy is 81.78% on the separate test dataset.
- Predictions may be incorrect.
- Model confidence is not a guarantee of correctness.
- It cannot chemically detect formalin.
- It cannot determine whether food is safe to eat.
- Suspected contamination requires appropriate professional
  assessment and laboratory testing.
""")

st.divider()


# ==========================================
# FOOTER
# ==========================================

st.caption(
    "FruitAI | Disease Information | Academic AI & ML Project"
)
