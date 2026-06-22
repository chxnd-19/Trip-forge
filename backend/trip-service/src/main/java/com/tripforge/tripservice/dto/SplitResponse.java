package com.tripforge.tripservice.dto;

import java.util.Map;

public class SplitResponse {
    public Double totalAmount;
    public Integer numTravelers;
    public Double perPersonCost;
    public Map<String, Double> customSplits;
}
