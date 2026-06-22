import os

# 1. Refactor TripService.java
trip_svc_file = "trip-service/src/main/java/com/tripforge/tripservice/service/TripService.java"
trip_svc_code = """package com.tripforge.tripservice.service;

import com.tripforge.tripservice.dto.*;
import com.tripforge.tripservice.entity.Trip;
import com.tripforge.tripservice.repository.TripRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class TripService {
    private static final Logger log = LoggerFactory.getLogger(TripService.class);

    @Autowired
    private RestTemplate restTemplate;

    @Autowired
    private TripRepository tripRepository;

    private final String HOTEL_SERVICE_URL = "http://hotel-service:8080/api/hotels/recommend";
    private final String BUDGET_SERVICE_URL = "http://budget-service:8080/api/budgets/calculate";
    private final String ML_SERVICE_URL = "http://ml-service:8000/ml/hotel-rank";
    private final String SPLIT_SERVICE_URL = "http://split-service:8080/api/splits/equal";

    @Cacheable(value = "trips", key = "#request.destination + #request.budget")
    public TripResponse createTrip(CreateTripRequest request) {
        log.info("Forging a new trip to: {}", request.destination);
        
        LocalDate start = LocalDate.parse(request.startDate);
        LocalDate end = LocalDate.parse(request.endDate);
        int days = (int) ChronoUnit.DAYS.between(start, end) + 1;
        if (days <= 0) days = 1;

        List<HotelDto> rawHotels = fetchHotels(request);
        List<HotelDto> rankedHotels = rankHotels(rawHotels, request.budget / days);
        HotelDto bestHotel = rankedHotels.isEmpty() ? null : rankedHotels.get(0);
        double stayCost = (bestHotel != null ? bestHotel.price : 150.0) * days;

        BudgetResponse budgetRes = calculateBudget(request, stayCost, days);
        double totalToSplit = (budgetRes != null) ? budgetRes.totalCost : stayCost + (120.0 * days);
        double perPerson = calculateSplit(totalToSplit, request.numTravelers);

        persistTrip(request, bestHotel, budgetRes);

        Map<Integer, List<String>> itinerary = new LinkedHashMap<>();
        for (int i = 1; i <= days; i++) {
            itinerary.put(i, List.of("Visit landmark " + i, "Local experience"));
        }

        return new TripResponse(request.destination, itinerary, bestHotel, budgetRes, perPerson);
    }

    private List<HotelDto> fetchHotels(CreateTripRequest request) {
        try {
            HotelDto[] response = restTemplate.postForObject(HOTEL_SERVICE_URL, request, HotelDto[].class);
            return response != null ? Arrays.asList(response) : getFallbackHotels(request.destination);
        } catch (Exception e) {
            log.error("Hotel Service unreachable: {}", e.getMessage());
            return getFallbackHotels(request.destination);
        }
    }

    private List<HotelDto> rankHotels(List<HotelDto> hotels, double dailyBudget) {
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("hotels", hotels);
            mlReq.put("preferences", Map.of("budget", dailyBudget));
            HotelDto[] mlRes = restTemplate.postForObject(ML_SERVICE_URL, mlReq, HotelDto[].class);
            return mlRes != null ? Arrays.asList(mlRes) : ruleBasedRanking(hotels, dailyBudget);
        } catch (Exception e) {
            log.error("ML Service unreachable: {}", e.getMessage());
            return ruleBasedRanking(hotels, dailyBudget);
        }
    }

    private BudgetResponse calculateBudget(CreateTripRequest request, double stayCost, int days) {
        try {
            Map<String, Object> bReq = new HashMap<>();
            bReq.put("maxBudget", request.budget);
            bReq.put("hotelCost", stayCost);
            bReq.put("foodEstimate", 50.0 * days);
            bReq.put("transportCost", 30.0 * days);
            bReq.put("attractionCost", 40.0 * days);
            return restTemplate.postForObject(BUDGET_SERVICE_URL, bReq, BudgetResponse.class);
        } catch (Exception e) {
            log.error("Budget Service unreachable: {}", e.getMessage());
            return null;
        }
    }

    private double calculateSplit(double total, int people) {
        try {
            Map<String, Object> sReq = new HashMap<>();
            sReq.put("totalAmount", total);
            sReq.put("numTravelers", people);
            SplitResponse sRes = restTemplate.postForObject(SPLIT_SERVICE_URL, sReq, SplitResponse.class);
            return sRes != null ? sRes.perPersonCost : total / people;
        } catch (Exception e) {
            log.error("Split Service unreachable: {}", e.getMessage());
            return total / people;
        }
    }

    private void persistTrip(CreateTripRequest req, HotelDto hotel, BudgetResponse budget) {
        try {
            Trip trip = new Trip();
            trip.setDestination(req.destination);
            trip.setBudget(req.budget);
            trip.setNumTravelers(req.numTravelers);
            tripRepository.save(trip);
        } catch (Exception e) {
            log.error("Failed to persist trip: {}", e.getMessage());
        }
    }

    private List<HotelDto> getFallbackHotels(String destination) {
        HotelDto d = new HotelDto();
        d.id = "fallback"; d.name = "Global Explorer Inn"; d.price = 120.0; d.rating = 4.0;
        return List.of(d);
    }

    private List<HotelDto> ruleBasedRanking(List<HotelDto> hotels, double budget) {
        return hotels.stream()
                .sorted(Comparator.comparingDouble((HotelDto h) -> Math.abs(h.price - budget)))
                .limit(5).collect(Collectors.toList());
    }
}
"""
with open(trip_svc_file, "w") as f:
    f.write(trip_svc_code)

# 2. Refine HotelService.java Caching
hotel_svc_file = "hotel-service/src/main/java/com/tripforge/hotelservice/service/HotelService.java"
if os.path.exists(hotel_svc_file):
    with open(hotel_svc_file, "r") as f: content = f.read()
    if "@Cacheable(value = \"hotels\", key = \"#request.destination + #request.budget\")" in content:
        content = content.replace(
            "@Cacheable(value = \"hotels\", key = \"#request.destination + #request.budget\")",
            "@Cacheable(value = \"hotels\", key = \"#request.destination\")"
        )
        with open(hotel_svc_file, "w") as f: f.write(content)

print("Redis caching and TripService refactoring complete.")
