package com.tripforge.splitservice.service;

import com.tripforge.splitservice.dto.SplitRequest;
import com.tripforge.splitservice.dto.SplitResponse;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class SplitService {

    public SplitResponse calculateSplit(SplitRequest request) {
        if ("CUSTOM".equalsIgnoreCase(request.splitType)) {
            if (request.customShares == null || request.customShares.size() != request.numTravelers) {
                return new SplitResponse(null, null, "Custom shares must match the number of travelers.");
            }
            
            double sum = request.customShares.stream().mapToDouble(Double::doubleValue).sum();
            if (Math.abs(sum - request.totalCost) > 0.01) {
                return new SplitResponse(null, null, "Sum of custom shares must equal total cost.");
            }
            
            return new SplitResponse(null, request.customShares, "Custom split calculated successfully.");
        } else {
            // Default: EQUAL
            double perPerson = request.totalCost / request.numTravelers;
            double rounded = Math.round(perPerson * 100.0) / 100.0;
            return new SplitResponse(rounded, null, "Equal split calculated successfully.");
        }
    }
}
