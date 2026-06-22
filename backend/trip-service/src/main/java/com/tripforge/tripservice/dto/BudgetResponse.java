package com.tripforge.tripservice.dto;

import java.util.Map;
import java.util.List;

public class BudgetResponse {
    public Double totalCost;
    public Boolean isOverBudget;
    public Map<String, Double> breakdown;
    public List<String> suggestions;
}
