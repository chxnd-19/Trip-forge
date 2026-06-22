import os

services = [
    "eureka-server",
    "api-gateway",
    "auth-service",
    "trip-service",
    "hotel-service",
    "budget-service",
    "split-service"
]

dockerfile_content = """FROM eclipse-temurin:17-jdk-alpine
VOLUME /tmp
COPY . /app
WORKDIR /app
RUN ./mvnw clean package -DskipTests || echo "No Maven wrapper found, relying on external build"
ENTRYPOINT ["java","-jar","target/0.0.1-SNAPSHOT.jar"]
"""

for service in services:
    with open(f"{service}/Dockerfile", "w") as f:
        f.write(dockerfile_content)

print("Dockerfiles generated for all services.")
