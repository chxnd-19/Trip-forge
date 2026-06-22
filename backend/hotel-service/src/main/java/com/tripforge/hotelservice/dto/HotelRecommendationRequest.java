package com.tripforge.hotelservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;

public class HotelRecommendationRequest {
    @NotBlank public String destination;
    @NotNull @Min(1) public Double budget;
    public String feedback; // Optional: cheaper, better_rating
}
