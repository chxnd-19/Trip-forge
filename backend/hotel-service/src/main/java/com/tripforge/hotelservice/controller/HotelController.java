package com.tripforge.hotelservice.controller;

import java.util.Map;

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
