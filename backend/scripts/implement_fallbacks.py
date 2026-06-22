import os

trip_svc_file = "trip-service/src/main/java/com/tripforge/tripservice/service/TripService.java"
with open(trip_svc_file, "r") as f: content = f.read()

# 1. Add Fallback Methods
fallback_methods = """
    private List<HotelDto> getFallbackHotels(String destination) {
        log.warn("Using default hotels for destination: {}", destination);
        HotelDto defaultHotel = new HotelDto();
        defaultHotel.id = "fallback-1";
        defaultHotel.name = "Global Explorer Inn (Fallback)";
        defaultHotel.price = 120.0;
        defaultHotel.rating = 4.0;
        return List.of(defaultHotel);
    }

    private List<HotelDto> ruleBasedRanking(List<HotelDto> hotels, double dailyBudget) {
        log.warn("ML Service unavailable. Applying rule-based ranking for budget: {}", dailyBudget);
        return hotels.stream()
            .sorted(Comparator.comparingDouble((HotelDto h) -> Math.abs(h.price - dailyBudget))
            .thenComparing(Comparator.comparingDouble((HotelDto h) -> h.rating).reversed()))
            .collect(Collectors.toList());
    }
"""

# Insert before the last closing brace
last_brace = content.rfind("}")
content = content[:last_brace] + fallback_methods + "\\n}"

# 2. Update catch blocks to call fallbacks
if "rawHotels = Arrays.asList(response);" in content:
    content = content.replace(
        "catch (Exception e) { log.error(\"Hotel Service error: {}\", e.getMessage()); }",
        "catch (Exception e) { log.error(\"Hotel Service error: {}\", e.getMessage()); rawHotels = getFallbackHotels(request.destination); }"
    )

if "if (mlRes != null) rankedHotels = Arrays.asList(mlRes);" in content:
    content = content.replace(
        "catch (Exception e) { log.error(\"ML Service error: {}\", e.getMessage()); }",
        "catch (Exception e) { log.error(\"ML Service error: {}\", e.getMessage()); rankedHotels = ruleBasedRanking(rawHotels, request.budget / days); }"
    )

with open(trip_svc_file, "w") as f: f.write(content)

print("Advanced fallbacks and rule-based ranking implemented.")
