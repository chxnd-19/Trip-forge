import os

trip_base = "trip-service/src/main/java/com/tripforge/tripservice"

# 1. Add ChangeHotelRequest DTO
dto_code = """package com.tripforge.tripservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public class ChangeHotelRequest {
    @NotNull
    public Long tripId;
    
    @NotBlank
    public String feedbackType; // CHEAPER, BETTER_RATING, CLOSER
}
"""
with open(f"{trip_base}/dto/ChangeHotelRequest.java", "w") as f: f.write(dto_code)

# 2. Update Controller
ctrl_file = f"{trip_base}/controller/TripController.java"
with open(ctrl_file, "r") as f: ctrl_content = f.read()

new_endpoint = """
    @PostMapping("/change-hotel")
    public ResponseEntity<TripResponse> changeHotel(@Valid @RequestBody ChangeHotelRequest request) {
        return ResponseEntity.ok(tripService.changeHotel(request));
    }
"""
if "public ResponseEntity<TripResponse> createTrip" in ctrl_content:
    last_brace = ctrl_content.rfind("}")
    ctrl_content = ctrl_content[:last_brace] + new_endpoint + "\\n}"
    with open(ctrl_file, "w") as f: f.write(ctrl_content)

# 3. Implement Service Logic
svc_file = f"{trip_base}/service/TripService.java"
with open(svc_file, "r") as f: svc_content = f.read()

change_logic = """
    public TripResponse changeHotel(ChangeHotelRequest request) {
        Trip trip = tripRepository.findById(request.tripId)
                .orElseThrow(() -> new RuntimeException("Trip not found"));

        // 1. Fetch alternatives
        CreateTripRequest mockReq = new CreateTripRequest();
        mockReq.destination = trip.getDestination();
        mockReq.budget = trip.getBudget();
        
        List<HotelDto> alternatives = new ArrayList<>();
        try {
            HotelDto[] res = restTemplate.postForObject(HOTEL_SERVICE_URL, mockReq, HotelDto[].class);
            if (res != null) alternatives = Arrays.asList(res);
        } catch (Exception e) { log.error("Failed to fetch alternatives"); }

        // 2. AI Re-Ranking with feedback
        double targetBudget = trip.getBudget() / 5.0; // default
        if ("CHEAPER".equalsIgnoreCase(request.feedbackType)) targetBudget *= 0.7;
        
        List<HotelDto> reRanked = alternatives;
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("hotels", alternatives);
            mlReq.put("preferences", Map.of("budget", targetBudget, "feedback", request.feedbackType));
            HotelDto[] mlRes = restTemplate.postForObject(ML_SERVICE_URL, mlReq, HotelDto[].class);
            if (mlRes != null) reRanked = Arrays.asList(mlRes);
        } catch (Exception e) { log.error("ML Re-ranking failed"); }

        HotelDto newHotel = reRanked.isEmpty() ? null : reRanked.get(0);
        
        // 3. Recalculate Financials (Simplified for this flow)
        Double total = trip.getBudget();
        if (newHotel != null) total = (trip.getBudget() - 500.0) + (newHotel.price * 5.0);
        
        return new TripResponse(trip.getDestination(), new LinkedHashMap<>(), newHotel, null, total / trip.getNumTravelers());
    }
"""

# Insert before the last closing brace
last_brace = svc_content.rfind("}")
svc_content = svc_content[:last_brace] + change_logic + "\\n}"
with open(svc_file, "w") as f: f.write(svc_content)

print("Dynamic hotel replacement implemented.")
