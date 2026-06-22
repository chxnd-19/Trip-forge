package com.tripforge.tripservice.repository;

import com.tripforge.tripservice.entity.TripFeedback;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface TripFeedbackRepository extends JpaRepository<TripFeedback, Long> {
    List<TripFeedback> findByTripIdOrderByCreatedAtDesc(Long tripId);
    List<TripFeedback> findByUserId(String userId);
}
