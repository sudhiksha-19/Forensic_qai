import os
import requests
from roboflow import Roboflow
import zipfile
import pandas as pd

DATA_DIR = "datasets"
os.makedirs(DATA_DIR, exist_ok=True)

def download_zip(url, output_path):
    print(f"⬇ Downloading {url}")
    r = requests.get(url, stream=True)
    with open(output_path, 'wb') as f:
        for chunk in r.iter_content(chunk_size=1024):
            if chunk:
                f.write(chunk)
    print(f"✅ Saved to {output_path}")

    print(f"📦 Extracting {output_path}")
    try:
        with zipfile.ZipFile(output_path, 'r') as zip_ref:
            zip_ref.extractall(os.path.dirname(output_path))
        os.remove(output_path)
        print(f"✅ Extracted & deleted ZIP\n")
    except zipfile.BadZipFile:
        print("❌ Error: Not a valid zip file. Skipping...")

# ✅ 1. CCTV violence dataset (GitHub, reliable)
os.makedirs(f"{DATA_DIR}/cctv_videos", exist_ok=True)
download_zip(
    "https://github.com/AISeerX/Real-Life-Violence-Situations-Dataset/archive/refs/heads/master.zip",
    f"{DATA_DIR}/cctv_videos/violence.zip"
)

# ✅ 2. Bloodstains dataset
os.makedirs(f"{DATA_DIR}/bloodstains", exist_ok=True)
download_zip(
    "https://github.com/CSAFE-ISU/blood-spatter-dataset/archive/refs/heads/main.zip",
    f"{DATA_DIR}/bloodstains/blood.zip"
)

# ✅ 3. Fingerprint dataset
os.makedirs(f"{DATA_DIR}/fingerprints", exist_ok=True)
download_zip(
    "https://github.com/uoftcoders/fingerprint-datasets/archive/refs/heads/main.zip",
    f"{DATA_DIR}/fingerprints/prints.zip"
)

# ✅ 4. Weapon dataset from Roboflow (knife/gun images)
print("🔫 Downloading weapon dataset from Roboflow...")
rf = Roboflow(api_key="free")
proj = rf.workspace("roboflow-universe-projects").project("weapons-detection-3")
version = proj.version(1)
version.download("yolov8", location=f"{DATA_DIR}/weapons")

# ✅ 5. DNA dataset
os.makedirs(f"{DATA_DIR}/dna_profiles", exist_ok=True)
dna_data = {
    "suspect": ["John", "Alice", "Mark"],
    "dna_match_percent": [92, 0, 45],
    "blood_found_on_scene": ["Yes", "No", "Partial"]
}
pd.DataFrame(dna_data).to_csv(f"{DATA_DIR}/dna_profiles/dna_report.csv", index=False)

# ✅ 6. Statements
os.makedirs(f"{DATA_DIR}/statements", exist_ok=True)
with open(f"{DATA_DIR}/statements/statements.txt", "w") as f:
    f.write("""
[Witness Statement]
At 8:10 PM, John was seen shouting at the victim near the warehouse.

[John's Statement]
I left the place before anything happened.

[Alice's Statement]
I was at home the whole evening.

[Mark's Statement]
I was walking alone. No witnesses.
""")

print("🎉 All Lite forensic datasets downloaded & structured successfully!")
