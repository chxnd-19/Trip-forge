package com.tripforge.splitservice.service;

import com.tripforge.splitservice.repository.SplitDetailRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class SplitDetailService {
    @Autowired
    private SplitDetailRepository repository;
    
    // Business logic goes here
}
