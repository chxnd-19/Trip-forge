package com.tripforge.splitservice.model;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "splitdetails")
public class SplitDetail {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id; private Long tripId; private Double totalAmount; private Double perPersonAmount; private Integer numTravelers;

    // Getters and Setters omitted for brevity in MVP
}
