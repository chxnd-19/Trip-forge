import os
import shutil

backend_services = [
    "api-gateway", "auth-service", "budget-service", 
    "eureka-server", "hotel-service", "ml-service", 
    "split-service", "trip-service"
]

# 1. Create backend directory
os.makedirs("backend", exist_ok=True)

# 2. Move services
for svc in backend_services:
    if os.path.exists(svc):
        shutil.move(svc, os.path.join("backend", svc))
        print(f"Moved {svc} to backend/")

# 3. Update docker-compose.yml
dc_file = "docker-compose.yml"
if os.path.exists(dc_file):
    with open(dc_file, "r") as f: content = f.read()
    for svc in backend_services:
        content = content.replace(f"build: ./{svc}", f"build: ./backend/{svc}")
    with open(dc_file, "w") as f: f.write(content)

print("Backend consolidation and docker-compose update complete.")
