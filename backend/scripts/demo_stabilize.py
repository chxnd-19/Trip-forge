import os
import re

# 1. Expand Sample Data in HotelService.java
hotel_svc_file = "hotel-service/src/main/java/com/tripforge/hotelservice/service/HotelService.java"
rich_hotels = """
        "Tokyo", List.of(
            new HotelDto("1", "The Ritz-Carlton Tokyo", 450.0, 4.8, 0.5, List.of("Pool", "Spa")),
            new HotelDto("2", "Park Hyatt Tokyo", 550.0, 4.9, 0.8, List.of("Pool", "Sky Bar")),
            new HotelDto("3", "Shinjuku Granbell", 180.0, 4.2, 1.2, List.of("Rooftop Bar")),
            new HotelDto("4", "The Peninsular Tokyo", 500.0, 4.8, 0.3, List.of("Pool", "Dining")),
            new HotelDto("5", "Nine Hours Capsule", 45.0, 4.0, 2.0, List.of("Shared Pods"))
        ),
        "Paris", List.of(
            new HotelDto("6", "Hôtel Plaza Athénée", 850.0, 4.9, 0.4, List.of("Spa", "Dining")),
            new HotelDto("7", "Le Meurice", 750.0, 4.8, 0.2, List.of("Spa", "Bar")),
            new HotelDto("8", "Ibis Styles Paris", 110.0, 4.1, 2.5, List.of("Breakfast")),
            new HotelDto("9", "Pullman Paris Tour Eiffel", 280.0, 4.5, 0.5, List.of("Eiffel View"))
        )
"""
if os.path.exists(hotel_svc_file):
    with open(hotel_svc_file, "r") as f: content = f.read()
    pattern = r'private final Map<String, List<HotelDto>> hotelDb = Map\.of\(.*?\);'
    new_map = f'private final Map<String, List<HotelDto>> hotelDb = Map.of({rich_hotels});'
    content = re.sub(pattern, new_map, content, flags=re.DOTALL)
    with open(hotel_svc_file, "w") as f: f.write(content)

# 2. Enhance Itinerary in TripService.java
trip_svc_file = "trip-service/src/main/java/com/tripforge/tripservice/service/TripService.java"
if os.path.exists(trip_svc_file):
    with open(trip_svc_file, "r") as f: content = f.read()
    pattern = r'for \(int i = 1; i <= days; i\+\+\) \{.*?\}'
    new_loop = 'for (int i = 1; i <= days; i++) { itinerary.put(i, List.of("Morning Landmark", "Afternoon Experience", "Evening Neon Lights")); }'
    content = re.sub(pattern, new_loop, content, flags=re.DOTALL)
    with open(trip_svc_file, "w") as f: f.write(content)

# 3. Add Demo Defaults to Frontend
create_trip_file = "frontend/src/pages/CreateTrip.jsx"
if os.path.exists(create_trip_file):
    with open(create_trip_file, "r") as f: content = f.read()
    content = content.replace('destination: ""', 'destination: "Tokyo"')
    content = content.replace('budget: ""', 'budget: "3000"')
    with open(create_trip_file, "w") as f: f.write(content)

# 4. Final Cleanup: Root Logging Level
for svc in ["api-gateway", "auth-service", "budget-service", "eureka-server", "hotel-service", "split-service", "trip-service"]:
    yml = f"{svc}/src/main/resources/application.yml"
    if os.path.exists(yml):
        with open(yml, "a") as f:
            f.write("\nlogging:\n  level:\n    root: INFO\n    com.tripforge: DEBUG\n")

print("Final Demo-Ready stabilization complete.")
