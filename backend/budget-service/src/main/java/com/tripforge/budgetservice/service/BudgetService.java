package com.tripforge.budgetservice.service;

import java.util.LinkedHashMap;

import java.util.ArrayList;

import java.util.HashMap;

import java.util.Map;

import java.util.List;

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
