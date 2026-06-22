package com.tripforge.tripservice.entity;

import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;

/**
 * PHASE 14 — Persists user profile vector for personalization.
 */
@Entity
@Table(name = "user_preferences")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class UserPreferences {

    @Id
    @Column(nullable = false)
    private String userId;

    /** "budget" | "moderate" | "luxury" */
    @Column
    private String budgetPreference;

    /** "relaxed" | "moderate" | "packed" */
    @Column
    private String pacingPreference;

    /** JSON array as string: ["Culture","Food","Nature"] */
    @Column(length = 500)
    private String interests;

    /** "budget" | "midrange" | "luxury" */
    @Column
    private String hotelPreference;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    @PreUpdate
    protected void onUpdate() {
        this.updatedAt = Instant.now();
    }
}
