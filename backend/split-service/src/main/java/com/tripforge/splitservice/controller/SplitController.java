package com.tripforge.splitservice.controller;

import java.util.Map;

import com.tripforge.splitservice.dto.SplitRequest;
import com.tripforge.splitservice.dto.SplitResponse;
import com.tripforge.splitservice.service.SplitService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;

@RestController
@RequestMapping("/api/splits")
public class SplitController {
    @Autowired
    private SplitService service;

    @PostMapping("/calculate")
    public ResponseEntity<SplitResponse> calculate(@Valid @RequestBody SplitRequest request) {
        return ResponseEntity.ok(service.calculateSplit(request));
    }
}
