package com.tripforge.tripservice.entity;

import jakarta.persistence.*;
import lombok.*;
import java.util.List;

@Entity
@Table(name = "trips")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Trip {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String destination;
    private String startDate;
    private String endDate;
    private Double budget;
    private Integer travelers;
    
    @ElementCollection
    private List<String> interests;
}
