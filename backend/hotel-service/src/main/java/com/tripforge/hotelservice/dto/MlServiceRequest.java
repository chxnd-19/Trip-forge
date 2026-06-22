package com.tripforge.hotelservice.dto;

import java.util.List;

public class MlServiceRequest {
    public Preferences preferences;
    public List<HotelDto> hotels;
    public String feedback;
    public String destination;

    public static class Preferences {
        public Double budget;
        public String travel_style;
        public String hotel_preference;
    }
}
