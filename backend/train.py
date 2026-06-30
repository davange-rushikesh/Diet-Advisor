import os
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

# Create directories if they don't exist
os.makedirs("backend/models", exist_ok=True)

# 1. Load dataset
dataset_path = "dataset/diet_recommendation_dataset_1000.csv"
print(f"Loading dataset from {dataset_path}...")
df = pd.read_csv(dataset_path)

# 2. Separate features and target
# Drop columns that are not used in training (consistent with original notebook)
X = df.drop(columns=['Diet', 'Weight_kg', 'Height_cm', 'Age', 'Gender'])
y = df['Diet']

print("Features:", X.columns.tolist())
print("Target: Diet")

# 3. Encode targets
le = LabelEncoder()
y_encoded = le.fit_transform(y)
class_names = le.classes_.tolist()
print(f"Target classes: {class_names}")

# 4. Split dataset into train and test (stratified to maintain proportions)
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

# 5. Fit scale and scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 6. Apply SMOTE to training data to handle class imbalance
smote = SMOTE(random_state=42)
X_train_resampled, y_train_resampled = smote.fit_resample(X_train_scaled, y_train)
print(f"Original training shape: {X_train.shape}")
print(f"Resampled training shape: {X_train_resampled.shape}")

# 7. Initialize models
models = {
    "xgboost": XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        eval_metric='mlogloss'
    ),
    "random_forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        random_state=42
    ),
    "knn": KNeighborsClassifier(
        n_neighbors=5,
        weights='distance'
    ),
    "logistic_regression": LogisticRegression(
        max_iter=1000,
        C=1.0,
        random_state=42
    )
}

metrics_summary = {}

# 8. Train, evaluate, and save models
for model_name, clf in models.items():
    print(f"\nTraining {model_name}...")
    clf.fit(X_train_resampled, y_train_resampled)
    
    # Save the trained model
    model_file = f"backend/models/{model_name}.pkl"
    with open(model_file, "wb") as f:
        pickle.dump(clf, f)
    print(f"Saved {model_name} model to {model_file}")
    
    # Predictions
    y_pred = clf.predict(X_test_scaled)
    
    # Metrics
    acc = accuracy_score(y_test, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
    cm = confusion_matrix(y_test, y_pred)
    
    # Convert CM to list of lists for JSON serialization
    cm_list = cm.tolist()
    
    metrics_summary[model_name] = {
        "accuracy": round(acc * 100, 2),
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1 * 100, 2),
        "confusion_matrix": cm_list
    }
    
    print(f"{model_name} Results:")
    print(f"  Accuracy:  {acc*100:.2f}%")
    print(f"  Precision: {precision*100:.2f}%")
    print(f"  Recall:    {recall*100:.2f}%")
    print(f"  F1-Score:  {f1*100:.2f}%")

# Save scaler and label encoder
with open("backend/models/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)
with open("backend/models/label_encoder.pkl", "wb") as f:
    pickle.dump(le, f)
print("\nSaved scaler and label encoder.")

# 9. Save metrics to JSON
metrics_path = "backend/metrics.json"
metrics_data = {
    "classes": class_names,
    "metrics": metrics_summary
}
with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(metrics_data, f, indent=4)
print(f"Saved evaluation metrics to {metrics_path}")
