package com.tripforge.budgetservice.controller;

import java.util.Map;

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
