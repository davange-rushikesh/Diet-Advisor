import os, pickle, json

MODELS_DIR = "models"
METRICS_FILE = "metrics.json"
models = {}
scaler = None
label_encoder = None
metrics_data = None

print("Loading label encoder and scaler...")
for f_name, var_name in [("label_encoder.pkl", "label_encoder"), ("scaler.pkl", "scaler")]:
    path = os.path.join(MODELS_DIR, f_name)
    if os.path.exists(path):
        try:
            with open(path, "rb") as f:
                globals()[var_name] = pickle.load(f)
                print(f"Loaded {f_name}")
        except Exception as e:
            print(f"Error loading {f_name}: {e}")

for name in ["xgboost", "random_forest", "knn", "logistic_regression"]:
    path = os.path.join(MODELS_DIR, f"{name}.pkl")
    if os.path.exists(path):
        try:
            print(f"Loading {name}...")
            with open(path, "rb") as f:
                models[name] = pickle.load(f)
            print(f"Loaded {name}")
        except Exception as e:
            print(f"Error loading {name}: {e}")

if os.path.exists(METRICS_FILE):
    with open(METRICS_FILE, "r", encoding="utf-8") as f:
        metrics_data = json.load(f)
        print("Loaded metrics")

print("Done")
