import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# 1. Load upgraded dataset
df = pd.read_csv("synthetic_forensic_cases_v2.csv")
print("✅ Dataset loaded:", df.shape)

# 2. Define feature columns to train on
FEATURE_COLS = [
    "dna_match_percent",
    "timeline_gap_min",
    "alibi_count",
    "alibi_valid_ratio",
    "weapon_fingerprint_match",
    "blood_on_weapon",
    "gps_distance_from_crime",
    "cell_tower_match",
    "cctv_cameras_seen",
    "near_crime_camera",
    "night_time_motion",
    "quantum_random_bias"
]

X = df[FEATURE_COLS]
y = df["is_guilty"]

# 3. Split: Training = 80% | Testing = 20%
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Train AI model
model = GradientBoostingClassifier()
model.fit(X_train, y_train)

# 5. Evaluate model
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("\n🎯 Model Training Complete!")
print("✅ Accuracy:", round(accuracy * 100, 2), "%")
print("\n📊 Classification Report:\n", classification_report(y_test, y_pred))

# 6. Save model
joblib.dump(model, "model_v2.pkl")
print("\n💾 Model saved as model_v2.pkl")
print("✅ Ready to connect with Flask API")
