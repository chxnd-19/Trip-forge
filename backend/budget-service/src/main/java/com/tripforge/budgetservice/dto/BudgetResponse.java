package com.tripforge.budgetservice.dto;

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
