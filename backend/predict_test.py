import pickle
import numpy as np

# Load assets
with open("models/scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("models/label_encoder.pkl", "rb") as f:
    label_encoder = pickle.load(f)

with open("models/xgboost.pkl", "rb") as f:
    model = pickle.load(f)

# Example Data: BMI=24.0, Activity=1 (Medium), Sugar=95, Cholesterol=180, Goal=1 (Maintain)
features = np.array([[24.0, 1, 95.0, 180.0, 1]])

# Scale
features_scaled = scaler.transform(features)

# Predict
probs_array = model.predict_proba(features_scaled)[0]

# Decode
classes = label_encoder.classes_
recommended_idx = np.argmax(probs_array)
recommended_diet = classes[recommended_idx]
confidence = probs_array[recommended_idx] * 100

print("\n--- MODEL PREDICTION RESULT ---")
print(f"Recommended Diet: {recommended_diet}")
print(f"Confidence: {confidence:.2f}%")
print("Probabilities:")
for cls, prob in zip(classes, probs_array):
    print(f"  {cls}: {prob*100:.2f}%")
print("-------------------------------\n")
