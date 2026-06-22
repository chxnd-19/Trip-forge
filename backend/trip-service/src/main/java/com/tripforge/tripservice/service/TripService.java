package com.tripforge.tripservice.service;

import com.tripforge.tripservice.dto.*;
import com.tripforge.tripservice.entity.Trip;
import com.tripforge.tripservice.repository.TripRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class TripService {
    private static final Logger log = LoggerFactory.getLogger(TripService.class);

    @Autowired
    private RestTemplate restTemplate;

    @Autowired
    private TripRepository tripRepository;

    @Value("${HOTEL_SERVICE_URL:http://hotel-service:8080/api/hotels/recommend}")
    private String HOTEL_SERVICE_URL;

    @Value("${BUDGET_SERVICE_URL:http://budget-service:8080/api/budgets/calculate}")
    private String BUDGET_SERVICE_URL;

    @Value("${ML_HOTEL_URL:http://ml-service:8000/ml/hotel-rank}")
    private String ML_HOTEL_URL;

    @Value("${ML_ITINERARY_URL:http://ml-service:8000/ml/generate-itinerary}")
    private String ML_ITINERARY_URL;

    @Value("${SPLIT_SERVICE_URL:http://split-service:8080/api/splits/equal}")
    private String SPLIT_SERVICE_URL;

    @Value("${GOOGLE_API_KEY:}")
    private String googleApiKey;

    public TripResponse createTrip(CreateTripRequest request) {
        log.info("Forging real-world resilient odyssey to: {}", request.destination);
        Trip savedTrip = persistTrip(request);
        return forgeResponse(savedTrip, null);
    }

    public TripResponse getTrip(Long id) {
        Trip trip = tripRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Trip not found"));
        return forgeResponse(trip, null);
    }

    public TripResponse changeHotel(ChangeHotelRequest pivotReq) {
        Trip trip = tripRepository.findById(pivotReq.tripId)
                .orElseThrow(() -> new RuntimeException("Trip not found"));
        return forgeResponse(trip, pivotReq.feedbackType);
    }

    public List<Trip> getAllTrips() {
        return tripRepository.findAll().stream()
                .sorted(Comparator.comparing(Trip::getId).reversed())
                .collect(Collectors.toList());
    }

    public void deleteTrip(Long id) {
        tripRepository.deleteById(id);
    }

    private TripResponse forgeResponse(Trip trip, String feedback) {
        int daysCount = calculateDays(trip.getStartDate(), trip.getEndDate());
        
        List<HotelDto> rankedHotels = rankHotels(fetchHotels(trip), trip.getBudget() / daysCount, feedback, trip.getDestination());
        HotelDto bestHotel = rankedHotels.isEmpty() ? null : rankedHotels.get(0);
        List<HotelDto> alternatives = rankedHotels.size() > 1 ? rankedHotels.subList(1, Math.min(rankedHotels.size(), 4)) : List.of();
        
        ItineraryResponse itinerary = fetchItinerary(trip, daysCount);
        
        double stayCost = (bestHotel != null ? bestHotel.getPrice() : 150.0) * daysCount;
        BudgetResponse budgetRes = calculateBudget(trip, stayCost, daysCount, itinerary.totalEstimatedCost);
        
        double totalToSplit = (budgetRes != null) ? budgetRes.totalCost : stayCost + itinerary.totalEstimatedCost;
        double perPerson = calculateSplit(totalToSplit, trip.getTravelers());

        return new TripResponse(
            trip.getId(),
            trip.getDestination(),
            itinerary.days,
            bestHotel,
            alternatives,
            budgetRes,
            totalToSplit,
            perPerson,
            itinerary.fallback_mode,
            googleApiKey
        );
    }

    private int calculateDays(String startStr, String endStr) {
        try {
            LocalDate start = LocalDate.parse(startStr);
            LocalDate end = LocalDate.parse(endStr);
            return (int) ChronoUnit.DAYS.between(start, end) + 1;
        } catch (Exception e) { return 1; }
    }

    private ItineraryResponse fetchItinerary(Trip trip, int days) {
        try {
            Map<String, Object> req = new HashMap<>();
            req.put("destination", trip.getDestination());
            req.put("days", days);
            req.put("budget", trip.getBudget());
            req.put("interests", trip.getInterests());
            // In a real app, we'd pass learned pacing here
            req.put("user_pacing", "moderate");
            ItineraryResponse res = restTemplate.postForObject(ML_ITINERARY_URL, req, ItineraryResponse.class);
            if (res != null) {
                if (res.fallback_mode == null) {
                    res.fallback_mode = false;
                }
                return res;
            }
            return getFallbackItinerary(trip, days);
        } catch (Exception e) {
            log.error("ML Real-World Engine Failed: {}", e.getMessage());
            return getFallbackItinerary(trip, days);
        }
    }

    private List<HotelDto> fetchHotels(Trip trip) {
        try {
            HotelRecommendationRequest hrReq = new HotelRecommendationRequest();
            hrReq.destination = trip.getDestination();
            hrReq.budget = trip.getBudget();
            HotelDto[] response = restTemplate.postForObject(HOTEL_SERVICE_URL, hrReq, HotelDto[].class);
            return response != null ? Arrays.asList(response) : List.of();
        } catch (Exception e) { return List.of(); }
    }

    private List<HotelDto> rankHotels(List<HotelDto> hotels, double dailyBudget, String feedback, String destination) {
        try {
            Map<String, Object> mlReq = new HashMap<>();
            mlReq.put("preferences", Map.of("budget", dailyBudget));
            mlReq.put("hotels", hotels);
            mlReq.put("feedback", feedback);
            mlReq.put("destination", destination);
            HotelDto[] mlRes = restTemplate.postForObject(ML_HOTEL_URL, mlReq, HotelDto[].class);
            return mlRes != null ? Arrays.asList(mlRes) : hotels;
        } catch (Exception e) { return hotels; }
    }

    private BudgetResponse calculateBudget(Trip trip, double stayCost, int days, double activityCost) {
        try {
            Map<String, Object> bReq = new HashMap<>();
            bReq.put("maxBudget", trip.getBudget());
            bReq.put("hotelCost", stayCost);
            bReq.put("foodEstimate", 60.0 * days);
            bReq.put("transportCost", 30.0 * days);
            bReq.put("attractionCost", activityCost);
            return restTemplate.postForObject(BUDGET_SERVICE_URL, bReq, BudgetResponse.class);
        } catch (Exception e) { return null; }
    }

    private double calculateSplit(double total, int people) {
        try {
            Map<String, Object> sReq = new HashMap<>();
            sReq.put("totalAmount", total);
            sReq.put("numTravelers", people);
            SplitResponse sRes = restTemplate.postForObject(SPLIT_SERVICE_URL, sReq, SplitResponse.class);
            return sRes != null ? sRes.perPersonCost : total / (people > 0 ? people : 1);
        } catch (Exception e) { return total / (people > 0 ? people : 1); }
    }

    private Trip persistTrip(CreateTripRequest req) {
        Trip trip = new Trip();
        trip.setDestination(req.destination);
        trip.setBudget(req.budget);
        trip.setTravelers(req.travelers);
        trip.setStartDate(req.startDate);
        trip.setEndDate(req.endDate);
        trip.setInterests(req.interests);
        return tripRepository.save(trip);
    }

    private ItineraryResponse getFallbackItinerary(Trip trip, int days) {
        List<DayDto> dayList = new ArrayList<>();
        for (int i = 1; i <= days; i++) {
            List<ActivityDto> activities = List.of(
                new ActivityDto("Historic District", "09:00 AM", "Calm and quiet morning exploration.", "Old Town", "Sightseeing", 4.8, 12000, 98.5, "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?auto=format&fit=crop&w=800&q=80", List.of(), "Selected for historical depth.", "Google Verified", "Classical charm.", Map.of(), Map.of(), "Soft morning light.", 48.8, 2.3, "Open Now", "2 Hours", "Local Cafe", Map.of("restrooms", "Available"), null, null, null)
            );
            dayList.add(new DayDto(i, "Day " + i + " – Resilience Mode", activities, Map.of("walking_distance", "1.2 km", "real_world_status", "Optimal conditions"), null, null));
        }
        return new ItineraryResponse(dayList, 100.0 * days, "Clear & Calm", "8:15 PM", false, true);
    }
}
