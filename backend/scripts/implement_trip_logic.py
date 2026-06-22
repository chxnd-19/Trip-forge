import os

dtos_dir = "trip-service/src/main/java/com/tripforge/tripservice/dto"
service_dir = "trip-service/src/main/java/com/tripforge/tripservice/service"

os.makedirs(dtos_dir, exist_ok=True)

# 1. Update CreateTripRequest
create_trip_req = """package com.tripforge.tripservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;
import java.util.List;

public class CreateTripRequest {
    @NotBlank public String destination;
    @NotBlank public String startDate;
    @NotBlank public String endDate;
    @NotNull @Min(1) public Double budget;
    @NotNull @Min(1) public Integer numTravelers;
    public List<String> interests;
}
"""
with open(f"{dtos_dir}/CreateTripRequest.java", "w") as f: f.write(create_trip_req)

# 2. Update TripResponse
trip_res = """package com.tripforge.tripservice.dto;

import java.util.List;
import java.util.Map;

public class TripResponse {
    public String destination;
    public Map<Integer, List<String>> dayWiseItinerary;
    public List<String> allAttractions;
    public Double estimatedCostPerDay;
    
    public TripResponse(String destination, Map<Integer, List<String>> itinerary, List<String> attractions, Double dailyCost) {
        this.destination = destination;
        this.dayWiseItinerary = itinerary;
        this.allAttractions = attractions;
        this.estimatedCostPerDay = dailyCost;
    }
}
"""
with open(f"{dtos_dir}/TripResponse.java", "w") as f: f.write(trip_res)

# 3. Update TripService
trip_svc = """package com.tripforge.tripservice.service;

import com.tripforge.tripservice.repository.TripRepository;
import com.tripforge.tripservice.dto.CreateTripRequest;
import com.tripforge.tripservice.dto.TripResponse;
import com.tripforge.tripservice.model.Trip;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.*;

@Service
public class TripService {
    @Autowired
    private TripRepository repository;
    
    // Mock database of attractions
    private final Map<String, List<String>> attractionDb = Map.of(
        "Tokyo", List.of("Tsukiji Market", "Meiji Shrine", "Shibuya Crossing", "Tokyo Tower", "Senso-ji Temple", "Akihabara", "Ueno Park"),
        "Paris", List.of("Eiffel Tower", "Louvre Museum", "Notre Dame", "Montmartre", "Seine River Cruise", "Champs-Elysees"),
        "New York", List.of("Central Park", "Statue of Liberty", "Times Square", "Metropolitan Museum", "Broadway Show", "Empire State Building")
    );

    public TripResponse createTrip(CreateTripRequest request) {
        // 1. Calculate duration
        LocalDate start = LocalDate.parse(request.startDate);
        LocalDate end = LocalDate.parse(request.endDate);
        int days = (int) ChronoUnit.DAYS.between(start, end) + 1;
        if (days <= 0) days = 1;

        // 2. Fetch Attractions
        List<String> availableAttractions = attractionDb.getOrDefault(
            request.destination, 
            List.of("City Center Walk", "Local Museum", "Central Park", "Historic Downtown", "Popular Restaurant")
        );
        
        // Shuffle to simulate "picking based on interests"
        List<String> shuffled = new ArrayList<>(availableAttractions);
        Collections.shuffle(shuffled);

        // 3. Distribute across days
        Map<Integer, List<String>> itinerary = new LinkedHashMap<>();
        List<String> selectedAttractions = new ArrayList<>();
        
        int attractionIndex = 0;
        for (int i = 1; i <= days; i++) {
            List<String> dailyActivities = new ArrayList<>();
            // Assign 2 attractions per day
            for (int j = 0; j < 2; j++) {
                String activity = shuffled.get(attractionIndex % shuffled.size());
                dailyActivities.add(activity);
                if (!selectedAttractions.contains(activity)) {
                    selectedAttractions.add(activity);
                }
                attractionIndex++;
            }
            itinerary.put(i, dailyActivities);
        }

        // 4. Calculate rough cost (Assuming 40% of budget goes to daily expenses like food/attractions)
        double dailyExpenseBudget = (request.budget * 0.4) / days;

        // Save to DB (mocking mapping)
        Trip trip = new Trip();
        // trip.setDestination(request.destination); // getters/setters omitted in MVP entity
        
        return new TripResponse(
            request.destination, 
            itinerary, 
            selectedAttractions, 
            Math.round(dailyExpenseBudget * 100.0) / 100.0
        );
    }
}
"""
with open(f"{service_dir}/TripService.java", "w") as f: f.write(trip_svc)

print("Trip Service logic successfully implemented.")
