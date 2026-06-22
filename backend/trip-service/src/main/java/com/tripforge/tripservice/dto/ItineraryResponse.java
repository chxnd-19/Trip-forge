package com.tripforge.tripservice.dto;

import java.util.List;
import lombok.*;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ItineraryResponse {
    public List<DayDto> days;
    public Double totalEstimatedCost;
    public String weather_intel;
    public String sunset_time;
    public Boolean personalization_applied;
    public Boolean fallback_mode;
}
