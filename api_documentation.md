# 📖 TripForge: API Documentation

This document provides a comprehensive catalog of the RESTful APIs across the TripForge microservices ecosystem. All business APIs are secured via the API Gateway.

---

## 🏛️ API Gateway (Port 8080)
The Gateway is the single entry point. All business services are mapped under `/api/**`.

---

## 🔑 Auth Service
**Base URL**: `/api/auth`

### 1. User Registration
- **Endpoint**: `/register`
- **Method**: `POST`
- **Request**:
  ```json
  { "username": "string", "password": "string", "email": "string" }
  ```
- **Response**:
  ```json
  { "token": "JWT_TOKEN", "message": "User registered successfully" }
  ```

### 2. User Login
- **Endpoint**: `/login`
- **Method**: `POST`
- **Request**:
  ```json
  { "username": "string", "password": "string" }
  ```
- **Response**:
  ```json
  { "token": "JWT_TOKEN", "message": "Login successful" }
  ```

---

## 🌍 Trip Service (Orchestrator)
**Base URL**: `/api/trips`

### 1. Forge New Trip
- **Endpoint**: `/forge`
- **Method**: `POST`
- **Request**:
  ```json
  {
    "destination": "string",
    "startDate": "YYYY-MM-DD",
    "endDate": "YYYY-MM-DD",
    "budget": 2500,
    "numTravelers": 2,
    "interests": ["culture", "food"]
  }
  ```
- **Response**:
  ```json
  {
    "destination": "string",
    "itinerary": { "1": ["Activity A", "Activity B"] },
    "selectedHotel": { "name": "string", "price": 450, "rating": 4.8 },
    "budget": { "totalCost": 2300, "breakdown": { "hotel": 1200, "food": 600 } },
    "perPersonSplit": 1150
  }
  ```

### 2. Pivot Hotel (AI Re-ranking)
- **Endpoint**: `/change-hotel`
- **Method**: `POST`
- **Request**:
  ```json
  { "tripId": 123, "feedbackType": "CHEAPER | BETTER_RATING | CLOSER" }
  ```
- **Response**: Unified `TripResponse` with updated hotel and recalculated financials.

---

## 🏨 Hotel Service
**Base URL**: `/api/hotels`

### 1. Recommend Hotels
- **Endpoint**: `/recommend`
- **Method**: `POST`
- **Request**:
  ```json
  { "destination": "string", "budget": 2000, "feedback": "optional_string" }
  ```
- **Response**: `List<HotelDto>` (Ranked by AI ranking engine).

---

## 🤖 ML Service (FastAPI)
**Base URL**: `/ml` (Direct access on Port 8000)

### 1. AI Hotel Ranking
- **Endpoint**: `/hotel-rank`
- **Method**: `POST`
- **Request**:
  ```json
  {
    "hotels": [{ "id": "1", "price": 450, "rating": 4.8 }],
    "preferences": { "budget": 500, "feedback": "BETTER_RATING" }
  }
  ```
- **Response**:
  ```json
  { "recommended_hotels": [{ "id": "1", "score": 0.95 }] }
  ```

---

## 💰 Budget Service
**Base URL**: `/api/budgets`

### 1. Calculate Budget Breakdown
- **Endpoint**: `/calculate`
- **Method**: `POST`
- **Request**:
  ```json
  { "maxBudget": 2500, "hotelCost": 1200, "days": 5 }
  ```
- **Response**:
  ```json
  { "totalCost": 2300, "categories": { "food": 500, "transport": 300 } }
  ```

---

## 💸 Split Service
**Base URL**: `/api/splits`

### 1. Equal Cost Split
- **Endpoint**: `/equal`
- **Method**: `POST`
- **Request**:
  ```json
  { "totalAmount": 2400, "numTravelers": 2 }
  ```
- **Response**:
  ```json
  { "perPersonCost": 1200, "currency": "USD" }
  ```

---

## ⚠️ Error Handling
All APIs return a standardized error format on failure:
```json
{
  "timestamp": "2026-04-23T10:00:00",
  "status": 401,
  "message": "Missing Authorization Header",
  "path": "/api/trips/forge"
}
```
