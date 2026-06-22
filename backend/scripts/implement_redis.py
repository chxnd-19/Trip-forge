import os

# 1. Add Redis to docker-compose.yml
with open("docker-compose.yml", "r") as f:
    compose_content = f.read()

redis_service = """  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
"""

# Insert redis before the first service definition
if "services:" in compose_content:
    compose_content = compose_content.replace("services:", "services:\n" + redis_service)

with open("docker-compose.yml", "w") as f:
    f.write(compose_content)

# 2. Add Caching Logic to HotelService.java
hotel_svc_file = "hotel-service/src/main/java/com/tripforge/hotelservice/service/HotelService.java"
with open(hotel_svc_file, "r") as f:
    content = f.read()

# Add Cacheable annotation
if "import org.springframework.stereotype.Service;" in content:
    content = content.replace(
        "import org.springframework.stereotype.Service;",
        "import org.springframework.stereotype.Service;\nimport org.springframework.cache.annotation.Cacheable;"
    )

if "public List<HotelDto> recommendHotels(HotelRecommendationRequest request) {" in content:
    content = content.replace(
        "public List<HotelDto> recommendHotels(HotelRecommendationRequest request) {",
        '@Cacheable(value = "hotels", key = "#request.destination + #request.budget")\n    public List<HotelDto> recommendHotels(HotelRecommendationRequest request) {'
    )

with open(hotel_svc_file, "w") as f:
    f.write(content)

# 3. Add @EnableCaching to the Main Applications
apps = ["hotel-service", "trip-service"]
for app_name in apps:
    pkg_name = app_name.replace("-", "")
    main_file = f"{app_name}/src/main/java/com/tripforge/{pkg_name}/{pkg_name.capitalize()}Application.java"
    if os.path.exists(main_file):
        with open(main_file, "r") as f:
            app_content = f.read()
        
        if "import org.springframework.boot.autoconfigure.SpringBootApplication;" in app_content:
            app_content = app_content.replace(
                "import org.springframework.boot.autoconfigure.SpringBootApplication;",
                "import org.springframework.boot.autoconfigure.SpringBootApplication;\nimport org.springframework.cache.annotation.EnableCaching;"
            )
        
        if "@SpringBootApplication" in app_content:
            app_content = app_content.replace("@SpringBootApplication", "@SpringBootApplication\n@EnableCaching")
            
        with open(main_file, "w") as f:
            f.write(app_content)

print("Redis infrastructure and caching logic implemented.")
