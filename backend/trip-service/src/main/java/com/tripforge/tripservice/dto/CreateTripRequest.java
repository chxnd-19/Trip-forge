package com.tripforge.tripservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Min;
import java.util.List;

public class CreateTripRequest {
    @NotBlank public String destination;
    @NotBlank public String startDate;
    @NotBlank public String endDate;
    @NotNull @Min(1) public Double budget;
    @NotNull @Min(1) public Integer travelers;
    public List<String> interests;
}
