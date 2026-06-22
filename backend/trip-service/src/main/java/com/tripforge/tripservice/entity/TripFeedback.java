package com.tripforge.tripservice.entity;

import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;

/**
 * PHASE 14 — Stores per-trip, per-day feedback for personalization.
 */
@Entity
@Table(name = "trip_feedback")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class TripFeedback {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private Long tripId;

    @Column(nullable = false)
    private String userId;

    @Column(nullable = false)
    private Integer dayNumber;

    /** "packed" | "perfect" | "slow" */
    @Column(nullable = false)
    private String score;

    @Column(length = 1000)
    private String skippedActivities; // JSON array as string

    @Column(nullable = false)
    private Instant createdAt;

    @PrePersist
    protected void onCreate() {
        this.createdAt = Instant.now();
    }
}
