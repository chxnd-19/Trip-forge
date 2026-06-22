import os

dtos_dir = "trip-service/src/main/java/com/tripforge/tripservice/dto"
service_dir = "trip-service/src/main/java/com/tripforge/tripservice/service"
config_dir = "trip-service/src/main/java/com/tripforge/tripservice/config"

os.makedirs(dtos_dir, exist_ok=True)
os.makedirs(config_dir, exist_ok=True)

# 1. Config for RestTemplate
config_class = """package com.tripforge.tripservice.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.RestTemplate;

@Configuration
public class AppConfig {
    @Bean
    public RestTemplate restTemplate() {
        return new RestTemplate();
    }
}
"""
with open(f"{config_dir}/AppConfig.java", "w") as f: f.write(config_class)

# 2. Client DTOs
hotel_dto = """package com.tripforge.tripservice.dto;

public class HotelDto {
    public String id;
    public String name;
    public Double price;
    public Double rating;
}
"""
with open(f"{dtos_dir}/HotelDto.java", "w") as f: f.write(hotel_dto)

budget_res = """package com.tripforge.tripservice.dto;

import java.util.Map;
import java.util.List;

public class BudgetResponse {
    public Double totalCost;
    public Boolean isOverBudget;
    public Map<String, Double> breakdown;
    public List<String> suggestions;
}
"""
with open(f"{dtos_dir}/BudgetResponse.java", "w") as f: f.write(budget_res)

# 3. Updated TripService with Orchestration
trip_svc = """package com.tripforge.tripservice.service;

import com.tripforge.tripservice.dto.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.*;

@Service
public class TripService {
    @Autowired
    private RestTemplate restTemplate;

    private final String HOTEL_SERVICE_URL = "http://hotel-service:8080/api/hotels/recommend";
    private final String BUDGET_SERVICE_URL = "http://budget-service:8080/api/budgets/calculate";

    public TripResponse createTrip(CreateTripRequest request) {
        // 1. Calculate duration
        LocalDate start = LocalDate.parse(request.startDate);
        LocalDate end = LocalDate.parse(request.endDate);
        int days = (int) ChronoUnit.DAYS.between(start, end) + 1;
        if (days <= 0) days = 1;

        // 2. Fetch Hotels from Hotel Service
        List<HotelDto> recommendedHotels = new ArrayList<>();
        try {
            Map<String, Object> hotelReq = new HashMap<>();
            hotelReq.put("destination", request.destination);
            hotelReq.put("budget", request.budget / days); // daily budget
            
            HotelDto[] response = restTemplate.postForObject(HOTEL_SERVICE_URL, hotelReq, HotelDto[].class);
            if (response != null) {
                recommendedHotels = Arrays.asList(response);
            }
        } catch (Exception e) {
            System.err.println("Failed to reach Hotel Service, using fallback: " + e.getMessage());
            // Fallback mock
        }

        // 3. Select best hotel (or fallback)
        double stayCost = recommendedHotels.isEmpty() ? 150.0 * days : recommendedHotels.get(0).price * days;

        // 4. Calculate Budget from Budget Service
        BudgetResponse budgetDetails = null;
        try {
            Map<String, Object> budgetReq = new HashMap<>();
            budgetReq.put("maxBudget", request.budget);
            budgetReq.put("hotelCost", stayCost);
            budgetReq.put("foodEstimate", 50.0 * days);
            budgetReq.put("transportCost", 30.0 * days);
            budgetReq.put("attractionCost", 40.0 * days);

            budgetDetails = restTemplate.postForObject(BUDGET_SERVICE_URL, budgetReq, BudgetResponse.class);
        } catch (Exception e) {
            System.err.println("Failed to reach Budget Service: " + e.getMessage());
        }

        // 5. Generate Itinerary (Mock logic for now)
        Map<Integer, List<String>> itinerary = new LinkedHashMap<>();
        for (int i = 1; i <= days; i++) {
            itinerary.put(i, List.of("Activity A", "Activity B"));
        }

        return new TripResponse(
            request.destination,
            itinerary,
            List.of("Attraction 1", "Attraction 2"),
            budgetDetails != null ? budgetDetails.totalCost / days : stayCost / days + 120.0
        );
    }
}
"""
with open(f"{service_dir}/TripService.java", "w") as f: f.write(trip_svc)

print("Inter-service communication implemented.")
