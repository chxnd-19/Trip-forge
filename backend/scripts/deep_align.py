import os

services = ["auth-service", "trip-service", "hotel-service", "budget-service", "split-service"]
db_url = "jdbc:postgresql://postgres:5432/tripforge"
eureka_url = "http://eureka-server:8761/eureka/"

# 1. Align application.yml for all services
def align_yml(svc):
    yml_path = f"{svc}/src/main/resources/application.yml"
    if not os.path.exists(yml_path):
        os.makedirs(os.path.dirname(yml_path), exist_ok=True)
        # Create a default one if missing
        content = ""
    else:
        with open(yml_path, "r") as f: content = f.read()

    # Standardize Server Port (unique for each for clarity, though not required in Docker)
    port_map = {"auth-service": 8081, "trip-service": 8082, "hotel-service": 8083, "budget-service": 8084, "split-service": 8085}
    
    new_yml = f"""server:
  port: {port_map.get(svc, 8080)}

spring:
  application:
    name: {svc}
  datasource:
    url: ${{SPRING_DATASOURCE_URL:{db_url}}}
    username: ${{SPRING_DATASOURCE_USERNAME:user}}
    password: ${{SPRING_DATASOURCE_PASSWORD:password}}
  jpa:
    hibernate:
      ddl-auto: update
  cache:
    type: {"redis" if svc in ["trip-service", "hotel-service"] else "none"}
  data:
    redis:
      host: ${{SPRING_REDIS_HOST:redis}}
      port: 6379

eureka:
  client:
    serviceUrl:
      defaultZone: ${{EUREKA_CLIENT_SERVICEURL_DEFAULTZONE:{eureka_url}}}
"""
    with open(yml_path, "w") as f: f.write(new_yml)

for svc in services: align_yml(svc)

# 2. Align Eureka Server and Gateway
# Eureka Server
eureka_yml = """server:
  port: 8761

spring:
  application:
    name: eureka-server
  cloud:
    netflix:
      eureka:
        server:
          enable-self-preservation: false

eureka:
  client:
    registerWithEureka: false
    fetchRegistry: false
"""
os.makedirs("eureka-server/src/main/resources", exist_ok=True)
with open("eureka-server/src/main/resources/application.yml", "w") as f: f.write(eureka_yml)

# API Gateway
gateway_yml = f"""server:
  port: 8080

spring:
  application:
    name: api-gateway
  cloud:
    gateway:
      routes:
        - id: auth-service
          uri: lb://auth-service
          predicates:
            - Path=/api/auth/**
        - id: trip-service
          uri: lb://trip-service
          predicates:
            - Path=/api/trips/**
          filters:
            - AuthenticationFilter
        - id: hotel-service
          uri: lb://hotel-service
          predicates:
            - Path=/api/hotels/**
          filters:
            - AuthenticationFilter
        - id: budget-service
          uri: lb://budget-service
          predicates:
            - Path=/api/budgets/**
          filters:
            - AuthenticationFilter
        - id: split-service
          uri: lb://split-service
          predicates:
            - Path=/api/splits/**
          filters:
            - AuthenticationFilter

eureka:
  client:
    serviceUrl:
      defaultZone: ${{EUREKA_CLIENT_SERVICEURL_DEFAULTZONE:{eureka_url}}}
"""
os.makedirs("api-gateway/src/main/resources", exist_ok=True)
with open("api-gateway/src/main/resources/application.yml", "w") as f: f.write(gateway_yml)

# 3. Final Check on Imports in all Java files
for root, dirs, files in os.walk("."):
    for file in files:
        if file.endswith(".java"):
            f_path = os.path.join(root, file)
            with open(f_path, "r") as f: content = f.read()
            
            needs_update = False
            # Common missing imports for my scripts
            common_imports = {
                "List": "import java.util.List;",
                "Map": "import java.util.Map;",
                "HashMap": "import java.util.HashMap;",
                "ArrayList": "import java.util.ArrayList;",
                "Arrays": "import java.util.Arrays;",
                "LinkedHashMap": "import java.util.LinkedHashMap;",
                "Logger": "import org.slf4j.Logger;",
                "LoggerFactory": "import org.slf4j.LoggerFactory;",
                "@Autowired": "import org.springframework.beans.factory.annotation.Autowired;",
                "RestTemplate": "import org.springframework.web.client.RestTemplate;",
                "@Valid": "import jakarta.validation.Valid;"
            }
            
            for key, imp in common_imports.items():
                if key in content and imp not in content:
                    # Find package declaration to insert after
                    if "package " in content:
                        parts = content.split(";", 1)
                        content = parts[0] + ";\n\n" + imp + parts[1]
                        needs_update = True
            
            if needs_update:
                with open(f_path, "w") as f: f.write(content)

print("Deep Alignment and Import Fixer complete.")
