import os

trip_svc_file = "trip-service/src/main/java/com/tripforge/tripservice/service/TripService.java"
with open(trip_svc_file, "r") as f: content = f.read()

# Full logic for changeHotel with proper service calls
full_recalc_logic = """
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

        // 2. AI Re-Ranking
        List<HotelDto> reRanked = alternatives;
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("hotels", alternatives);
            mlReq.put("preferences", Map.of("budget", trip.getBudget() / 5.0, "feedback", request.feedbackType));
            HotelDto[] mlRes = restTemplate.postForObject(ML_SERVICE_URL, mlReq, HotelDto[].class);
            if (mlRes != null) reRanked = Arrays.asList(mlRes);
        } catch (Exception e) { log.error("ML Re-ranking failed"); }

        HotelDto newHotel = reRanked.isEmpty() ? null : reRanked.get(0);
        double stayCost = (newHotel != null ? newHotel.price : 150.0) * 5.0;

        // 3. Recalculate Budget (Call Budget Service)
        BudgetResponse budgetRes = null;
        try {
            Map<String, Object> bReq = new HashMap<>();
            bReq.put("maxBudget", trip.getBudget());
            bReq.put("hotelCost", stayCost);
            bReq.put("foodEstimate", 250.0);
            bReq.put("transportCost", 150.0);
            budgetRes = restTemplate.postForObject(BUDGET_SERVICE_URL, bReq, BudgetResponse.class);
        } catch (Exception e) { log.error("Budget Recalc failed"); }

        // 4. Recalculate Split (Call Split Service)
        double totalToSplit = budgetRes != null ? budgetRes.totalCost : stayCost + 400.0;
        Double perPerson = totalToSplit / trip.getNumTravelers();
        try {
            Map<String, Object> sReq = new HashMap<>();
            sReq.put("totalAmount", totalToSplit);
            sReq.put("numTravelers", trip.getNumTravelers());
            SplitResponse sRes = restTemplate.postForObject(SPLIT_SERVICE_URL, sReq, SplitResponse.class);
            if (sRes != null) perPerson = sRes.perPersonCost;
        } catch (Exception e) { log.error("Split Recalc failed"); }

        return new TripResponse(trip.getDestination(), new LinkedHashMap<>(), newHotel, budgetRes, perPerson);
    }
"""

# Replace the existing changeHotel method
if "public TripResponse changeHotel(ChangeHotelRequest request) {" in content:
    start_tag = "public TripResponse changeHotel(ChangeHotelRequest request) {"
    parts = content.split(start_tag)
    remaining = parts[1]
    return_pos = remaining.find(");")
    closing_brace_pos = remaining.find("}", return_pos)
    
    content = parts[0] + full_recalc_logic + remaining[closing_brace_pos+1:]

with open(trip_svc_file, "w") as f: f.write(content)

print("Full financial recalculation for pivot implemented.")
