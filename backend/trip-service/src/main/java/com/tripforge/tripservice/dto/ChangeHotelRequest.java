package com.tripforge.tripservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public class ChangeHotelRequest {
    @NotNull
    public Long tripId;
    
    @NotBlank
    public String feedbackType; // CHEAPER, BETTER_RATING, CLOSER
}
