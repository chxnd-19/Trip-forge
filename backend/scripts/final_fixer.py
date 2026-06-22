import os

services = [
    "eureka-server", "api-gateway", "auth-service", 
    "trip-service", "hotel-service", "budget-service", "split-service"
]

# 1. Standardize Pom.xml
def update_pom(svc):
    pom_path = f"{svc}/pom.xml"
    if not os.path.exists(pom_path): return
    with open(pom_path, "r") as f: content = f.read()
    
    # Ensure validation
    if "spring-boot-starter-validation" not in content:
        content = content.replace("</dependencies>", "    <dependency>\n            <groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-starter-validation</artifactId>\n        </dependency>\n    </dependencies>")
    
    # Ensure Eureka Client (except eureka-server)
    if svc != "eureka-server" and "spring-cloud-starter-netflix-eureka-client" not in content:
        content = content.replace("</dependencies>", "    <dependency>\n            <groupId>org.springframework.cloud</groupId>\n            <artifactId>spring-cloud-starter-netflix-eureka-client</artifactId>\n        </dependency>\n    </dependencies>")
    
    # Ensure Redis for Trip and Hotel
    if svc in ["trip-service", "hotel-service"] and "spring-boot-starter-data-redis" not in content:
        content = content.replace("</dependencies>", "    <dependency>\n            <groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-starter-data-redis</artifactId>\n        </dependency>\n    </dependencies>")

    with open(pom_path, "w") as f: f.write(content)

for svc in services: update_pom(svc)

# 2. Standardize Application Classes
for svc in services:
    pkg = svc.replace("-", "")
    app_name = pkg.capitalize() + "Application"
    main_path = f"{svc}/src/main/java/com/tripforge/{pkg}/{app_name}.java"
    if not os.path.exists(main_path): continue
    
    with open(main_path, "r") as f: content = f.read()
    
    # Ensure @EnableDiscoveryClient
    if svc != "eureka-server" and "@EnableDiscoveryClient" not in content:
        if "import org.springframework.cloud.client.discovery.EnableDiscoveryClient;" not in content:
            content = content.replace("import org.springframework.boot.autoconfigure.SpringBootApplication;", "import org.springframework.boot.autoconfigure.SpringBootApplication;\nimport org.springframework.cloud.client.discovery.EnableDiscoveryClient;")
        content = content.replace("@SpringBootApplication", "@SpringBootApplication\n@EnableDiscoveryClient")

    # Ensure @EnableEurekaServer for eureka-server
    if svc == "eureka-server" and "@EnableEurekaServer" not in content:
        if "import org.springframework.cloud.netflix.eureka.server.EnableEurekaServer;" not in content:
            content = content.replace("import org.springframework.boot.autoconfigure.SpringBootApplication;", "import org.springframework.boot.autoconfigure.SpringBootApplication;\nimport org.springframework.cloud.netflix.eureka.server.EnableEurekaServer;")
        content = content.replace("@SpringBootApplication", "@SpringBootApplication\n@EnableEurekaServer")

    with open(main_path, "w") as f: f.write(content)

# 3. Final Check on DTOs and Imports
# Ensuring all controllers use @Valid
for svc in services:
    pkg = svc.replace("-", "")
    ctrl_dir = f"{svc}/src/main/java/com/tripforge/{pkg}/controller"
    if not os.path.exists(ctrl_dir): continue
    for f_name in os.listdir(ctrl_dir):
        f_path = os.path.join(ctrl_dir, f_name)
        with open(f_path, "r") as f: content = f.read()
        if "@RequestBody" in content and "@Valid" not in content:
            content = content.replace("@RequestBody", "@Valid @RequestBody")
            if "import jakarta.validation.Valid;" not in content:
                content = "import jakarta.validation.Valid;\n" + content
        with open(f_path, "w") as f: f.write(content)

print("Final Fixer has standardized all services.")
