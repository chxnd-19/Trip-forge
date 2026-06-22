import os

trip_base = "trip-service/src/main/java/com/tripforge/tripservice"

# 1. Update AppConfig with Timeouts
config_code = """package com.tripforge.tripservice.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestTemplate;

@Configuration
public class AppConfig {
    @Bean
    public RestTemplate restTemplate() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(3000); // 3 seconds
        factory.setReadTimeout(5000);    // 5 seconds
        return new RestTemplate(factory);
    }
}
"""
with open(f"{trip_base}/config/AppConfig.java", "w") as f: f.write(config_code)

# 2. Update TripService with direct ML call
trip_svc_file = f"{trip_base}/service/TripService.java"
with open(trip_svc_file, "r") as f: content = f.read()

# Add ML service URL and Logic
ml_url_def = '    private final String ML_SERVICE_URL = "http://ml-service:8000/ml/hotel-rank";'
if "private final String BUDGET_SERVICE_URL" in content:
    content = content.replace(
        "private final String BUDGET_SERVICE_URL = \"http://budget-service:8080/api/budgets/calculate\";",
        "private final String BUDGET_SERVICE_URL = \"http://budget-service:8080/api/budgets/calculate\";\\n" + ml_url_def
    )

# Logic to call ML Service
ml_call_logic = """        // 2. Fetch Hotels from Hotel Service
        List<HotelDto> rawHotels = new ArrayList<>();
        try {
            HotelDto[] response = restTemplate.postForObject(HOTEL_SERVICE_URL, request, HotelDto[].class);
            if (response != null) rawHotels = Arrays.asList(response);
        } catch (Exception e) {
            log.error("Failed to reach Hotel Service: {}", e.getMessage());
        }

        // 2b. Call ML Service for Ranking
        List<HotelDto> rankedHotels = rawHotels;
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("hotels", rawHotels);
            mlReq.put("preferences", Map.of("budget", request.budget / days, "rating_weight", 0.7));
            
            HotelDto[] mlResponse = restTemplate.postForObject(ML_SERVICE_URL, mlReq, HotelDto[].class);
            if (mlResponse != null) rankedHotels = Arrays.asList(mlResponse);
        } catch (Exception e) {
            log.error("ML Ranking failed, using raw data: {}", e.getMessage());
        }"""

if "// 2. Fetch Hotels from Hotel Service" in content:
    # Find the block and replace
    start_tag = "// 2. Fetch Hotels from Hotel Service"
    end_tag = "// 3. Select best hotel (or fallback)"
    parts = content.split(start_tag)
    parts_end = parts[1].split(end_tag)
    content = parts[0] + ml_call_logic + "\\n\\n        " + end_tag + parts_end[1]

with open(trip_svc_file, "w") as f: f.write(content)

print("Advanced communication with timeouts and direct ML ranking implemented.")
