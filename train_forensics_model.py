# train_forensics_model.py
import os, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, average_precision_score, roc_auc_score
from sklearn.ensemble import GradientBoostingClassifier

DATA_DIR = "datasets/synthetic_case"
TABLE = os.path.join(DATA_DIR, "training_table.csv")
CONF  = os.path.join(DATA_DIR, "feature_config.json")
OUT_MODEL = "models/model.pkl"
os.makedirs("models", exist_ok=True)

conf = json.load(open(CONF))
df = pd.read_csv(TABLE)

X = df[conf["feature_cols"]].copy()
y = df[conf["label_col"]].copy()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# Handle imbalance with sample_weight (simple heuristic)
pos_weight = (len(y_train) - y_train.sum()) / max(1, y_train.sum())
sample_weight = np.where(y_train==1, pos_weight, 1.0)

model = GradientBoostingClassifier(random_state=42)
model.fit(X_train, y_train, sample_weight=sample_weight)

y_prob = model.predict_proba(X_test)[:,1]
y_pred = (y_prob >= 0.5).astype(int)

print("🔎 Test metrics")
print(classification_report(y_test, y_pred, digits=4))
try:
    print("ROC AUC:", roc_auc_score(y_test, y_prob))
except:
    pass
print("Avg Precision (PR-AUC):", average_precision_score(y_test, y_prob))

# Feature importances
fi = pd.Series(model.feature_importances_, index=conf["feature_cols"]).sort_values(ascending=False)
print("\n📈 Feature importance")
print(fi)

# Save artifacts
joblib.dump(model, OUT_MODEL)
with open("models/feature_config.json", "w") as f:
    json.dump(conf, f, indent=2)

print(f"\n✅ Saved model to {OUT_MODEL}")
