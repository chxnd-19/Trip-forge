package com.tripforge.splitservice.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;
import java.util.List;

public class SplitRequest {
    @NotNull @Min(0) public Double totalCost;
    @NotNull @Min(1) public Integer numTravelers;
    public String splitType; // EQUAL or CUSTOM
    public List<Double> customShares;
}
