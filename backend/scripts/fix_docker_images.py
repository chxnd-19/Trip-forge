import os

java_services = [
    "api-gateway", "auth-service", "budget-service", 
    "eureka-server", "hotel-service", "split-service", "trip-service"
]

def fix_dockerfile(svc):
    df_path = f"{svc}/Dockerfile"
    if os.path.exists(df_path):
        with open(df_path, "r") as f: content = f.read()
        content = content.replace("FROM openjdk:17-jdk-slim", "FROM eclipse-temurin:17-jre-alpine")
        with open(df_path, "w") as f: f.write(content)

for svc in java_services:
    fix_dockerfile(svc)

print("Dockerfiles updated to use eclipse-temurin:17-jre-alpine.")
