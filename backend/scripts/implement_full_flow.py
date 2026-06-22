import os

trip_base = "trip-service/src/main/java/com/tripforge/tripservice"

# 1. Add SplitResponse DTO
split_res_code = """package com.tripforge.tripservice.dto;

import java.util.Map;

public class SplitResponse {
    public Double totalAmount;
    public Integer numTravelers;
    public Double perPersonCost;
    public Map<String, Double> customSplits;
}
"""
os.makedirs(f"{trip_base}/dto", exist_ok=True)
with open(f"{trip_base}/dto/SplitResponse.java", "w") as f: f.write(split_res_code)

# 2. Update TripResponse to be comprehensive
trip_res_code = """package com.tripforge.tripservice.dto;

import java.util.Map;
import java.util.List;

public class TripResponse {
    public String destination;
    public Map<Integer, List<String>> itinerary;
    
    // Integrated Data
    public HotelDto selectedHotel;
    public BudgetResponse budgetSummary;
    public Double costPerPerson;

    public TripResponse(String destination, Map<Integer, List<String>> itinerary, 
                        HotelDto hotel, BudgetResponse budget, Double perPerson) {
        this.destination = destination;
        this.itinerary = itinerary;
        this.selectedHotel = hotel;
        this.budgetSummary = budget;
        this.costPerPerson = perPerson;
    }
}
"""
with open(f"{trip_base}/dto/TripResponse.java", "w") as f: f.write(trip_res_code)

# 3. Implement full flow in TripService
trip_svc_file = f"{trip_base}/service/TripService.java"
with open(trip_svc_file, "r") as f: content = f.read()

# Add Split Service URL
split_url_def = '    private final String SPLIT_SERVICE_URL = "http://split-service:8080/api/splits/equal";'
if "private final String ML_SERVICE_URL" in content:
    content = content.replace(
        "private final String ML_SERVICE_URL = \"http://ml-service:8000/ml/hotel-rank\";",
        "private final String ML_SERVICE_URL = \"http://ml-service:8000/ml/hotel-rank\";\\n" + split_url_def
    )

# Full logic implementation
full_flow_logic = """        // 1. Calculate duration
        LocalDate start = LocalDate.parse(request.startDate);
        LocalDate end = LocalDate.parse(request.endDate);
        int days = (int) java.time.temporal.ChronoUnit.DAYS.between(start, end) + 1;
        if (days <= 0) days = 1;

        // 2. Fetch Hotels
        List<HotelDto> rawHotels = new ArrayList<>();
        try {
            HotelDto[] response = restTemplate.postForObject(HOTEL_SERVICE_URL, request, HotelDto[].class);
            if (response != null) rawHotels = Arrays.asList(response);
        } catch (Exception e) { log.error("Hotel Service error: {}", e.getMessage()); }

        // 3. AI Ranking
        List<HotelDto> rankedHotels = rawHotels;
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("hotels", rawHotels);
            mlReq.put("preferences", Map.of("budget", request.budget / days));
            HotelDto[] mlRes = restTemplate.postForObject(ML_SERVICE_URL, mlReq, HotelDto[].class);
            if (mlRes != null) rankedHotels = Arrays.asList(mlRes);
        } catch (Exception e) { log.error("ML Service error: {}", e.getMessage()); }

        HotelDto bestHotel = rankedHotels.isEmpty() ? null : rankedHotels.get(0);
        double stayCost = bestHotel != null ? bestHotel.price * days : 150.0 * days;

        // 4. Budget Calculation
        BudgetResponse budgetRes = null;
        try {
            Map<String, Object> bReq = new HashMap<>();
            bReq.put("maxBudget", request.budget);
            bReq.put("hotelCost", stayCost);
            bReq.put("foodEstimate", 50.0 * days);
            bReq.put("transportCost", 30.0 * days);
            bReq.put("attractionCost", 40.0 * days);
            budgetRes = restTemplate.postForObject(BUDGET_SERVICE_URL, bReq, BudgetResponse.class);
        } catch (Exception e) { log.error("Budget Service error: {}", e.getMessage()); }

        // 5. Split Calculation
        double totalToSplit = budgetRes != null ? budgetRes.totalCost : stayCost + 120.0 * days;
        Double perPerson = totalToSplit / request.numTravelers;
        try {
            Map<String, Object> sReq = new HashMap<>();
            sReq.put("totalAmount", totalToSplit);
            sReq.put("numTravelers", request.numTravelers);
            SplitResponse sRes = restTemplate.postForObject(SPLIT_SERVICE_URL, sReq, SplitResponse.class);
            if (sRes != null) perPerson = sRes.perPersonCost;
        } catch (Exception e) { log.error("Split Service error: {}", e.getMessage()); }

        // 6. Itinerary Mock
        Map<Integer, List<String>> itinerary = new LinkedHashMap<>();
        for (int i = 1; i <= days; i++) itinerary.put(i, List.of("Activity " + i));

        return new TripResponse(request.destination, itinerary, bestHotel, budgetRes, perPerson);"""

# Replace the entire createTrip method body
if "public TripResponse createTrip(CreateTripRequest request) {" in content:
    start_tag = "public TripResponse createTrip(CreateTripRequest request) {"
    parts = content.split(start_tag)
    remaining = parts[1]
    return_pos = remaining.find(");")
    closing_brace_pos = remaining.find("}", return_pos)
    content = parts[0] + start_tag + "\\n" + full_flow_logic + "\\n" + remaining[closing_brace_pos:]

with open(trip_svc_file, "w") as f: f.write(content)

print("Full end-to-end flow implemented.")
