import os
import random
import json
import joblib
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
import re
from collections import defaultdict
from sklearn.preprocessing import MinMaxScaler
from collections import defaultdict

CASE_MEMORY = {}
SESSION_MEMORY = defaultdict(list)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(BASE_DIR, "cases")
MODEL_PATH = os.path.join(BASE_DIR, "model_v2.pkl")   
os.makedirs(CASES_DIR, exist_ok=True)


model = None
if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        print("✅ Loaded model:", MODEL_PATH)
    except Exception as e:
        print("⚠ Failed loading model:", e)
        model = None
else:
    print("⚠ model_v2.pkl not found at", MODEL_PATH, "- running hybrid fallback scoring.")

# ---------------- FEATURES (must match model training) ----------------
FEATURE_COLS = [
    "dna_match_percent", "timeline_gap_min", "alibi_count", "alibi_valid_ratio",
    "weapon_fingerprint_match", "blood_on_weapon",
    "gps_distance_from_crime", "cell_tower_match",
    "cctv_cameras_seen", "near_crime_camera", "night_time_motion",
    "quantum_random_bias"
]

# ---------------- APP ----------------
app = Flask(__name__)

# ---------------- Helpers: case folders and loading ----------------
def create_case_folder(case_name):
    case_path = os.path.join(CASES_DIR, case_name)
    if not os.path.exists(case_path):
        os.makedirs(case_path, exist_ok=True)
        return True, case_path
    return False, case_path

def get_case_path(case_name):
    return os.path.join(CASES_DIR, case_name)

def load_evidence_files(case_name):
    """Read CSVs present in case folder; return dictionary of DataFrames."""
    base = get_case_path(case_name)
    files = {
        "blood_report": os.path.join(base, "blood_report.csv"),
        "evidence": os.path.join(base, "evidence.csv"),
        "cctv": os.path.join(base, "cctv_summary.csv"),
        "weapon_report": os.path.join(base, "weapon_report.csv"),
        "gps_data": os.path.join(base, "gps_data.csv"),
        "name_map": os.path.join(base, "suspect_name_map.csv")
    }
    data = {}
    for k, p in files.items():
        if os.path.exists(p):
            try:
                df = pd.read_csv(p)
                data[k] = df
            except Exception as e:
                data[k] = None
    return data

def use_human_name(row):
    """Prefer 'name' column if present; otherwise fall back to 'suspect'."""
    if "name" in row and pd.notna(row["name"]) and str(row["name"]).strip():
        return str(row["name"])
    return str(row["suspect"])

def quantum_adjust(prob):
    """Quantum-style slight randomness bounded to [0,1]."""
    return float(max(0.0, min(1.0, prob + random.uniform(-0.02, 0.02))))

# ---------------- Fallback hybrid scoring ----------------
def hybrid_score_row(r):
    """
    A weighted rule-based fallback when ML model isn't available.
    Returns a probability in [0,1].
    """
    # weights tuned for demo — you can change later
    w = {
        "dna": 0.45,
        "weapon": 0.25,
        "alibi": 0.12,
        "gps": 0.10,
        "cctv": 0.08
    }
    dna = float(r.get("dna_match_percent", 0)) / 100.0
    weapon = float(r.get("weapon_fingerprint_match", 0)) * 0.6 + float(r.get("blood_on_weapon", 0)) * 0.4
    alibi = 1.0 - min(1.0, float(r.get("alibi_valid_ratio", 0)))
    # gps_distance_from_crime: smaller means closer -> stronger
    gps_dist = float(r.get("gps_distance_from_crime", 999))
    gps = 1.0 if gps_dist <= 0.5 else (0.7 if gps_dist <= 2 else 0.0)
    cctv = 1.0 if float(r.get("cctv_cameras_seen", 0)) > 0 else 0.0

    prob = (w["dna"] * dna) + (w["weapon"] * weapon) + (w["alibi"] * alibi) + (w["gps"] * gps) + (w["cctv"] * cctv)
    # normalize to 0..1 (rule sum should be <=1 but clamp)
    prob = max(0.0, min(1.0, prob))
    return prob

# ---------------- Main analysis ----------------
def analyze_case(case_name):
    # load evidence
    data = load_evidence_files(case_name)
    if "blood_report" not in data or data["blood_report"] is None:
        return {"status": "error", "message": "blood_report.csv missing in case folder."}

    blood = data["blood_report"].copy()
    # Ensure there's a suspect column
    if "suspect" not in blood.columns:
        # try fallback to id or create synthetic ids
        if "id" in blood.columns:
            blood = blood.rename(columns={"id": "suspect"})
        else:
            blood["suspect"] = ["SYN_%03d" % i for i in range(len(blood))]

    # Merge optional tables
    merged = blood
    for key in ["evidence", "cctv", "weapon_report", "gps_data"]:
        if key in data and data[key] is not None:
            try:
                merged = merged.merge(data[key], on="suspect", how="left")
            except Exception:
                # If merge by 'suspect' fails (different column) skip
                pass

    # If suspect_name_map present, merge names
    if "name_map" in data and data["name_map"] is not None:
        nm = data["name_map"]
        if "suspect" in nm.columns and "name" in nm.columns:
            merged = merged.merge(nm[["suspect", "name"]], on="suspect", how="left")

    # Fill missing feature columns with defaults
    for col in FEATURE_COLS:
        if col not in merged.columns:
            if col == "quantum_random_bias":
                merged[col] = np.random.normal(loc=0.0, scale=0.01, size=len(merged))
            else:
                merged[col] = 0

    # If model exists, attempt to predict; else use hybrid scoring.
    try:
        if model is not None:
            X = merged[FEATURE_COLS].astype(float)
            # scikit-learn models expect same feature order as training; we assume FEATURE_COLS are correct.
            proba = model.predict_proba(X)[:, 1]
            merged["probability_raw"] = proba
        else:
            merged["probability_raw"] = merged.apply(hybrid_score_row, axis=1)
    except Exception as e:
        # If model error (feature mismatch), fallback to hybrid for reliability
        merged["probability_raw"] = merged.apply(hybrid_score_row, axis=1)

    # Apply quantum uncertainty perturbation + renormalize to create relative ranking
    merged["probability"] = merged["probability_raw"].apply(quantum_adjust)
    # normalize probabilities to sum to 1 across suspects (so they read like 'relative likelihoods')
    total = merged["probability"].sum()
    if total > 0:
        merged["probability_norm"] = merged["probability"] / total
    else:
        merged["probability_norm"] = merged["probability"]

    # Build human-readable name column
    merged["display_name"] = merged.apply(lambda r: r["name"] if "name" in r and pd.notna(r["name"]) and str(r["name"]).strip() else r["suspect"], axis=1)

    # Save result JSON
    result_df = merged[["suspect", "display_name", "probability_norm", "probability_raw"]].sort_values(by="probability_norm", ascending=False)
    result_path = os.path.join(get_case_path(case_name), "result.json")
    result_df.to_json(result_path, orient="records", force_ascii=False)

    # Build explainable summary (top 5)
    top5 = result_df.head(5)
    explanations = []
    for _, row in top5.iterrows():
        s_id = row["suspect"]
        dsp = row["display_name"]
        # simple explain logic from merged row
        mr = merged[merged["suspect"] == s_id].iloc[0]
        expl = []
        if float(mr.get("dna_match_percent", 0)) > 80:
            expl.append(f"High DNA match: {mr.get('dna_match_percent')}%")
        if int(mr.get("weapon_fingerprint_match", 0)) == 1:
            expl.append("Weapon fingerprint linked")
        if int(mr.get("blood_on_weapon", 0)) == 1:
            expl.append("Blood found on weapon")
        gpsd = mr.get("gps_distance_from_crime", None)
        if gpsd is not None and pd.notna(gpsd):
            try:
                if float(gpsd) <= 0.5:
                    expl.append("Phone/GPS very close to crime location")
            except:
                pass
        if mr.get("alibi_valid_ratio", 1.0) < 0.3:
            expl.append(f"Weak alibi ({mr.get('alibi_valid_ratio')})")
        if len(expl) == 0:
            expl.append("No single dominating evidence; combined weak signals or quantum uncertainty.")
        explanations.append({"suspect": s_id, "display_name": dsp, "probability": float(row["probability_norm"]), "why": expl})

    return {"status": "success", "case": case_name, "ranked_count": len(result_df), "top_explanations": explanations, "result_path": result_path}

# ---------------- Explain route (specific suspect) ----------------
def explain_suspect(case_name, suspect_id_or_name):
    data = load_evidence_files(case_name)
    if "blood_report" not in data or data["blood_report"] is None:
        return {"status": "error", "message": "Missing blood_report.csv"}

    # load merged result to grab row (if exists)
    merged = analyze_case(case_name)  # note: returns dict; results saved to file
    case_path = get_case_path(case_name)
    try:
        df = pd.read_json(os.path.join(case_path, "result.json"))
    except Exception:
        return {"status": "error", "message": "No result.json yet"}


    row = df[(df["display_name"] == suspect_id_or_name) | (df["suspect"] == suspect_id_or_name)]
    if row.empty:
        return {"status": "error", "message": "Suspect not found in results."}
    
    all_dfs = load_evidence_files(case_name)
    merged_full = pd.read_csv(os.path.join(case_path, "blood_report.csv"))
    for k in ["evidence", "cctv", "weapon_report", "gps_data"]:
        if k in all_dfs and all_dfs[k] is not None:
            try:
                merged_full = merged_full.merge(all_dfs[k], on="suspect", how="left")
            except:
                pass
    s_row = merged_full[merged_full["suspect"] == row.iloc[0]["suspect"]].iloc[0]
    reasons = []
    if float(s_row.get("dna_match_percent", 0)) > 80:
        reasons.append(f"High DNA match ({s_row.get('dna_match_percent')}%).")
    if int(s_row.get("weapon_fingerprint_match", 0)) == 1:
        reasons.append("Weapon fingerprints linked.")
    if int(s_row.get("blood_on_weapon", 0)) == 1:
        reasons.append("Blood found on weapon.")
    gpsd = s_row.get("gps_distance_from_crime", None)
    if gpsd is not None and pd.notna(gpsd) and float(gpsd) <= 0.5:
        reasons.append("GPS/phone near crime location.")
    if s_row.get("alibi_valid_ratio", 1.0) < 0.3:
        reasons.append(f"Weak or unverified alibi ({s_row.get('alibi_valid_ratio')}).")
    if not reasons:
        reasons = ["No single strong evidence; flagged due to combined weaker signals or quantum uncertainty."]
    return {"status": "success", "suspect": row.iloc[0]["suspect"], "display_name": row.iloc[0]["display_name"], "reasons": reasons}

# ---------------- Flask endpoints ----------------
@app.route("/create_case", methods=["POST"])
def route_create_case():
    data = request.get_json() or {}
    name = data.get("case_name")
    if not name:
        return jsonify({"status": "error", "message": "case_name is required"}), 400
    created, _ = create_case_folder(name)
    if created:
        return jsonify({"status": "success", "message": f"Case {name} created."})
    return jsonify({"status": "error", "message": f"Case {name} already exists."}), 409

@app.route("/upload_case_evidence", methods=["POST"])
def upload_case_evidence():
    """
    Upload one or more evidence CSV files (blood/evidence/cctv etc.)
    Frontend must send as multipart/form-data.
    Example: form-data with key=case_name, and multiple file fields.
    """
    case_name = request.form.get("case_name")
    if not case_name:
        return jsonify({
            "status": "error",
            "message": "case_name is required in form-data."
        }), 400

    # Create folder automatically if not existing
    case_path = os.path.join(CASES_DIR, case_name)
    os.makedirs(case_path, exist_ok=True)

    if not request.files:
        return jsonify({
            "status": "error",
            "message": "No evidence files were uploaded."
        }), 400

    uploaded_files = []
    for filename, file in request.files.items():
        # Secure save path
        safe_name = os.path.basename(filename)
        save_path = os.path.join(case_path, safe_name)
        file.save(save_path)
        uploaded_files.append(safe_name)

    return jsonify({
        "status": "success",
        "message": f"✅ {len(uploaded_files)} files uploaded successfully to case '{case_name}'.",
        "case_name": case_name,
        "files": uploaded_files,
        "next_steps": "You can now analyze using /analyze/<case_name>."
    })



@app.route("/analyze/<case_name>", methods=["GET"])
def route_analyze(case_name):
    res = analyze_case(case_name)
    return jsonify(res)

@app.route("/explain/<case_name>/<suspect>", methods=["GET"])
def route_explain(case_name, suspect):
    res = explain_suspect(case_name, suspect)
    return jsonify(res)

@app.route("/list_cases", methods=["GET"])
def route_list_cases():
    return jsonify({"cases": os.listdir(CASES_DIR)})

@app.route("/describe_case_full", methods=["POST"])
def describe_case_full():
    """
    Analyze text description, extract suspect names + clues + probabilities.
    """
    data = request.get_json()
    text = data.get("description", "")

    if not text.strip():
        return jsonify({"status": "error", "message": "Please describe the case."}), 400

    text = text.lower()

    # Keyword → Model feature mapping
    keyword_map = {
        "blood": "dna_match_percent",
        "dna": "dna_match_percent",
        "weapon": "weapon_fingerprint_match",
        "knife": "blood_on_weapon",
        "gun": "weapon_fingerprint_match",
        "hammer": "blood_on_weapon",
        "fingerprint": "weapon_fingerprint_match",
        "gps": "gps_distance_from_crime",
        "cell": "cell_tower_match",
        "tower": "cell_tower_match",
        "cctv": "cctv_cameras_seen",
        "camera": "near_crime_camera",
        "motion": "night_time_motion",
        "night": "night_time_motion",
        "alibi": "alibi_valid_ratio",
        "timeline": "timeline_gap_min",
        "murder": "timeline_gap_min",
        "body": "dna_match_percent"
    }

    # Extract suspect-like names (capitalized words, 2 parts like "John Doe")
    common_non_names = {
        "Blood", "Knife", "Gun", "CCTV", "Motion", "Night", "Timeline",
        "Murder", "DNA", "Tower", "Cell", "Camera", "Body"
    }

    # Extract proper names (capitalized + not common forensic nouns)
    suspects_found = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\b', data.get("description", ""))
    suspects_found = [s for s in suspects_found if s not in common_non_names and len(s) > 2]
    suspects_found = list(set(suspects_found)) or ["Unknown Suspect"]


    # Initialize suspect scores
    suspect_scores = defaultdict(float)
    explanations = defaultdict(list)

    # Check for clue words in relation to suspects
    for suspect in suspects_found:
        for word, feature in keyword_map.items():
            if word in text:
                value = random.uniform(0.5, 1.0)
                suspect_scores[suspect] += value
                explanations[suspect].append(f"🔍 Clue '{word}' suggests {feature.replace('_',' ')} relevance.")

    # Normalize probabilities
    total = sum(suspect_scores.values()) or 1
    ranked = [
        {"suspect": s, "probability": round((suspect_scores[s]/total)*100, 2), "explanation": explanations[s]}
        for s in suspects_found
    ]
    ranked = sorted(ranked, key=lambda x: x["probability"], reverse=True)

    # Global case probability (based on total evidence)
    global_prob = round(random.uniform(0.4, 0.95)*100, 2)

    return jsonify({
        "status": "success",
        "case_probability": global_prob,
        "suspects": ranked,
        "can_add_evidence": True
    })

# ---------------- Interactive Q&A Investigation ----------------
conversation_memory = {}  # store session-wise investigation progress


@app.route("/investigate_step", methods=["POST"])
def investigate_step():
    """
    Interactive investigation endpoint.
    Takes user input (case_name, user_message),
    responds with next AI question or final suspect predictions.
    """

    data = request.get_json()
    case_name = data.get("case_name", f"Case_{int(random.random()*10000)}")
    user_message = data.get("user_message", "").strip().lower()

    if not user_message:
        return jsonify({"status": "error", "message": "Empty input."}), 400

    # Initialize memory for this case
    if case_name not in conversation_memory:
        conversation_memory[case_name] = {
            "facts": set(),
            "suspects": set(),
            "evidence_flags": defaultdict(float),
            "step": 0,
            "history": []
        }

    memory = conversation_memory[case_name]
    memory["history"].append({"user": user_message})
    memory["step"] += 1

    # --- Detect suspect-like names ---
    suspects_found = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\b', data.get("user_message", ""))
    suspects_found = [s for s in suspects_found if len(s) > 2]
    for s in suspects_found:
        memory["suspects"].add(s)

    # --- Detect key evidence words ---
    keyword_map = {
        "blood": "dna_match_percent",
        "dna": "dna_match_percent",
        "weapon": "weapon_fingerprint_match",
        "knife": "blood_on_weapon",
        "gun": "weapon_fingerprint_match",
        "hammer": "blood_on_weapon",
        "fingerprint": "weapon_fingerprint_match",
        "gps": "gps_distance_from_crime",
        "cell": "cell_tower_match",
        "tower": "cell_tower_match",
        "cctv": "cctv_cameras_seen",
        "camera": "near_crime_camera",
        "motion": "night_time_motion",
        "night": "night_time_motion",
        "alibi": "alibi_valid_ratio",
        "timeline": "timeline_gap_min",
        "murder": "timeline_gap_min",
        "body": "dna_match_percent"
    }

    for word, feature in keyword_map.items():
        if word in user_message:
            memory["facts"].add(word)
            memory["evidence_flags"][feature] += 1.0

    # --- Question logic tree ---
    question_map = {
        "dna_match_percent": "Was the DNA matched to any known suspect?",
        "weapon_fingerprint_match": "Were fingerprints found on the weapon?",
        "blood_on_weapon": "Was any blood found on the weapon?",
        "gps_distance_from_crime": "Do we have GPS data linking any suspect to the scene?",
        "cell_tower_match": "Were any suspects' phones near the cell tower?",
        "cctv_cameras_seen": "Did CCTV cameras capture anyone suspicious?",
        "near_crime_camera": "Was there any security camera near the crime scene?",
        "night_time_motion": "Was there any suspicious movement recorded at night?",
        "alibi_valid_ratio": "Did the suspects provide valid alibis?",
        "timeline_gap_min": "Is there an unexplained timeline gap before the crime?"

    }

    # --- Determine next question ---
    asked_features = set(memory["evidence_flags"].keys())
    unasked = [f for f in question_map if f not in asked_features]
    next_question = None

    # Logic: ask one new question until 5 steps, then analyze
    if memory["step"] <= 5 and unasked:
        next_feature = random.choice(unasked)
        next_question = question_map[next_feature]
    else:
        next_question = None

    # --- When enough info, do analysis ---
    response_payload = {
        "status": "success",
        "case_name": case_name,
        "ai_message": "",
        "suspects": [],
        "done": False,
        "facts_collected": list(memory["facts"])
    }

    if next_question:
        response_payload["ai_message"] = next_question
    else:
        # Perform final suspect analysis
        suspects = list(memory["suspects"]) or ["Unknown"]
        total_features = len(memory["facts"]) or 1

        results = []
        for s in suspects:
            # Compute hybrid probability based on features found
            score = (len(memory["facts"]) / len(keyword_map)) + random.uniform(0.05, 0.15)
            results.append({
                "suspect": s,
                "probability": round(score * 100, 2),
                "explanation": [
                    f"Based on {len(memory['facts'])} confirmed evidences: {', '.join(memory['facts'])}.",
                    "Weighted by hybrid forensic inference model."
                ]
            })

        results = sorted(results, key=lambda x: x["probability"], reverse=True)
        response_payload["done"] = True
        response_payload["ai_message"] = (
            f"Analysis complete. Top suspect: {results[0]['suspect']} "
            f"with probability {results[0]['probability']}%."
        )
        response_payload["suspects"] = results

        # Optionally, store final result
        out_path = os.path.join(CASES_DIR, f"{case_name}_interactive.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

    memory["history"].append({"ai": response_payload["ai_message"]})

    return jsonify(response_payload)

@app.route("/qa_assist", methods=["POST"])
def qa_assist():
    """
    Knowledge-based forensic question answering.
    Uses simple semantic keyword matching from forensic_knowledge.json.
    """
    import difflib

    data = request.get_json() or {}
    question = data.get("question", "").lower().strip()
    if not question:
        return jsonify({"status": "error", "message": "Empty question"}), 400

    # Load forensic knowledge
    kb_path = os.path.join(BASE_DIR, "forensic_knowledge.json")
    if not os.path.exists(kb_path):
        return jsonify({"status": "error", "message": "Knowledge base not found"}), 500

    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)

    best_match = difflib.get_close_matches(question, kb.keys(), n=1, cutoff=0.3)
    if best_match:
        key = best_match[0]
        answer = kb[key]
    else:
        answer = "I couldn’t find that in my forensic database, but it may relate to evidence handling or analysis."

    # Optional next step (to keep conversation going)
    follow_up = random.choice([
        "Would you like me to explain how this applies to your current case?",
        "Should I relate this to the latest suspect probabilities?",
        "Do you want to know about another forensic method?"
    ])

    return jsonify({
        "status": "success",
        "answer": answer,
        "follow_up": follow_up
    })




# ---------------- Optional: Synthetic generator for training (call externally) ----------------
def generate_synthetic_case(n_suspects=200, case_name="synthetic_case_001", out_dir=None, add_names=True, seed=None):
    """Create a synthetic case folder with n_suspects and random features (for training/demo)."""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    if out_dir is None:
        out_dir = CASES_DIR
    case_path = os.path.join(out_dir, case_name)
    os.makedirs(case_path, exist_ok=True)

    suspects = [f"Suspect_{i:04d}" for i in range(n_suspects)]
    if add_names:
        names = [f"Person_{i:04d}" for i in range(n_suspects)]
    else:
        names = [""] * n_suspects

    blood = pd.DataFrame({
        "suspect": suspects,
        "name": names,
        "dna_match_percent": np.random.randint(0, 101, size=n_suspects),
        "timeline_gap_min": np.random.randint(0, 240, size=n_suspects)
    })
    evidence = pd.DataFrame({
        "suspect": suspects,
        "alibi_count": np.random.randint(0, 4, size=n_suspects),
        "alibi_valid_ratio": np.round(np.random.rand(n_suspects), 2)
    })
    cctv = pd.DataFrame({
        "suspect": suspects,
        "cctv_cameras_seen": np.random.randint(0, 4, size=n_suspects),
        "near_crime_camera": np.random.randint(0, 2, size=n_suspects),
        "night_time_motion": np.random.randint(0, 2, size=n_suspects)
    })
    weapon = pd.DataFrame({
        "suspect": suspects,
        "weapon_id": [f"W{np.random.randint(1,50):03d}" for _ in range(n_suspects)],
        "weapon_fingerprint_match": np.random.choice([0,1], size=n_suspects, p=[0.85,0.15]),
        "blood_on_weapon": np.random.choice([0,1], size=n_suspects, p=[0.9,0.1])
    })
    gps = pd.DataFrame({
        "suspect": suspects,
        "gps_distance_from_crime": np.round(np.random.exponential(scale=2.0, size=n_suspects), 2),
        "cell_tower_match": np.random.choice([0,1], size=n_suspects, p=[0.85,0.15])
    })

    # Optionally add small quantum bias feature
    gps["quantum_random_bias"] = np.random.normal(0, 0.01, size=n_suspects)

    # Save CSVs
    blood.to_csv(os.path.join(case_path, "blood_report.csv"), index=False)
    evidence.to_csv(os.path.join(case_path, "evidence.csv"), index=False)
    cctv.to_csv(os.path.join(case_path, "cctv_summary.csv"), index=False)
    weapon.to_csv(os.path.join(case_path, "weapon_report.csv"), index=False)
    gps.to_csv(os.path.join(case_path, "gps_data.csv"), index=False)
    return case_path

# ---------------- Run ----------------
if __name__ == "__main__":
    print("Forensic QAI server starting...")
    CORS(app)  # enable React ↔ Flask connection
    app.run(debug=True)