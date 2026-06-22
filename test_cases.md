# 🧪 TripForge: End-to-End Test Cases

This document outlines the critical test cases to verify the integrity and performance of the TripForge microservices orchestration.

---

## 1. Core Orchestration: Trip Creation
**Scenario**: A user requests a new AI-forged trip for a group to a specific destination.
- **Service**: `trip-service` (via Gateway)
- **Input**:
  ```json
  {
    "destination": "Tokyo",
    "startDate": "2026-10-12",
    "endDate": "2026-10-18",
    "budget": 3000,
    "numTravelers": 2
  }
  ```
- **Expected Output**:
  - `HTTP 200 OK`
  - A unified response containing an 8-day itinerary.
  - A `selectedHotel` from the "Tokyo" pool with a price appropriate for a $3,000 budget.
  - A `budget` breakdown where the sum of categories equals the estimated total.
  - A `perPersonSplit` that is exactly `totalBudget / 2`.

---

## 2. AI Ranking: Hotel Recommendation
**Scenario**: The Hotel Service must fetch raw hotels and have them ranked by the ML service.
- **Service**: `hotel-service`
- **Input**:
  ```json
  { "destination": "Paris", "budget": 1000 }
  ```
- **Expected Output**:
  - `HTTP 200 OK`
  - A list of hotels located in Paris.
  - The list should be ordered by a combination of rating and budget proximity (e.g., "Le Meurice" should rank lower than "Ibis Styles" for a $1,000 budget).

---

## 3. Real-Time Pivot: Hotel Replacement
**Scenario**: A user requests a cheaper hotel after the initial forge.
- **Service**: `trip-service` (`/change-hotel`)
- **Input**:
  ```json
  { "tripId": 101, "feedbackType": "CHEAPER" }
  ```
- **Expected Output**:
  - `HTTP 200 OK`
  - The `selectedHotel` must change to one with a lower nightly rate than the previous one.
  - The `budget.totalCost` and `perPersonSplit` must automatically decrease in the response.

---

## 4. Financial Accuracy: Budget Calculation
**Scenario**: Verifying the logic for dividing a max budget into categories.
- **Service**: `budget-service`
- **Input**:
  ```json
  { "maxBudget": 2000, "hotelCost": 800, "days": 4 }
  ```
- **Expected Output**:
  - `HTTP 200 OK`
  - `totalCost` should be <= $2,000.
  - Categories like `food` and `transport` should be calculated based on the number of days (e.g., if food is $50/day, it should be $200).

---

## 5. Fairness: Split Calculation
**Scenario**: Splitting a large total cost among multiple travelers.
- **Service**: `split-service`
- **Input**:
  ```json
  { "totalAmount": 4500, "numTravelers": 3 }
  ```
- **Expected Output**:
  - `HTTP 200 OK`
  - `perPersonCost` must be exactly `1500.0`.
  - The response must include the correct currency code (`USD`).

---

## 6. Resilience: ML Service Failure Fallback
**Scenario**: The ML Service is down during a forge request.
- **Pre-condition**: ML Service container is stopped.
- **Action**: Call `/api/trips/forge` for Tokyo.
- **Expected Output**:
  - `HTTP 200 OK` (System does not crash).
  - The response contains hotels sorted by an internal "Rule-Based" logic (price vs. rating) instead of AI rankings.
  - Trip Service logs show an `ERROR` or `WARN` about the ML service being unreachable.
