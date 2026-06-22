package com.tripforge.tripservice.repository;

import com.tripforge.tripservice.entity.Trip;
import org.springframework.data.jpa.repository.JpaRepository;

public interface TripRepository extends JpaRepository<Trip, Long> {
}
