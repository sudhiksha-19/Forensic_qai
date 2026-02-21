import pandas as pd
import numpy as np
import random

def generate_case_data(n=10000):
    data = []
    weapon_types = ["Knife", "Handgun", "Poison", "Blunt Object"]

    for i in range(n):
        case_id = f"CASE_{i:05d}"

        for s in range(random.randint(1, 4)):  # 1–4 suspects per case
            suspect_id = f"SUS_{random.randint(1, 9999):04d}"

            # --- Core forensic evidence ---
            dna = np.clip(np.random.normal(60, 20), 0, 100)
            timeline = abs(np.random.normal(30, 15))
            alibi_count = random.randint(0, 3)
            alibi_valid = round(random.uniform(0, 1), 2)
            
            # --- Weapon Evidence ---
            weapon = random.choice(weapon_types)
            fingerprint_match = round(np.clip(np.random.normal(50, 30), 0, 100), 2)
            blood_on_weapon = 1 if fingerprint_match > 70 and dna > 70 else 0

            # --- GPS + CCTV Evidence ---
            gps_distance = abs(np.random.normal(200, 100))  # meters away
            cell_tower_match = 1 if gps_distance < 300 else 0
            cctv_seen = random.randint(0, 5)
            near_crime = 1 if gps_distance < 100 or cctv_seen > 2 else 0
            cctv_nearby = near_crime

            night_motion = random.randint(0, 1)

            # --- Quantum Uncertainty (Superposition-Inspired Randomness) ---
            quantum_bias = random.uniform(-0.07, 0.07)

            # --- Final guilt decision with uncertainty ---
            guilt_score = (
                0.35 * (dna > 80) +
                0.20 * (blood_on_weapon) +
                0.15 * (fingerprint_match > 70) +
                0.10 * (cell_tower_match) +
                0.10 * (near_crime) +
                0.10 * (night_motion)
            ) + quantum_bias

            is_guilty = 1 if guilt_score > 0.52 else 0

            data.append([
                case_id, suspect_id, dna, timeline, alibi_count, alibi_valid,
                fingerprint_match, blood_on_weapon, weapon, gps_distance, 
                cell_tower_match, cctv_seen, cctv_nearby, night_motion, 
                quantum_bias, is_guilty
            ])

    columns = [
        "case_id", "suspect", "dna_match_percent", "timeline_gap_min", 
        "alibi_count", "alibi_valid_ratio", 
        "weapon_fingerprint_match", "blood_on_weapon", "weapon_type",
        "gps_distance_from_crime", "cell_tower_match", 
        "cctv_cameras_seen", "near_crime_camera", "night_time_motion", 
        "quantum_random_bias", "is_guilty"
    ]

    return pd.DataFrame(data, columns=columns)

if __name__ == "__main__":
    print("Generating improved forensic dataset...")
    df = generate_case_data(10000)
    df.to_csv("synthetic_forensic_cases_v2.csv", index=False)
    print("✅ Dataset saved as synthetic_forensic_cases_v2.csv")
