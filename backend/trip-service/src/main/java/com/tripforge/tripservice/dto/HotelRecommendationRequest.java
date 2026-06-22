package com.tripforge.tripservice.dto;

import lombok.*;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class HotelRecommendationRequest {
    public String destination;
    public Double budget;
    public String feedback;
}
