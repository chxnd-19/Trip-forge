package com.tripforge.tripservice.controller;

import java.util.List;
import com.tripforge.tripservice.dto.CreateTripRequest;
import com.tripforge.tripservice.dto.ChangeHotelRequest;
import com.tripforge.tripservice.dto.TripResponse;
import com.tripforge.tripservice.entity.Trip;
import com.tripforge.tripservice.service.TripService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;

@RestController
@RequestMapping("/api/trips")
public class TripController {
    @Autowired
    private TripService service;

    @GetMapping
    public ResponseEntity<List<Trip>> getAllTrips() {
        return ResponseEntity.ok(service.getAllTrips());
    }

    @PostMapping
    public ResponseEntity<TripResponse> createTrip(@Valid @RequestBody CreateTripRequest request) {
        return ResponseEntity.ok(service.createTrip(request));
    }

    @PostMapping("/pivot")
    public ResponseEntity<TripResponse> changeHotel(@Valid @RequestBody ChangeHotelRequest request) {
        return ResponseEntity.ok(service.changeHotel(request));
    }

    @GetMapping("/{id}")
    public ResponseEntity<TripResponse> getTrip(@PathVariable Long id) {
        return ResponseEntity.ok(service.getTrip(id));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteTrip(@PathVariable Long id) {
        service.deleteTrip(id);
        return ResponseEntity.noContent().build();
    }
}