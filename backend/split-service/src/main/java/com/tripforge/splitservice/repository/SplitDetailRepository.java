package com.tripforge.splitservice.repository;

import com.tripforge.splitservice.model.SplitDetail;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface SplitDetailRepository extends JpaRepository<SplitDetail, Long> {
}
