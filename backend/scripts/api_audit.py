import os

java_services = [
    "auth-service", "trip-service", "hotel-service", 
    "budget-service", "split-service"
]

# 1. Audit and Standardize Controllers
def audit_controllers(svc):
    pkg = svc.replace("-", "")
    ctrl_dir = f"{svc}/src/main/java/com/tripforge/{pkg}/controller"
    if not os.path.exists(ctrl_dir): return
    
    for f_name in os.listdir(ctrl_dir):
        f_path = os.path.join(ctrl_dir, f_name)
        with open(f_path, "r") as f: content = f.read()
        
        # Ensure ResponseEntity usage for meaningful status codes
        if "public " in content and " ResponseEntity" not in content:
            # Simple refactor to add ResponseEntity where common methods are
            content = content.replace("public TripResponse ", "public ResponseEntity<TripResponse> ")
            content = content.replace("return service.", "return ResponseEntity.ok(service.")
            # Adjust imports
            if "import org.springframework.http.ResponseEntity;" not in content:
                content = content.replace("import ", "import org.springframework.http.ResponseEntity;\\nimport ", 1)
        
        # Ensure @Valid is always present for @RequestBody
        if "@RequestBody" in content and "@Valid @RequestBody" not in content:
            content = content.replace("@RequestBody", "@Valid @RequestBody")
            if "import jakarta.validation.Valid;" not in content:
                content = content.replace("import ", "import jakarta.validation.Valid;\\nimport ", 1)
                
        with open(f_path, "w") as f: f.write(content)

for svc in java_services: audit_controllers(svc)

print("API audit and standardization complete.")
