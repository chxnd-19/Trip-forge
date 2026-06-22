import os

java_services = [
    "api-gateway", "auth-service", "budget-service", 
    "eureka-server", "hotel-service", "split-service", "trip-service"
]

java_dockerfile = """# Build stage
FROM maven:3.8.4-openjdk-17-slim AS build
WORKDIR /app
COPY pom.xml .
RUN mvn dependency:go-offline
COPY src ./src
RUN mvn clean package -DskipTests

# Run stage
FROM openjdk:17-jdk-slim
WORKDIR /app
COPY --from=build /app/target/*.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
"""

# Update Java Dockerfiles
for svc in java_services:
    os.makedirs(svc, exist_ok=True)
    with open(f"{svc}/Dockerfile", "w") as f:
        f.write(java_dockerfile)
    print(f"Updated Dockerfile for {svc}")

# Update ML Service Dockerfile
ml_dockerfile = """FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
os.makedirs("ml-service", exist_ok=True)
with open("ml-service/Dockerfile", "w") as f:
    f.write(ml_dockerfile)
print("Updated Dockerfile for ml-service")

# Update Frontend Dockerfile
frontend_dockerfile = r"""# Build stage
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
RUN sed -i '10i \        try_files $uri $uri/ /index.html;' /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
os.makedirs("frontend", exist_ok=True)
with open("frontend/Dockerfile", "w") as f:
    f.write(frontend_dockerfile)
print("Updated Dockerfile for frontend")

print("All Dockerfiles standardized.")
