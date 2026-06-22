package com.tripforge.tripservice.dto;

import lombok.*;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class HotelDto {
    private String id;
    private String name;
    private Double price;
    private Double rating;
    private Integer reviews;
    private String address;
    private Double distance_from_center;
    private java.util.List<String> amenities;
    private String area;
    private String image;
    private String recommendation_reason;
}

