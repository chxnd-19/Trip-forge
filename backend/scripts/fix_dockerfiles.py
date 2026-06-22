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

dockerfile_content = """FROM maven:3.8.5-openjdk-17 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn clean package -DskipTests

FROM eclipse-temurin:17-jdk-alpine
VOLUME /tmp
COPY --from=build /app/target/*.jar app.jar
ENTRYPOINT ["java","-jar","/app.jar"]
"""

for service in services:
    with open(f"{service}/Dockerfile", "w") as f:
        f.write(dockerfile_content)

print("Dockerfiles fixed for all Java services.")
