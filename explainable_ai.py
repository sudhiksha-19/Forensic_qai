import pandas as pd

def load_all():
    blood = pd.read_csv("sample_evidence/blood_report.csv")
    evidence = pd.read_csv("sample_evidence/evidence.csv")
    weapons = pd.read_csv("sample_evidence/weapon_report.csv")
    return blood, evidence, weapons

def explain_suspect(suspect):
    blood, evidence, weapons = load_all()

    explanation = f"\n🕵️ Evidence Summary for {suspect}:\n"
    explanation += "---------------------------------------------\n"

    # 1. Blood/DNA analysis
    blood_row = blood[blood["suspect"] == suspect].iloc[0]
    explanation += f"🔬 DNA Match: {blood_row['dna_match_percent']}% | Blood at Scene: {blood_row['blood_found_at_scene']}\n"

    # 2. Weapon evidence
    weapon_links = weapons[weapons["linked_to"] == suspect]
    if len(weapon_links) > 0:
        explanation += "🗡 Weapon Evidence: Linked weapon found with fingerprints/blood.\n"
        for index, row in weapon_links.iterrows():
            explanation += f"   → {row['weapon_type']} found at {row['found_at']}, fingerprints: {row['fingerprints']}, blood: {row['blood_present']}\n"
    else:
        explanation += "🗡 Weapon Evidence: No direct weapon linked.\n"

    # 3. Alibi and movement timeline
    suspect_logs = evidence[evidence["suspect"] == suspect]
    if len(suspect_logs) > 0:
        explanation += f"🕒 Timeline:\n"
        for index, row in suspect_logs.iterrows():
            explanation += f"   → {row['time']} at {row['location']} | Alibi Valid: {row['alibi_valid']}\n"
    else:
        explanation += "🕒 Timeline: No record available.\n"

    # 4. Suspicious behavior check
    if blood_row["dna_match_percent"] > 70 and blood_row["blood_found_at_scene"] == "Yes":
        explanation += "⚠ Suspicion: Strong DNA evidence at crime scene.\n"
    if len(weapon_links) > 0:
        explanation += "⚠ Suspicion: Weapon directly linked to suspect.\n"
    if "No" in suspect_logs["alibi_valid"].values:
        explanation += "⚠ Suspicion: Alibi break detected.\n"

    return explanation

# Test manually
if __name__ == "__main__":
    print(explain_suspect("John"))
