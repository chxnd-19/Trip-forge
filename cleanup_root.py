import os
import shutil

# 1. Create backend/scripts directory
scripts_dir = os.path.join("backend", "scripts")
os.makedirs(scripts_dir, exist_ok=True)

# 2. Identify all scripts in root
files = os.listdir(".")
for f in files:
    if f.endswith(".py") or f.endswith(".ps1"):
        if f == "cleanup_root.py":
            continue
        shutil.move(f, os.path.join(scripts_dir, f))
        print(f"Moved {f} to backend/scripts/")

print("Root directory cleaned up. All scripts moved to backend/scripts/.")
