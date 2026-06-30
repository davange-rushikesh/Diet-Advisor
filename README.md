# 🌿 DietAI — End-to-End ML Diet Recommendation System

An end-to-end Machine Learning project that trains and compares **4 classifiers** (XGBoost, Random Forest, KNN, Logistic Regression) on a diet recommendation dataset, and serves predictions via a **FastAPI** backend with a premium **React + Vite** frontend.

---

## 📊 Model Results

| Model              | Accuracy | Precision | Recall | F1-Score |
|--------------------|----------|-----------|--------|----------|
| ⚡ XGBoost          | 99.50%   | 99.53%    | 99.50% | 99.49%   |
| 🌲 Random Forest    | 99.50%   | 99.53%    | 99.50% | 99.49%   |
| 📍 KNN              | 83.50%   | 84.88%    | 83.50% | 83.98%   |
| 📈 Logistic Reg.    | 71.50%   | 77.03%    | 71.50% | 71.92%   |

Training used **SMOTE** oversampling to handle class imbalance.

---

## 🗂️ Project Structure

```
DITE/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── train.py         # ML training pipeline
│   ├── requirements.txt # Python dependencies
│   ├── models/          # Saved model .pkl files + scaler/encoder
│   └── metrics.json     # Evaluation metrics (auto-generated)
├── frontend/
│   ├── src/
│   │   ├── App.jsx      # Main React component
│   │   └── App.css      # Premium dark theme styles
│   └── vite.config.js   # Vite config with API proxy
├── dataset/
│   └── diet_recommendation_dataset_1000.csv
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── nginx.conf
└── README.md
```

---

## 🚀 Local Development

### Prerequisites
- Python 3.9+
- Node.js 18+

### 1. Clone & Setup Backend

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r backend/requirements.txt

# Train models (generates backend/models/*.pkl and backend/metrics.json)
python backend/train.py
```

### 2. Start FastAPI Backend

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

API docs: http://localhost:8000/docs

### 3. Start React Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

---

## 🐳 Docker Deployment

### Run with Docker Compose (Production)

```bash
docker-compose up --build
```

- Frontend: http://localhost
- Backend API: http://localhost:8000

---

## ☁️ Cloud Deployment

### Deploy Backend to Render

1. Create a new **Web Service** on [render.com](https://render.com)
2. Set **Root Directory** to `/`
3. Set **Build Command**: `pip install -r backend/requirements.txt && python backend/train.py`
4. Set **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port 8000`

### Deploy Frontend to Vercel

1. Push the `frontend/` directory to GitHub
2. Import to [vercel.com](https://vercel.com)
3. Update `API_BASE` in `App.jsx` to your Render backend URL

---

## 🌐 API Reference

### `POST /api/predict`
```json
{
  "bmi": 24.0,
  "activity_level": 1,
  "sugar_level": 95,
  "cholesterol": 180,
  "goal": 1,
  "model_name": "xgboost"
}
```

**Response:**
```json
{
  "recommended_diet": "Balanced",
  "confidence": 98.5,
  "probabilities": { "Balanced": 98.5, "Low Carb": 1.2, ... },
  "model_used": "xgboost"
}
```

### `GET /api/metrics`
Returns evaluation metrics and confusion matrices for all 4 models.

### `GET /api/dataset-info`
Returns dataset statistics and class distribution.

---

## 🧬 Features Used

| Feature        | Description                      |
|----------------|----------------------------------|
| BMI            | Body Mass Index (auto-calculated)|
| Activity Level | 0=Low, 1=Medium, 2=High          |
| Sugar Level    | Blood glucose (mg/dL)            |
| Cholesterol    | Total cholesterol (mg/dL)        |
| Goal           | 0=Gain, 1=Maintain, 2=Lose       |

## 🥗 Diet Classes

- 🥗 **Balanced** — All food groups in right proportions
- 🥑 **Low Carb** — Reduces refined carbs, high healthy fats
- 💪 **High Protein** — Muscle building & active lifestyles
- ❤️ **Heart Healthy** — Low saturated fat, omega-3 rich
- 🩸 **Diabetic** — Low GI, high fibre, blood sugar control

---

## 👨‍💻 Author

**Rushikesh Davange** — [GitHub](https://github.com/davange-rushikesh)

Built with: Python · FastAPI · Scikit-learn · XGBoost · React · Vite
