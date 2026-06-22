package com.tripforge.tripservice.dto;

import lombok.*;
import java.util.Map;
import java.util.List;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ActivityDto {
    private String name;
    private String time;
    private String description;
    private String location;
    private String category;
    private Double rating;
    private Integer review_count;
    private Double confidence_score;
    private String image;
    private List<String> gallery;
    private String reasoning;
    private String attribution;
    private String insight;
    private Map<String, String> facts;
    private Map<String, String> travel_info;
    private String why_now;
    private Double lat;
    private Double lng;
    private String open_status;
    private String suggested_duration;
    private String hidden_gem_nearby;
    private Map<String, Object> realism_hints;
    private Map<String, String> suggestion;
    private String place_id;
    private String google_maps_url;
}

