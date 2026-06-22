package com.tripforge.hotelservice.service;

import java.util.Map;
import java.util.List;
import com.tripforge.hotelservice.dto.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.web.client.RestTemplate;
import org.springframework.http.ResponseEntity;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class HotelService {
    @Autowired
    private RestTemplate restTemplate;

    @Value("${ML_SERVICE_URL:http://localhost:8000}")
    private String mlServiceUrl;

    // Local fallback database
    private final Map<String, List<HotelDto>> hotelDb = Map.of(
        "Paris", List.of(
            new HotelDto("p1", "Hôtel Ritz Paris", 1200.0, 4.9, 1500, "15 Place Vendôme, Paris", 0.1, List.of("Luxury"), "Central", null, "Opulence")
        ),
        "Tokyo", List.of(
            new HotelDto("t1", "Park Hyatt Tokyo", 850.0, 4.8, 980, "3-7-1-2 Nishi-Shinjuku, Tokyo", 1.5, List.of("Skyline"), "Shinjuku", null, "Iconic")
        )
    );

    @Cacheable(value = "hotels", key = "#request.destination")
    public List<HotelDto> recommendHotels(HotelRecommendationRequest request) {
        List<HotelDto> localHotels = hotelDb.getOrDefault(request.destination, new ArrayList<>());

        try {
            MlServiceRequest mlReq = new MlServiceRequest();
            mlReq.hotels = localHotels;
            mlReq.feedback = request.feedback;
            mlReq.destination = request.destination; // PASS DESTINATION FOR GOOGLE API
            mlReq.preferences = new MlServiceRequest.Preferences();
            mlReq.preferences.budget = request.budget;

            ResponseEntity<MlServiceResponse> response = restTemplate.postForEntity(
                mlServiceUrl + "/ml/hotel-rank", 
                mlReq, 
                MlServiceResponse.class
            );

            if (response.getBody() != null && response.getBody().recommended_hotels != null) {
                return response.getBody().recommended_hotels;
            }
        } catch (Exception e) {
            System.err.println("Google/ML Fetch Failed: " + e.getMessage());
        }

        return localHotels;
    }
}
