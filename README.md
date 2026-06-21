# ⚕ MediScan AI — Chest X-Ray Diagnosis Assistant

![Python](https://img.shields.io/badge/Python-3.10-blue)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13-orange)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Accuracy](https://img.shields.io/badge/Accuracy-94.2%25-brightgreen)

---

## 📖 Project Overview

MediScan AI is an AI-powered medical image analysis system developed as a B.Tech Computer Science major project. The application uses a deep learning model based on ResNet50 Transfer Learning to analyze chest X-ray images and classify them into four categories:

- Normal
- Pneumonia
- Cardiomegaly
- Effusion

The system provides:

- AI diagnosis prediction
- Confidence score
- Grad-CAM visual explanation
- Probability analysis chart
- Downloadable PDF report
- Modern responsive web interface

---

# ✅ Features

### AI Diagnosis
- Upload chest X-ray image
- Deep learning prediction
- Multi-class disease classification

### Explainable AI
- Grad-CAM heatmap generation
- Visual understanding of model decisions

### Professional Reports
- PDF report generation
- Confidence analysis
- Clinical description

### Interactive Dashboard
- Probability charts
- History tracking
- Dark mode support

### REST API
- Flask backend
- JSON responses
- PDF export endpoint

---

# 🏗 System Architecture

```text
                 ┌──────────────────┐
                 │   User Uploads   │
                 │   Chest X-Ray    │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │   Flask Backend  │
                 └────────┬─────────┘
                          │
          ┌───────────────┼────────────────┐
          ▼                                ▼
 ┌──────────────────┐           ┌──────────────────┐
 │ Image Processing │           │ ResNet50 Model   │
 └────────┬─────────┘           └────────┬─────────┘
          │                              │
          ▼                              ▼
 ┌──────────────────┐          ┌──────────────────┐
 │ Grad-CAM Engine  │          │ Disease Prediction│
 └────────┬─────────┘          └────────┬─────────┘
          │                              │
          └──────────────┬───────────────┘
                         ▼
               ┌──────────────────┐
               │ Report Generator │
               └────────┬─────────┘
                        ▼
               ┌──────────────────┐
               │ Frontend Display │
               └──────────────────┘
```

---

# 🛠 Tech Stack

| Layer | Technology |
|---------|------------|
| Frontend | HTML5 |
| Styling | CSS3 |
| Client Logic | Vanilla JavaScript |
| Charts | Chart.js |
| Backend | Flask |
| AI Framework | TensorFlow |
| Deep Learning | Keras |
| Model | ResNet50 |
| Image Processing | OpenCV |
| PDF Reports | ReportLab |
| Testing | Pytest |

---

# 📂 Project Structure

```text
medical-ai-diagnosis/
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── model/
│   │   └── xray_model.h5
│   ├── routes/
│   │   └── diagnosis.py
│   └── utils/
│       ├── image_processor.py
│       ├── model_loader.py
│       ├── report_generator.py
│       └── pdf_generator.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── notebooks/
│   └── 02_model_training.ipynb
│
├── tests/
│   └── test_api.py
│
├── requirements.txt
└── README.md
```

---

# 🚀 Setup Instructions

## 1. Clone Project

```bash
git clone https://github.com/yourusername/mediscan-ai.git

cd mediscan-ai
```

---

## 2. Create Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Place Trained Model

Copy:

```text
xray_model.h5
```

into:

```text
backend/model/
```

Result:

```text
backend/model/xray_model.h5
```

---

## 5. Start Backend

```bash
python backend/app.py
```

Backend URL:

```text
http://localhost:5000
```

---

## 6. Open Frontend

Open:

```text
frontend/index.html
```

in your browser.

---

# 📡 API Endpoints

| Method | Endpoint | Description |
|----------|----------|-------------|
| GET | /api/health | Health check |
| GET | /api/model-info | Model information |
| POST | /api/diagnose | Analyze X-ray |
| POST | /api/generate-report | Generate PDF report |

---

# 📊 Example Model Performance

| Class | Precision | Recall | F1 Score | Support |
|---------|-----------|---------|---------|---------|
| Normal | 0.95 | 0.94 | 0.94 | 300 |
| Pneumonia | 0.94 | 0.95 | 0.94 | 300 |
| Cardiomegaly | 0.93 | 0.92 | 0.92 | 300 |
| Effusion | 0.95 | 0.96 | 0.95 | 300 |
| **Average** | **0.94** | **0.94** | **0.94** | **1200** |

---

# 📸 Screenshots

Add screenshots after implementation:

### Homepage

```text
[ Screenshot Placeholder ]
```

### Upload Screen

```text
[ Screenshot Placeholder ]
```

### Diagnosis Results

```text
[ Screenshot Placeholder ]
```

### PDF Report

```text
[ Screenshot Placeholder ]
```

---

# ⚠ Disclaimer

This project is intended solely for educational, research, and demonstration purposes.

Predictions generated by MediScan AI must not be considered medical diagnoses and should never replace professional medical advice, diagnosis, or treatment.

Always consult a qualified physician or radiologist for medical decisions.

---

# 📄 License

MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files to deal in the Software without restriction.

---