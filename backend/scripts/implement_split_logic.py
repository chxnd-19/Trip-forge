import os

dtos_dir = "split-service/src/main/java/com/tripforge/splitservice/dto"
service_dir = "split-service/src/main/java/com/tripforge/splitservice/service"
controller_dir = "split-service/src/main/java/com/tripforge/splitservice/controller"

os.makedirs(dtos_dir, exist_ok=True)

# 1. DTOs
split_req = """package com.tripforge.splitservice.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;
import java.util.List;

public class SplitRequest {
    @NotNull @Min(0) public Double totalCost;
    @NotNull @Min(1) public Integer numTravelers;
    public String splitType; // EQUAL or CUSTOM
    public List<Double> customShares;
}
"""
with open(f"{dtos_dir}/SplitRequest.java", "w") as f: f.write(split_req)

split_res = """package com.tripforge.splitservice.dto;

import java.util.List;

public class SplitResponse {
    public Double perPersonCost;
    public List<Double> individualShares;
    public String message;

    public SplitResponse(Double perPersonCost, List<Double> individualShares, String message) {
        this.perPersonCost = perPersonCost;
        this.individualShares = individualShares;
        this.message = message;
    }
}
"""
with open(f"{dtos_dir}/SplitResponse.java", "w") as f: f.write(split_res)

# 2. Service
split_svc = """package com.tripforge.splitservice.service;

import com.tripforge.splitservice.dto.SplitRequest;
import com.tripforge.splitservice.dto.SplitResponse;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class SplitService {

    public SplitResponse calculateSplit(SplitRequest request) {
        if ("CUSTOM".equalsIgnoreCase(request.splitType)) {
            if (request.customShares == null || request.customShares.size() != request.numTravelers) {
                return new SplitResponse(null, null, "Custom shares must match the number of travelers.");
            }
            
            double sum = request.customShares.stream().mapToDouble(Double::doubleValue).sum();
            if (Math.abs(sum - request.totalCost) > 0.01) {
                return new SplitResponse(null, null, "Sum of custom shares must equal total cost.");
            }
            
            return new SplitResponse(null, request.customShares, "Custom split calculated successfully.");
        } else {
            // Default: EQUAL
            double perPerson = request.totalCost / request.numTravelers;
            double rounded = Math.round(perPerson * 100.0) / 100.0;
            return new SplitResponse(rounded, null, "Equal split calculated successfully.");
        }
    }
}
"""
with open(f"{service_dir}/SplitService.java", "w") as f: f.write(split_svc)

# 3. Controller
split_ctrl = """package com.tripforge.splitservice.controller;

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
"""
with open(f"{controller_dir}/SplitController.java", "w") as f: f.write(split_ctrl)

print("Split logic generated successfully.")
