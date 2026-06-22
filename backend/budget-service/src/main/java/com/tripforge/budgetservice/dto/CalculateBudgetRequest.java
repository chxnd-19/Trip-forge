package com.tripforge.budgetservice.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;

public class CalculateBudgetRequest {
    @NotNull @Min(0) public Double maxBudget;
    @NotNull @Min(0) public Double hotelCost;
    @NotNull @Min(0) public Double foodEstimate;
    @NotNull @Min(0) public Double transportCost;
    @NotNull @Min(0) public Double attractionCost;
}
