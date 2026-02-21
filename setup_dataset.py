import os
import pandas as pd

# Base folder structure
base_path = "sample_evidence"
folders = [
    base_path,
    f"{base_path}/weapons",
    f"{base_path}/scene_photos",
    f"{base_path}/cctv"
]

# Create folders
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# 1. Suspect timeline dataset
evidence_data = [
    ["John", "Victim_House", "2025-02-10 20:05", "No"],
    ["John", "Street_A", "2025-02-10 20:12", "No"],
    ["Alice", "Cafe", "2025-02-10 20:05", "Yes"],
    ["Alice", "Home", "2025-02-10 20:15", "Yes"],
    ["Mark", "Unknown", "2025-02-10 20:10", "No"]
]
df_evidence = pd.DataFrame(evidence_data, columns=["suspect", "location", "time", "alibi_valid"])
df_evidence.to_csv(f"{base_path}/evidence.csv", index=False)

# 2. Blood/DNA report
blood_data = [
    ["John", "O+", 92, "Yes"],
    ["Alice", "B+", 0, "No"],
    ["Mark", "A+", 45, "Partial"]
]
df_blood = pd.DataFrame(blood_data, columns=["suspect", "blood_type", "dna_match_percent", "blood_found_at_scene"])
df_blood.to_csv(f"{base_path}/blood_report.csv", index=False)

# 3. Weapon Report
weapon_data = [
    ["Knife", "Kitchen", "Yes (John)", "Yes", "John"],
    ["Rope", "Garage", "No", "No", "-"],
    ["Hammer", "Backyard", "No", "No", "-"]
]
df_weapon = pd.DataFrame(weapon_data, columns=["weapon_type", "found_at", "fingerprints", "blood_present", "linked_to"])
df_weapon.to_csv(f"{base_path}/weapon_report.csv", index=False)

# 4. Statements file
statements = """
[John Statement]
I left the victim’s house at 8:00 PM. I didn't see anyone. I went home.

[Alice Statement]
I was at the Café at 8 PM with friends. I never went near the victim’s house.

[Mark Statement]
I don't remember where I was... I was walking around.

[Witness Statement]
At 8:10 PM, John and the victim were seen arguing loudly at Street_A.
"""
with open(f"{base_path}/statements.txt", "w") as f:
    f.write(statements)

print("✅ Sample forensic dataset created in 'sample_evidence/' folder!")
