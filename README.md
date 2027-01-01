# 🍎 FruitAI – Smart Fruit Condition Detection

**An AI-powered web application that classifies fruit images into different condition categories using Convolutional Neural Networks (CNN).**

\<p align="center">   \<a href="[https://fruitai.streamlit.app/](https://fruitai.streamlit.app/)">     \<img src="[https://img.shields.io/badge/Live%20Demo-Streamlit-red?style=for-the-badge&logo=streamlit](https://img.shields.io/badge/Live%20Demo-Streamlit-red?style=for-the-badge\&logo=streamlit)" alt="Live Demo">   \</a> \</p>

## 🚀 Live Application

[https://fruitai.streamlit.app/](https://fruitai.streamlit.app/)

## 📌 Project Overview

FruitAI is a deep learning-based fruit condition classification system developed using Python, TensorFlow, CNN, and Streamlit.

Users can upload fruit images and receive an AI-generated classification with confidence scores. The application also provides prediction history, analytics, downloadable reports, and administrator features.

## ✨ Features

- User registration and secure login
- AI-based fruit image classification
- Classification of 5 fruit types across 15 categories
- Prediction confidence scores
- Prediction history and analytics
- Fruit-wise and condition-wise charts
- PDF prediction reports
- CSV export functionality
- Admin authentication
- Admin dashboard
- Registered user statistics
- Prediction records and administrative analytics

## 🍎 Supported Fruit Types

- Apple
- Banana
- Grape
- Mango
- Orange

## 🧠 Machine Learning Model

- Algorithm: Convolutional Neural Network (CNN)
- Framework: TensorFlow / Keras
- Input image size: 128 × 128
- Number of output classes: 15
- Test accuracy: 81.78%

The model classifies images into Fresh, Rotten, and Formalin-mixed dataset categories.

**Note:** The model performs image classification. It does not chemically detect formalin or determine food safety.

## 🛠️ Technologies Used

| Technology                | Purpose                  |
| ------------------------- | ------------------------ |
| Python                    | Programming language     |
| TensorFlow                | Deep learning            |
| Keras                     | CNN model development    |
| Streamlit                 | Web application          |
| NumPy                     | Numerical processing     |
| Pandas                    | Data analysis            |
| SQLite                    | User and prediction data |
| Matplotlib                | Data visualization       |
| Git & GitHub              | Version control          |
| Streamlit Community Cloud | Deployment               |

## 📂 Project Structure

```text
fruit_disease_detection/
│
├── app.py
├── auth.py
├── fruit_condition_model.keras
├── requirements.txt
├── README.md
│
├── modules/
│
├── config/
│
├── training/
│
└── .gitignore
```

## ⚙️ Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Burugushivaram2005/FruitAI.git
```

### 2. Open the project folder

```bash
cd FruitAI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

## 📊 Model Performance

The CNN model achieved **81.78% test accuracy** on a separate 450-image test dataset.

The application displays prediction confidence and class probability analysis.

## 🔐 Security

- Passwords are stored using salted PBKDF2-HMAC-SHA256 hashing.
- Administrator access is restricted to the configured admin account.
- Sensitive configuration is maintained using Streamlit Secrets.

## 👨‍💻 Developer

**Burugu Shivaram**

B.Tech – Artificial Intelligence and Machine Learning

Vaagdevi College of Engineering

## 🎯 Project Objective

To develop an AI-powered application that demonstrates how deep learning and image classification can be used to analyze fruit condition categories through an interactive web interface.

## 📜 License

This project was developed for academic and educational purposes.
## 📸 Application Screenshots

### Dashboard
![FruitAI Dashboard](screenshots/fruitai_dashboard.png)

### Disease Detection
![FruitAI Disease Detection](screenshots/fruitai_detection.png)

### Prediction History
![FruitAI Prediction History](screenshots/fruitai_history.png)

### Admin Dashboard
![FruitAI Admin Dashboard](screenshots/fruitai_admin.png)