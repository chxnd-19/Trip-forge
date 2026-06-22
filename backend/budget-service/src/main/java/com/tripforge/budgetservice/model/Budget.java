package com.tripforge.budgetservice.model;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "budgets")
public class Budget {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id; private Long tripId; private Double totalAmount; private Double hotelCost; private Double flightsCost;

    // Getters and Setters omitted for brevity in MVP
}
