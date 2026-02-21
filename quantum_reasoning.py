import pandas as pd
import numpy as np
import random
from explainable_ai import explain_suspect  # ✅ Make sure this file exists (from Step 3)

def load_data():
    blood = pd.read_csv("sample_evidence/blood_report.csv")
    evidence = pd.read_csv("sample_evidence/evidence.csv")
    weapons = pd.read_csv("sample_evidence/weapon_report.csv")
    return blood, evidence, weapons

def quantum_suspect_ranking():
    blood, evidence, weapons = load_data()
    suspects = blood["suspect"].unique()
    suspect_scores = {}

    for suspect in suspects:
        # ✅ Blood/DNA match (0–1)
        blood_match = blood[blood["suspect"] == suspect]["dna_match_percent"].values[0] / 100
        
        # ✅ Alibi strength (1 = strong, 0 = no alibi)
        alibi_data = evidence[evidence["suspect"] == suspect]
        if len(alibi_data) > 0:
            alibi_valid_count = (alibi_data["alibi_valid"] == "Yes").sum()
            alibi_score = alibi_valid_count / len(alibi_data)
        else:
            alibi_score = 0
        
        # ✅ Weapon linking probability
        weapon_score = 1 if len(weapons[weapons["linked_to"] == suspect]) > 0 else 0
        
        # ✅ Quantum-style probability (superposition logic)
        probability = (
            0.5 * blood_match +        # DNA evidence is most powerful
            0.3 * weapon_score +       # Weapon link is strong evidence
            0.2 * (1 - alibi_score)    # Weak alibi increases suspicion
        )

        # ✅ Add slight randomness like quantum collapse
        probability += random.uniform(-0.02, 0.02)
        suspect_scores[suspect] = max(probability, 0)

    # ✅ Normalize so total probability = 1
    total = sum(suspect_scores.values())
    for key in suspect_scores:
        suspect_scores[key] /= total

    return sorted(suspect_scores.items(), key=lambda x: x[1], reverse=True)

# Main Execution
if __name__ == "__main__":
    print("🔍 Quantum Forensic Suspect Ranking System")
    print("-----------------------------------------")

    ranking = quantum_suspect_ranking()
    for suspect, score in ranking:
        print(f"   {suspect}: {score:.2f}")

    # ✅ Show Most Likely Suspect + Explanation
    top_suspect = ranking[0][0]
    print("\n✅ Most Probable Suspect:", top_suspect)
    print(explain_suspect(top_suspect))
