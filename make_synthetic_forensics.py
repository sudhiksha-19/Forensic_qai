# make_synthetic_forensics.py
import os, json, random, math
import numpy as np
import pandas as pd

random.seed(42); np.random.seed(42)

OUT = "datasets/synthetic_case"
os.makedirs(OUT, exist_ok=True)

N_SUSPECTS = 500
SUSPECTS = [f"Suspect_{i:04d}" for i in range(N_SUSPECTS)]

# --- Blood / DNA ---
rows = []
for s in SUSPECTS:
    # true culprit signal will later correlate across modalities
    base = np.random.beta(2,5)  # skew low by default
    # small fraction are high DNA matches
    dna = int(100 * (base + np.random.normal(0, 0.05)))
    dna = max(0, min(100, dna))
    rows.append({"suspect": s, "dna_match_percent": dna})
blood = pd.DataFrame(rows)
blood.to_csv(os.path.join(OUT, "blood_report.csv"), index=False)

# --- Alibi / Timeline ---
# For each suspect: number of alibi statements, % valid, and a “timeline gap” feature from CCTV
rows = []
for s in SUSPECTS:
    n_alibi = np.random.randint(0, 6)
    valid_ratio = np.clip(np.random.beta(3, 3), 0, 1) if n_alibi>0 else 0.0
    # timeline gap: minutes unaccounted near crime-window (0–120)
    timeline_gap = max(0, np.random.normal(50, 25))
    rows.append({
        "suspect": s,
        "alibi_count": n_alibi,
        "alibi_valid_ratio": round(valid_ratio, 2),
        "timeline_gap_min": int(timeline_gap)
    })
evidence = pd.DataFrame(rows)
evidence.to_csv(os.path.join(OUT, "evidence.csv"), index=False)

# --- Weapon link ---
# Some suspects are linked to recovered weapon(s)
weap_rows = []
for s in SUSPECTS:
    linked = np.random.rand() < 0.08  # ~8% have some weapon linkage
    if linked:
        wcount = np.random.choice([1,1,1,2])  # mostly single weapon
        for k in range(wcount):
            weap_rows.append({
                "weapon_id": f"W{np.random.randint(1,9999):04d}",
                "linked_to": s,
                "fp_score": round(max(0, np.random.normal(0.6, 0.2))),  # (0–1) approx
                "ballistics_match": int(np.random.rand() < 0.3)
            })
weapons = pd.DataFrame(weap_rows) if weap_rows else pd.DataFrame(
    columns=["weapon_id","linked_to","fp_score","ballistics_match"])
weapons.to_csv(os.path.join(OUT, "weapon_report.csv"), index=False)

# --- CCTV timeline events (aggregated features for training later) ---
rows = []
for s in SUSPECTS:
    cams_seen = max(0, int(np.random.normal(2, 1)))
    near_crime_cam = int(np.random.rand() < 0.15)  # seen near scene
    night_motion = int(np.random.rand() < 0.2)
    rows.append({
        "suspect": s,
        "cctv_cameras_seen": cams_seen,
        "near_crime_camera": near_crime_cam,
        "night_time_motion": night_motion
    })
cctv = pd.DataFrame(rows)
cctv.to_csv(os.path.join(OUT, "cctv_summary.csv"), index=False)

# --- Create a training table with a hidden “true culprit” logic ---
# We define a latent score mixing multiple signals (dna high, weapon link, big timeline gap, near crime cam)
joined = (blood.merge(evidence, on="suspect", how="left")
               .merge(cctv, on="suspect", how="left"))

def weapon_link_score(name):
    if weapons.empty: return 0.0
    sub = weapons[weapons["linked_to"] == name]
    if sub.empty: return 0.0
    # combine fingerprint & ballistics as small boost
    return np.clip(sub["fp_score"].fillna(0).mean()*0.5 + sub["ballistics_match"].mean()*0.5, 0, 1)

scores = []
for s, row in joined.iterrows():
    dna = row["dna_match_percent"]/100.0
    alibi = row["alibi_valid_ratio"]
    gap = row["timeline_gap_min"]
    near = row["near_crime_camera"]
    cams = row["cctv_cameras_seen"]
    wscore = weapon_link_score(row["suspect"])
    # latent “guilt” score (nonlinear-ish):
    sc = (0.52*dna) + (0.25*wscore) + (0.18*(min(gap,120)/120.0)) + (0.1*near) - (0.20*alibi)
    sc += np.random.normal(0, 0.03)
    scores.append(sc)

joined["latent_score"] = scores
# choose top ~1.2% as “primary suspect” label (class imbalance realistic)
threshold = np.quantile(joined["latent_score"], 0.988)
joined["is_primary_suspect"] = (joined["latent_score"] >= threshold).astype(int)

# Save training table
train_cols = [
    "suspect","dna_match_percent","alibi_count","alibi_valid_ratio","timeline_gap_min",
    "cctv_cameras_seen","near_crime_camera","night_time_motion","is_primary_suspect"
]
train_df = joined[train_cols].copy()
train_df.to_csv(os.path.join(OUT, "training_table.csv"), index=False)

# Also save feature config
conf = {
    "id_col": "suspect",
    "label_col": "is_primary_suspect",
    "feature_cols": [
        "dna_match_percent","alibi_count","alibi_valid_ratio","timeline_gap_min",
        "cctv_cameras_seen","near_crime_camera","night_time_motion"
    ]
}
with open(os.path.join(OUT, "feature_config.json"), "w") as f:
    json.dump(conf, f, indent=2)

print("✅ Synthetic forensic dataset created at:", OUT)
print("   Files:", ", ".join(sorted(os.listdir(OUT))))
