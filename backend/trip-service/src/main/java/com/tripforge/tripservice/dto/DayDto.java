package com.tripforge.tripservice.dto;

import java.util.List;
import java.util.Map;
import lombok.*;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class DayDto {
    private Integer dayNumber;
    private String title;
    private List<ActivityDto> activities;
    private Map<String, Object> summary;
    private String route_map;
    private String weather_icon;
}

