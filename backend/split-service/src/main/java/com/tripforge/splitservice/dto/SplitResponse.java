package com.tripforge.splitservice.dto;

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
