package com.tripforge.tripservice.dto;

import java.util.List;
import lombok.*;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TripResponse {
    private Long id;
    private String destination;
    private List<DayDto> days;
    
    // Integrated Data
    private HotelDto selectedHotel;
    private List<HotelDto> hotelAlternatives;
    private BudgetResponse budgetSummary;
    private Double totalCost;
    private Double costPerPerson;
    private Boolean fallback_mode;
    private String googleMapsApiKey;
}




