import os

dtos_dir = "hotel-service/src/main/java/com/tripforge/hotelservice/dto"
service_dir = "hotel-service/src/main/java/com/tripforge/hotelservice/service"
controller_dir = "hotel-service/src/main/java/com/tripforge/hotelservice/controller"
config_dir = "hotel-service/src/main/java/com/tripforge/hotelservice/config"

os.makedirs(dtos_dir, exist_ok=True)
os.makedirs(config_dir, exist_ok=True)

# 1. Config for RestTemplate
config_class = """package com.tripforge.hotelservice.config;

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

# 2. DTOs
hotel_req = """package com.tripforge.hotelservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;

public class HotelRecommendationRequest {
    @NotBlank public String destination;
    @NotNull @Min(1) public Double budget;
    public String feedback; // Optional: cheaper, better_rating
}
"""
with open(f"{dtos_dir}/HotelRecommendationRequest.java", "w") as f: f.write(hotel_req)

hotel_dto = """package com.tripforge.hotelservice.dto;

import java.util.List;

public class HotelDto {
    public String id;
    public String name;
    public Double price;
    public Double rating;
    public Double distance_from_center;
    public List<String> amenities;

    public HotelDto() {}

    public HotelDto(String id, String name, Double price, Double rating, Double distance, List<String> amenities) {
        this.id = id;
        this.name = name;
        this.price = price;
        this.rating = rating;
        this.distance_from_center = distance;
        this.amenities = amenities;
    }
}
"""
with open(f"{dtos_dir}/HotelDto.java", "w") as f: f.write(hotel_dto)

ml_req = """package com.tripforge.hotelservice.dto;

import java.util.List;

public class MlServiceRequest {
    public Preferences preferences;
    public List<HotelDto> hotels;
    public String feedback;

    public static class Preferences {
        public Double budget;
        public String travel_style;
        public String hotel_preference;
    }
}
"""
with open(f"{dtos_dir}/MlServiceRequest.java", "w") as f: f.write(ml_req)

ml_res = """package com.tripforge.hotelservice.dto;

import java.util.List;

public class MlServiceResponse {
    public List<HotelDto> recommended_hotels;
}
"""
with open(f"{dtos_dir}/MlServiceResponse.java", "w") as f: f.write(ml_res)

# 3. Service
hotel_svc = """package com.tripforge.hotelservice.service;

import com.tripforge.hotelservice.dto.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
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

    // Mock database of hotels
    private final Map<String, List<HotelDto>> hotelDb = Map.of(
        "Tokyo", List.of(
            new HotelDto("1", "Ritz-Carlton Tokyo", 450.0, 4.8, 0.5, List.of("Pool", "Spa")),
            new HotelDto("2", "Shinjuku Granbell", 180.0, 4.2, 1.2, List.of("Bar")),
            new HotelDto("3", "Aman Tokyo", 850.0, 4.9, 0.8, List.of("Pool", "Gym")),
            new HotelDto("4", "Nine Hours Capsule", 45.0, 4.0, 2.0, List.of("WiFi")),
            new HotelDto("5", "Hotel Gracery", 150.0, 4.4, 0.2, List.of("Restaurant"))
        ),
        "Paris", List.of(
            new HotelDto("6", "Le Meurice", 600.0, 4.7, 0.3, List.of("Spa")),
            new HotelDto("7", "Ibis Styles", 120.0, 4.1, 1.5, List.of("Breakfast")),
            new HotelDto("8", "Plaza Athenee", 900.0, 4.9, 0.6, List.of("Gym")),
            new HotelDto("9", "Hotel Pullman", 200.0, 4.5, 0.5, List.of("Pool"))
        )
    );

    public List<HotelDto> recommendHotels(HotelRecommendationRequest request) {
        // 1. Fetch pool of hotels
        List<HotelDto> allHotels = hotelDb.getOrDefault(
            request.destination,
            List.of(
                new HotelDto("10", "Generic Luxury", 500.0, 4.5, 1.0, List.of("Pool")),
                new HotelDto("11", "Generic Budget", 80.0, 3.8, 3.0, List.of("WiFi"))
            )
        );

        // 2. Pre-filter wildly out of budget hotels (e.g. more than 3x the budget)
        List<HotelDto> filtered = allHotels.stream()
            .filter(h -> h.price <= request.budget * 3)
            .collect(Collectors.toList());

        // 3. Call ML Service
        try {
            MlServiceRequest mlReq = new MlServiceRequest();
            mlReq.hotels = filtered;
            mlReq.feedback = request.feedback;
            mlReq.preferences = new MlServiceRequest.Preferences();
            mlReq.preferences.budget = request.budget;
            mlReq.preferences.travel_style = "leisure";
            mlReq.preferences.hotel_preference = "any";

            ResponseEntity<MlServiceResponse> response = restTemplate.postForEntity(
                mlServiceUrl + "/ml/hotel-rank", 
                mlReq, 
                MlServiceResponse.class
            );

            if (response.getBody() != null && response.getBody().recommended_hotels != null) {
                return response.getBody().recommended_hotels;
            }
        } catch (Exception e) {
            System.err.println("Failed to reach ML service, falling back to local sort: " + e.getMessage());
        }

        // 4. Local Fallback (Sort by rating descending, then price ascending)
        return filtered.stream()
            .sorted(Comparator.comparing(HotelDto::rating).reversed()
            .thenComparing(HotelDto::price))
            .limit(5)
            .collect(Collectors.toList());
    }
}
"""
with open(f"{service_dir}/HotelService.java", "w") as f: f.write(hotel_svc)

# 4. Controller
hotel_ctrl = """package com.tripforge.hotelservice.controller;

import com.tripforge.hotelservice.dto.HotelRecommendationRequest;
import com.tripforge.hotelservice.dto.HotelDto;
import com.tripforge.hotelservice.service.HotelService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;
import java.util.List;

@RestController
@RequestMapping("/api/hotels")
public class HotelController {
    @Autowired
    private HotelService service;

    @PostMapping("/recommend")
    public ResponseEntity<List<HotelDto>> recommend(@Valid @RequestBody HotelRecommendationRequest request) {
        return ResponseEntity.ok(service.recommendHotels(request));
    }
}
"""
with open(f"{controller_dir}/HotelController.java", "w") as f: f.write(hotel_ctrl)

print("Hotel logic generated successfully.")
