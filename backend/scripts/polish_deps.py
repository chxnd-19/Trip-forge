import json

# 1. Polish Frontend package.json
pkg_path = "frontend/package.json"
with open(pkg_path, "r") as f: pkg = json.load(f)
pkg["dependencies"]["axios"] = "^1.6.8"
pkg["devDependencies"]["tailwindcss-animate"] = "^1.0.7"
with open(pkg_path, "w") as f: json.dump(pkg, f, indent=2)

# 2. Polish ML requirements.txt
req_path = "ml-service/requirements.txt"
with open(req_path, "a") as f: f.write("numpy==1.26.0\n")

print("Frontend and ML dependencies polished.")
