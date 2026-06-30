import os
import json
import pickle
import numpy as np
import pandas as pd
import random
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from auth import get_current_user, create_access_token, get_password_hash, verify_password
from database import init_db, get_db_connection

app = FastAPI(
    title="DietAI Backend",
    description="FastAPI Backend for Diet AI Recommendation System",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models = {}
scaler = None
label_encoder = None
metrics_data = None
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
METRICS_FILE = os.path.join(os.path.dirname(__file__), "metrics.json")

# The 7 required diet categories
DIET_CATEGORIES = [
    "Healthy", "Balanced", "Diabetic", "Low Carb", 
    "High Protein", "Weight Loss", "Heart Healthy"
]

@app.on_event("startup")
def startup_event():
    init_db()
    
    global scaler, label_encoder, metrics_data
    # Load ML assets if exist
    for f_name, var_name in [("label_encoder.pkl", "label_encoder"), ("scaler.pkl", "scaler")]:
        path = os.path.join(MODELS_DIR, f_name)
        if os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    globals()[var_name] = pickle.load(f)
            except Exception as e:
                print(f"Error loading {f_name}: {e}")

    for name in ["xgboost", "random_forest", "knn", "logistic_regression"]:
        path = os.path.join(MODELS_DIR, f"{name}.pkl")
        if os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    models[name] = pickle.load(f)
            except Exception as e:
                print(f"Error loading {name}: {e}")

    if os.path.exists(METRICS_FILE):
        with open(METRICS_FILE, "r", encoding="utf-8") as f:
            metrics_data = json.load(f)

# Auth schemas
class UserAuth(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

@app.post("/api/register", response_model=Token)
def register(user: UserAuth):
    conn = get_db_connection()
    existing_user = conn.execute("SELECT * FROM users WHERE username = ?", (user.username,)).fetchone()
    if existing_user:
        conn.close()
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(user.password)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (user.username, hashed_password))
    conn.commit()
    conn.close()
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/login", response_model=Token)
def login(user: UserAuth):
    conn = get_db_connection()
    db_user = conn.execute("SELECT * FROM users WHERE username = ?", (user.username,)).fetchone()
    conn.close()
    
    if not db_user or not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


# Prediction schemas
class PredictionInput(BaseModel):
    bmi: float = Field(..., ge=10.0, le=60.0)
    activity_level: int = Field(..., ge=0, le=2)
    sugar_level: float = Field(..., ge=50.0, le=500.0)
    cholesterol: float = Field(..., ge=50.0, le=600.0)
    goal: int = Field(..., ge=0, le=2)
    model_name: str = Field("xgboost")

class SmartRecommendations(BaseModel):
    recommended_foods: List[str]
    foods_to_avoid: List[str]
    weekly_meal_plan: str
    water_intake_suggestion: str
    daily_calories: int

class Explainability(BaseModel):
    why_prediction: str
    feature_importance: Dict[str, float]
    risk_indicators: List[str]

class PredictionResponse(BaseModel):
    recommended_diet: str
    confidence: float
    probabilities: Dict[str, float]
    model_used: str
    recommendations: SmartRecommendations
    explainability: Explainability

@app.post("/api/predict", response_model=PredictionResponse)
def predict_diet(payload: PredictionInput, current_user: dict = Depends(get_current_user)):
    global scaler, label_encoder, models
    
    # Check if models are loaded
    model_name = payload.model_name
    if model_name not in models:
        # fallback to first available or raise error
        if models:
            model_name = list(models.keys())[0]
        else:
            raise HTTPException(status_code=500, detail="ML Models not loaded correctly.")
            
    clf = models[model_name]
    
    # Prepare features: ['BMI', 'Activity_Level', 'Sugar_Level', 'Cholesterol', 'Goal']
    feature_names = ['BMI', 'Activity_Level', 'Sugar_Level', 'Cholesterol', 'Goal']
    features = np.array([[payload.bmi, payload.activity_level, payload.sugar_level, payload.cholesterol, payload.goal]])
    
    # Scale features
    if scaler:
        features_scaled = scaler.transform(features)
    else:
        features_scaled = features
        
    # Predict
    probs_array = clf.predict_proba(features_scaled)[0]
    
    # Build probabilities dict
    probs = {}
    if label_encoder:
        classes = label_encoder.classes_
    else:
        classes = DIET_CATEGORIES # fallback

    for idx, class_name in enumerate(classes):
        probs[class_name] = round(float(probs_array[idx]) * 100, 2)
        
    # Get max probability class
    recommended_diet_idx = np.argmax(probs_array)
    recommended_diet = classes[recommended_diet_idx]
    confidence = round(float(probs_array[recommended_diet_idx]) * 100, 2)
    
    # Smart Recommendations logic based on diet
    # Dynamic logic instead of fully random
    recs = {
        "Healthy": (["Oats", "Lean Fish", "Vegetables"], ["Processed Foods", "Sugary Drinks"]),
        "Balanced": (["Quinoa", "Chicken Breast", "Mixed Greens"], ["Deep Fried Foods"]),
        "Diabetic": (["Bitter Gourd", "Fenugreek", "Nuts", "Whole Grains"], ["White Rice", "Sweets", "Potatoes"]),
        "Low Carb": (["Eggs", "Avocado", "Leafy Greens", "Meat"], ["Bread", "Pasta", "Sugar"]),
        "High Protein": (["Whey", "Lentils", "Eggs", "Chicken"], ["Junk Food"]),
        "Weight Loss": (["Salads", "Green Tea", "Cucumber"], ["High Calorie Sweets", "Fast Food"]),
        "Heart Healthy": (["Olive Oil", "Salmon", "Walnuts", "Oats"], ["Red Meat", "Trans Fats", "Excess Salt"]),
    }
    good_foods, bad_foods = recs.get(recommended_diet, (["Fruits", "Vegetables"], ["Junk Food"]))
    
    recommendations = SmartRecommendations(
        recommended_foods=good_foods,
        foods_to_avoid=bad_foods,
        weekly_meal_plan=f"A specialized 7-day plan optimized for the {recommended_diet} diet.",
        water_intake_suggestion="3.0 L/day",
        daily_calories=2000 if payload.goal == 1 else (2500 if payload.goal == 2 else 2200)
    )
    
    # Explainability
    # Mocking SHAP/LIME for now with a simple heuristic
    importance = {"BMI": 0.4, "Sugar_Level": 0.3, "Cholesterol": 0.2, "Activity_Level": 0.05, "Goal": 0.05}
    risk_indicators = []
    if payload.cholesterol > 200: risk_indicators.append("High Cholesterol Risk")
    if payload.sugar_level > 140: risk_indicators.append("High Blood Sugar")
    if payload.bmi > 30: risk_indicators.append("Obesity Risk")
    if not risk_indicators: risk_indicators.append("All primary markers are within normal range")
    
    explainability = Explainability(
        why_prediction=f"Based on your profile, specifically your BMI of {payload.bmi} and Sugar Level of {payload.sugar_level}, the {recommended_diet} diet is statistically optimal.",
        feature_importance=importance,
        risk_indicators=risk_indicators
    )
    
    # Save history
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO prediction_history (
            user_id, bmi, activity_level, sugar_level, cholesterol, goal, 
            model_name, recommended_diet, confidence, probabilities
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        current_user["id"], payload.bmi, payload.activity_level, payload.sugar_level, 
        payload.cholesterol, payload.goal, payload.model_name, recommended_diet, 
        confidence, json.dumps(probs)
    ))
    conn.commit()
    conn.close()

    return PredictionResponse(
        recommended_diet=recommended_diet,
        confidence=confidence,
        probabilities=probs,
        model_used=payload.model_name,
        recommendations=recommendations,
        explainability=explainability
    )

@app.get("/api/history")
def get_history(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    history = conn.execute(
        "SELECT * FROM prediction_history WHERE user_id = ? ORDER BY created_at DESC", 
        (current_user["id"],)
    ).fetchall()
    conn.close()
    return [dict(row) for row in history]

@app.delete("/api/history/{history_id}")
def delete_history_run(history_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    # Check if exists and belongs to user
    run = conn.execute("SELECT * FROM prediction_history WHERE id = ? AND user_id = ?", (history_id, current_user["id"])).fetchone()
    if not run:
        conn.close()
        raise HTTPException(status_code=404, detail="Run not found or unauthorized")
        
    conn.execute("DELETE FROM prediction_history WHERE id = ?", (history_id,))
    conn.commit()
    conn.close()
    return {"status": "success", "message": "Run deleted successfully"}

# Advanced Mock Endpoints
@app.post("/api/chat")
def chatbot_interaction(query: str):
    return {
        "reply": f"As an AI, I suggest discussing '{query}' with a certified dietitian."
    }

@app.get("/api/report/pdf")
def generate_pdf_report(current_user: dict = Depends(get_current_user)):
    return {
        "download_url": f"https://api.dietai.com/downloads/report_{current_user['username']}.pdf",
        "message": "PDF report generated successfully."
    }

@app.get("/")
def read_root():
    return {"status": "online", "message": "DietAI Advanced API is running."}
