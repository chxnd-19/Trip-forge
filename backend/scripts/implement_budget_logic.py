import os

dtos_dir = "budget-service/src/main/java/com/tripforge/budgetservice/dto"
service_dir = "budget-service/src/main/java/com/tripforge/budgetservice/service"
controller_dir = "budget-service/src/main/java/com/tripforge/budgetservice/controller"

os.makedirs(dtos_dir, exist_ok=True)

# 1. DTOs
budget_req = """package com.tripforge.budgetservice.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;

public class CalculateBudgetRequest {
    @NotNull @Min(0) public Double maxBudget;
    @NotNull @Min(0) public Double hotelCost;
    @NotNull @Min(0) public Double foodEstimate;
    @NotNull @Min(0) public Double transportCost;
    @NotNull @Min(0) public Double attractionCost;
}
"""
with open(f"{dtos_dir}/CalculateBudgetRequest.java", "w") as f: f.write(budget_req)

budget_res = """package com.tripforge.budgetservice.dto;

import java.util.List;
import java.util.Map;

public class BudgetResponse {
    public Double totalCost;
    public Boolean isOverBudget;
    public Map<String, Double> breakdown;
    public List<String> suggestions;

    public BudgetResponse(Double totalCost, Boolean isOverBudget, Map<String, Double> breakdown, List<String> suggestions) {
        this.totalCost = totalCost;
        this.isOverBudget = isOverBudget;
        this.breakdown = breakdown;
        this.suggestions = suggestions;
    }
}
"""
with open(f"{dtos_dir}/BudgetResponse.java", "w") as f: f.write(budget_res)

# 2. Service
budget_svc = """package com.tripforge.budgetservice.service;

import com.tripforge.budgetservice.dto.CalculateBudgetRequest;
import com.tripforge.budgetservice.dto.BudgetResponse;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class BudgetService {

    public BudgetResponse calculateBudget(CalculateBudgetRequest request) {
        // 1. Calculate Total Cost
        double totalCost = request.hotelCost + request.foodEstimate + request.transportCost + request.attractionCost;
        
        // 2. Breakdown Map
        Map<String, Double> breakdown = new LinkedHashMap<>();
        breakdown.put("hotel", request.hotelCost);
        breakdown.put("food", request.foodEstimate);
        breakdown.put("transport", request.transportCost);
        breakdown.put("attractions", request.attractionCost);

        // 3. Logic: Check if over budget
        boolean isOverBudget = totalCost > request.maxBudget;
        
        // 4. Rule-Engine for Suggestions
        List<String> suggestions = new ArrayList<>();
        
        if (isOverBudget) {
            double deficit = totalCost - request.maxBudget;
            suggestions.add(String.format("You are $%.2f over your budget.", deficit));
            
            // Check biggest offenders
            if (request.hotelCost > (request.maxBudget * 0.4)) {
                suggestions.add("Hotel costs are very high. Consider using the 'Change Hotel -> Cheaper' feature to find better alternatives.");
            }
            if (request.foodEstimate > (request.maxBudget * 0.3)) {
                suggestions.add("Your daily food estimate is eating into your budget. Consider local markets or cheaper dining options.");
            }
        } else {
            double surplus = request.maxBudget - totalCost;
            suggestions.add(String.format("Great job! You are $%.2f under budget.", surplus));
            if (surplus > (request.maxBudget * 0.2)) {
                suggestions.add("You have plenty of extra room. Consider treating yourself to a nicer hotel or more attractions.");
            }
        }

        return new BudgetResponse(
            Math.round(totalCost * 100.0) / 100.0,
            isOverBudget,
            breakdown,
            suggestions
        );
    }
}
"""
with open(f"{service_dir}/BudgetService.java", "w") as f: f.write(budget_svc)

# 3. Controller
budget_ctrl = """package com.tripforge.budgetservice.controller;

import com.tripforge.budgetservice.dto.CalculateBudgetRequest;
import com.tripforge.budgetservice.dto.BudgetResponse;
import com.tripforge.budgetservice.service.BudgetService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;

@RestController
@RequestMapping("/api/budgets")
public class BudgetController {
    @Autowired
    private BudgetService service;

    @PostMapping("/calculate")
    public ResponseEntity<BudgetResponse> calculate(@Valid @RequestBody CalculateBudgetRequest request) {
        return ResponseEntity.ok(service.calculateBudget(request));
    }
}
"""
with open(f"{controller_dir}/BudgetController.java", "w") as f: f.write(budget_ctrl)

print("Budget logic generated successfully.")
