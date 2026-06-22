from __future__ import annotations

import os
import time
import logging
import hashlib
import math
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

import httpx
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ── Optional heavy deps ────────────────────────────────────────────────────────
try:
    import numpy as np
    import pandas as pd
    from sklearn.cluster import KMeans
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logging.warning("scikit-learn/numpy/pandas unavailable — heuristic mode active")

try:
    from py_eureka_client import eureka_client as py_eureka
    EUREKA_AVAILABLE = True
except ImportError:
    EUREKA_AVAILABLE = False

# ── Config ─────────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

GOOGLE_API_KEY    = os.getenv("GOOGLE_API_KEY", "")
OPENWEATHER_KEY   = os.getenv("OPENWEATHER_API_KEY", "")
EUREKA_SERVER_URL = os.getenv("EUREKA_SERVER_URL", "http://eureka-server:8761/eureka")
APP_NAME          = "ml-service"
INSTANCE_PORT     = int(os.getenv("PORT", "8000"))

# Database Connection Info
db_conn_str = "host=postgres dbname=tripforge user=tf_user password=tf_password port=5432"

# ── Simple in-memory caches ────────────────────────────────────────────────────
_places_cache: Dict[str, Any]  = {}   # key → {data, ts}
_weather_cache: Dict[str, Any] = {}
_profile_cache: Dict[str, Any] = {}   # userId → UserProfile
CACHE_TTL = 3600  # 1 hour


def _cache_get(cache: dict, key: str) -> Optional[Any]:
    entry = cache.get(key)
    if entry and time.time() - entry["ts"] < CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(cache: dict, key: str, data: Any) -> None:
    cache[key] = {"data": data, "ts": time.time()}


# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(title="TripForge ML Service", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    if EUREKA_AVAILABLE:
        try:
            await py_eureka.init_async(
                eureka_server=EUREKA_SERVER_URL,
                app_name=APP_NAME,
                instance_port=INSTANCE_PORT,
            )
            logger.info("Registered with Eureka")
        except Exception as exc:
            logger.warning(f"Eureka registration failed (non-fatal): {exc}")


# ── Models ─────────────────────────────────────────────────────────────────────

class RealismHints(BaseModel):
    restrooms: str = "Available nearby"
    cafes: List[str] = ["Local Café", "Corner Bakery"]
    safety: str = "Well-lit tourist zone. Keep personal items secure."
    break_spot: str = "Nearby park bench"


class Suggestion(BaseModel):
    id: str
    text: str
    action: str
    type: str


class Activity(BaseModel):
    name: str
    time: str
    description: str
    location: str
    category: str
    rating: float
    review_count: int
    confidence_score: float
    image: str
    gallery: List[str] = []
    reasoning: str
    attribution: str
    insight: Optional[str] = None
    facts: Dict[str, str] = {}
    travel_info: Optional[Dict[str, str]] = None
    why_now: str
    lat: float
    lng: float
    open_status: str
    suggested_duration: str
    hidden_gem_nearby: Optional[str] = None
    realism_hints: RealismHints = Field(default_factory=RealismHints)
    suggestion: Optional[Suggestion] = None
    place_id: Optional[str] = None
    google_maps_url: Optional[str] = None
    opening_hours: Optional[List[str]] = None


class DaySummary(BaseModel):
    walking_distance: str
    highlights: List[str]
    best_food_stop: str
    crowd_peak: str
    break_window: str
    golden_hour: str
    real_world_status: str = "All systems optimal"
    weather_note: Optional[str] = None


class Day(BaseModel):
    dayNumber: int
    title: str
    activities: List[Activity]
    summary: Optional[DaySummary] = None
    route_map: Optional[str] = None
    weather_icon: Optional[str] = None


class ItineraryRequest(BaseModel):
    destination: str
    days: int
    budget: float
    interests: List[str] = []
    user_pacing: Optional[str] = "moderate"
    user_id: Optional[str] = None


class ItineraryResponse(BaseModel):
    days: List[Day]
    totalEstimatedCost: float
    weather_intel: str
    sunset_time: str
    personalization_applied: bool = False
    fallback_mode: bool = False
    data_source: str = "heuristic"


class HotelRankRequest(BaseModel):
    hotels: List[Dict[str, Any]]
    preferences: Optional[Dict[str, Any]] = None
    destination: Optional[str] = None
    feedback: Optional[str] = None


class FeedbackRequest(BaseModel):
    user_id: str
    day_id: int
    score: str  # "packed" | "perfect" | "slow"
    skipped_activities: List[str] = []


class UserProfileUpdate(BaseModel):
    user_id: str
    budget_preference: Optional[str] = None   # "budget" | "moderate" | "luxury"
    pacing_preference: Optional[str] = None   # "relaxed" | "moderate" | "packed"
    interests: Optional[List[str]] = None
    hotel_preference: Optional[str] = None    # "budget" | "midrange" | "luxury"


# ── Weather Intelligence ────────────────────────────────────────────

class WeatherDay(BaseModel):
    date: str
    condition: str
    temp_c: float
    temp_f: float
    icon: str
    rain_probability: float
    sunrise: str
    sunset: str
    recommendation: str


def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c


async def _fetch_weather(destination: str, days: int, lat: float = 48.8566, lng: float = 2.3522) -> List[WeatherDay]:
    cache_key = f"weather:{destination.lower()}:{days}"
    cached = _cache_get(_weather_cache, cache_key)
    if cached:
        return cached

    try:
        url = f"http://weather-service:8087/api/weather/forecast?lat={lat}&lon={lng}&days={days}"
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                forecast_data = resp.json()
                weather_days: List[WeatherDay] = []
                for entry in forecast_data:
                    cond = entry["condition"]
                    temp_c = entry["temperature"]
                    rain_prob = entry["precipitation"]
                    rec = _weather_recommendation(cond, rain_prob / 100.0)
                    weather_days.append(WeatherDay(
                        date=entry.get("date", datetime.now().strftime("%Y-%m-%d")),
                        condition=cond,
                        temp_c=temp_c,
                        temp_f=round(temp_c * 9 / 5 + 32, 1),
                        icon=entry["icon"],
                        rain_probability=rain_prob,
                        sunrise=entry["sunrise"],
                        sunset=entry["sunset"],
                        recommendation=rec,
                    ))
                _cache_set(_weather_cache, cache_key, weather_days)
                return weather_days
    except Exception as exc:
        logger.warning(f"Weather microservice fetch failed for {destination}: {exc}")

    return _fallback_weather(days)


def _weather_recommendation(condition: str, rain_prob: float) -> str:
    cond_lower = condition.lower()
    if rain_prob > 0.3 or "rain" in cond_lower or "drizzle" in cond_lower:
        return "Rain expected — prioritize indoor activities like museums and shopping areas."
    if "clear" in cond_lower or "sunny" in cond_lower:
        return "Sunny skies — prioritize viewpoints, outdoor attractions, and nature walks."
    return "Mild conditions — mix of indoor and outdoor activities recommended."


def _fallback_weather(days: int) -> List[WeatherDay]:
    conditions = ["Clear", "Partly Cloudy", "Cloudy", "Clear", "Mild"]
    return [
        WeatherDay(
            date=(datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d"),
            condition=conditions[i % len(conditions)],
            temp_c=22.0,
            temp_f=71.6,
            icon="https://openweathermap.org/img/wn/01d@2x.png",
            rain_probability=10.0,
            sunrise="6:30 AM",
            sunset="7:45 PM",
            recommendation="Mild conditions — mix of indoor and outdoor activities recommended.",
        )
        for i in range(days)
    ]


INTEREST_CATEGORY_MAP: Dict[str, List[str]] = {
    "Culture":   ["Art & History", "Culture", "Heritage", "Gothic Architecture", "History", "Museum", "Landmark"],
    "Food":      ["Food", "Market", "Restaurant"],
    "Nature":    ["Nature", "Royal Gardens", "Beach", "Park", "Viewpoint"],
    "Adventure": ["Nature", "Outdoor Adventure", "Beach", "Park"],
    "Shopping":  ["Shopping", "City Life", "Market", "Shopping Mall"],
    "Nightlife": ["Nightlife", "City Life", "Artistic District"],
}


def _fallback_image(name: str) -> str:
    sig = hashlib.md5(name.encode()).hexdigest()[:8]
    images = [
        "1502602898657-3e91760cbb34",
        "1499856871958-5b9627545d1a",
        "1516483638261-f4dbaf036963",
        "1511739001486-6bfe10ce785f",
        "1467269204594-9661b134dd2b",
    ]
    idx = int(sig, 16) % len(images)
    return f"https://images.unsplash.com/photo-{images[idx]}?auto=format&fit=crop&w=800&q=80"


CURATED_POOLS: Dict[str, List[Dict]] = {
    "paris": [
        {"placeId": "p1", "name": "Eiffel Tower", "rating": 4.8, "reviewCount": 320000, "address": "Champ de Mars, Paris", "latitude": 48.8584, "longitude": 2.2945, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=800&q=80"], "category": "Tourist Attraction"},
        {"placeId": "p2", "name": "Louvre Museum", "rating": 4.7, "reviewCount": 250000, "address": "Rue de Rivoli, Paris", "latitude": 48.8606, "longitude": 2.3376, "openingHours": ["Open · 9:00 AM – 6:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1499856871958-5b9627545d1a?auto=format&fit=crop&w=800&q=80"], "category": "Museum"},
        {"placeId": "p3", "name": "Arc de Triomphe", "rating": 4.7, "reviewCount": 180000, "address": "Place Charles de Gaulle, Paris", "latitude": 48.8738, "longitude": 2.2950, "openingHours": ["Open · 10:00 AM – 11:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1509060464153-44667396260f?auto=format&fit=crop&w=800&q=80"], "category": "Landmark"},
        {"placeId": "p4", "name": "Montmartre", "rating": 4.7, "reviewCount": 120000, "address": "Montmartre, Paris", "latitude": 48.8867, "longitude": 2.3431, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1516483638261-f4dbaf036963?auto=format&fit=crop&w=800&q=80"], "category": "Neighborhood"},
        {"placeId": "p5", "name": "Tuileries Garden", "rating": 4.6, "reviewCount": 95000, "address": "Place de la Concorde, Paris", "latitude": 48.8635, "longitude": 2.3275, "openingHours": ["Open · 7:00 AM – 9:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1467269204594-9661b134dd2b?auto=format&fit=crop&w=800&q=80"], "category": "Park"},
        {"placeId": "p6", "name": "Sainte-Chapelle", "rating": 4.8, "reviewCount": 55000, "address": "10 Boulevard du Palais, Paris", "latitude": 48.8550, "longitude": 2.3450, "openingHours": ["Open · 9:00 AM – 5:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?auto=format&fit=crop&w=800&q=80"], "category": "Museum"}
    ],
    "default": [
        {"placeId": "d1", "name": "City Centre", "rating": 4.4, "reviewCount": 30000, "address": "Central District", "latitude": 0.0, "longitude": 0.0, "openingHours": ["Open 24 hours"], "photoUrls": [], "category": "Tourist Attraction"},
        {"placeId": "d2", "name": "Historic Old Town", "rating": 4.6, "reviewCount": 50000, "address": "Historic District", "latitude": 0.05, "longitude": -0.05, "openingHours": ["Open 24 hours"], "photoUrls": [], "category": "Tourist Attraction"},
        {"placeId": "d3", "name": "Local Food Market", "rating": 4.5, "reviewCount": 25000, "address": "Market District", "latitude": -0.05, "longitude": 0.05, "openingHours": ["Open 24 hours"], "photoUrls": [], "category": "Market"}
    ]
}


def _get_pool(destination: str, interests: List[str]) -> List[Dict]:
    key = destination.lower().strip()
    return CURATED_POOLS.get(key, CURATED_POOLS["default"])


# ── User Personalization ────────────────────────────────────────────

def _load_profile(user_id: str) -> Dict:
    return _profile_cache.get(user_id, {
        "budget_preference": "moderate",
        "pacing_preference": "moderate",
        "interests": [],
        "hotel_preference": "midrange",
        "feedback_history": [],
    })


def _save_profile(user_id: str, profile: Dict) -> None:
    _profile_cache[user_id] = profile


def _apply_personalization(request: ItineraryRequest, profile: Dict) -> ItineraryRequest:
    if profile.get("pacing_preference") and not request.user_pacing:
        request = request.model_copy(update={"user_pacing": profile["pacing_preference"]})
    if profile.get("interests") and not request.interests:
        request = request.model_copy(update={"interests": profile["interests"]})
    return request


SLOTS_MAP = {
    "relaxed": ["10:30 AM", "03:00 PM"],
    "packed":  ["08:00 AM", "11:30 AM", "02:30 PM", "06:00 PM"],
    "moderate": ["09:00 AM", "01:30 PM", "05:30 PM"],
}


def _build_itinerary(
    destination: str,
    days: int,
    budget: float,
    interests: List[str],
    pacing: str,
    weather_days: List[WeatherDay],
    places: List[Dict],
    personalization_applied: bool,
    data_source: str,
) -> ItineraryResponse:
    slots = SLOTS_MAP.get(pacing or "moderate", SLOTS_MAP["moderate"])
    
    # Calculate itinerary center coordinates
    lats = [p["latitude"] for p in places if "latitude" in p]
    lngs = [p["longitude"] for p in places if "longitude" in p]
    center_lat = sum(lats) / len(lats) if lats else 48.8566
    center_lng = sum(lngs) / len(lngs) if lngs else 2.3522

    result_days: List[Day] = []
    pool = list(places) # copy places
    total_cost = 0.0

    
    # Ensure pool has enough real places. If not, repeat them or append fallback ones
    if not pool:
        pool = CURATED_POOLS.get(destination.lower(), CURATED_POOLS["default"])

    for day_num in range(1, days + 1):
        w = weather_days[day_num - 1] if day_num - 1 < len(weather_days) else _fallback_weather(1)[0]
        
        activities: List[Activity] = []
        last_location = None
        total_dist = 0.0
        
        for slot_idx, slot_time in enumerate(slots):
            if not pool:
                break
            
            scored_candidates = []
            for p in pool:
                # 1. Rating score (max 100)
                rating_score = (float(p.get("rating", 4.0)) / 5.0) * 100.0
                
                # 2. Review score (max 100)
                reviews = int(p.get("reviewCount", p.get("reviews", 0)))
                review_score = min(math.log(reviews + 1) / math.log(10000), 1.0) * 100.0 if reviews > 0 else 50.0
                
                # 3. Distance score (max 100)
                distance_score = 100.0
                if last_location:
                    d = haversine_distance(last_location["latitude"], last_location["longitude"], p["latitude"], p["longitude"])
                    distance_score = max(0.0, 1.0 - (d / 10.0)) * 100.0
                else:
                    d = haversine_distance(center_lat, center_lng, p["latitude"], p["longitude"])
                    distance_score = max(0.0, 1.0 - (d / 15.0)) * 100.0
                
                # 4. Weather score (max 100)
                weather_score = 50.0 # base
                p_cat = p.get("category", "").lower()
                is_outdoor = any(x in p_cat for x in ["park", "garden", "beach", "nature", "viewpoint", "outdoor"])
                is_indoor = any(x in p_cat for x in ["museum", "gallery", "art", "shopping", "mall", "indoor"])
                
                rain_prob = w.rain_probability
                temp_c = w.temp_c
                cond = w.condition.lower()
                
                is_raining = rain_prob > 30.0 or "rain" in cond or "drizzle" in cond or "storm" in cond
                is_sunny = "clear" in cond or "sunny" in cond
                is_extreme_heat = temp_c >= 30.0
                
                if is_raining:
                    if is_indoor:
                        weather_score = 100.0
                    elif is_outdoor:
                        weather_score = 10.0
                elif is_sunny:
                    if is_outdoor:
                        weather_score = 100.0
                    elif is_indoor:
                        weather_score = 50.0
                
                # Afternoon extreme heat rule
                if is_extreme_heat and slot_time in ["01:30 PM", "02:30 PM", "03:00 PM"]:
                    if is_indoor:
                        weather_score = 100.0
                    elif is_outdoor:
                        weather_score = 10.0
                
                # 5. User preference score (max 100)
                preference_score = 0.0
                if interests:
                    match = False
                    for interest in interests:
                        mapped_cats = INTEREST_CATEGORY_MAP.get(interest, [interest])
                        if any(mc.lower() in p_cat or p_cat in mc.lower() for mc in mapped_cats):
                            match = True
                            break
                    if match:
                        preference_score = 100.0
                        
                # Compute total score using weights:
                # score = 0.30*rating + 0.20*review + 0.20*distance + 0.15*weather + 0.15*preference
                total_score = (
                    0.30 * rating_score +
                    0.20 * review_score +
                    0.20 * distance_score +
                    0.15 * weather_score +
                    0.15 * preference_score
                )
                scored_candidates.append((total_score, p))
            
            # Sort candidates by score descending
            scored_candidates.sort(key=lambda x: x[0], reverse=True)
            best_score, best_place = scored_candidates[0]
            
            # Remove from pool to prevent duplication
            pool.remove(best_place)
            
            # Distance travel calculation
            travel = None
            if last_location:
                d = round(haversine_distance(last_location["latitude"], last_location["longitude"], best_place["latitude"], best_place["longitude"]), 1)
                total_dist += max(d, 0.3)
                travel = {"distance": f"{d:.1f} km", "time": f"{int(d * 10 + 5)}m", "mode": "walking" if d < 2.0 else "driving"}
            
            why_selected = best_place.get("why_selected", "")
            if not why_selected:
                why_selected = f"Selected for its high rating ({best_place['rating']}) and proximity to center."
            why_selected += f" (Score: {best_score:.1f}/100)"
            
            suggestion = None
            if w.rain_probability > 30 and any(x in best_place.get("category", "").lower() for x in ["park", "beach", "nature"]):
                suggestion = Suggestion(
                    id=f"weather-{best_place['placeId']}",
                    text=f"Rain expected ({w.rain_probability:.0f}%). Indoor alternative advised.",
                    action="Reschedule",
                    type="weather"
                )

            activities.append(Activity(
                name=best_place["name"],
                time=slot_time,
                description=f"Explore {best_place['name']}, located at {best_place.get('address') or destination}.",
                location=best_place.get("address", destination),
                category=best_place.get("category", "Tourist Attraction").title(),
                rating=best_place.get("rating", 4.2),
                review_count=int(best_place.get("reviewCount", best_place.get("reviews", 50))),
                confidence_score=round(best_score, 1),
                image=best_place.get("photoUrls", [""])[0] if best_place.get("photoUrls") else _fallback_image(best_place["name"]),
                gallery=best_place.get("photoUrls", [])[1:5] if best_place.get("photoUrls") else [],
                reasoning=why_selected,
                attribution="Google Places API" if data_source == "google" else "Curated Database",
                why_now=f"Optimal slot during {w.condition.lower()} day.",
                lat=best_place["latitude"],
                lng=best_place["longitude"],
                open_status="Open Now",
                suggested_duration=best_place.get("suggested_duration", "2 Hours"),
                place_id=best_place["placeId"],
                google_maps_url=f"https://www.google.com/maps/place/?q=place_id:{best_place['placeId']}" if best_place["placeId"] else "",
                opening_hours=best_place.get("openingHours", ["Open 24 hours"]),
            ))
            last_location = best_place

        if not pool:
            pool = list(places)

        day_cost = round(budget / days * 0.85, 2)
        total_cost += day_cost

        summary = DaySummary(
            walking_distance=f"{total_dist:.1f} km",
            highlights=[a.name for a in activities],
            best_food_stop="Recommended Bistro",
            crowd_peak="1:00 PM – 3:00 PM",
            break_window="3:30 PM",
            golden_hour=w.sunset,
            real_world_status=w.recommendation,
            weather_note=f"{w.condition}, {w.temp_c}°C, rain {w.rain_probability:.0f}%",
        )

        result_days.append(Day(
            dayNumber=day_num,
            title=f"Day {day_num} – Explore {destination}",
            activities=activities,
            summary=summary,
            weather_icon=w.icon,
        ))

    overall_weather = weather_days[0].condition if weather_days else "Mild"
    sunset = weather_days[0].sunset if weather_days else "7:30 PM"

    return ItineraryResponse(
        days=result_days,
        totalEstimatedCost=round(total_cost, 2),
        weather_intel=f"{overall_weather} · {weather_days[0].temp_c if weather_days else 22}°C",
        sunset_time=sunset,
        personalization_applied=personalization_applied,
        fallback_mode=(data_source != "google"),
        data_source=data_source,
    )


# ── Hotel ranking ──────────────────────────────────────────────────────────────

async def _fetch_real_hotels(destination: str, center_lat: float, center_lng: float) -> List[Dict]:
    url = f"http://place-intelligence-service:8086/api/places/search?city={destination}&search_type=lodging"
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            resp = await client.get(url)
            if resp.status_code == 200:
                raw_hotels = resp.json()
                if raw_hotels:
                    mapped = []
                    for h in raw_hotels:
                        lat = h.get("latitude", center_lat)
                        lng = h.get("longitude", center_lng)
                        dist = haversine_distance(lat, lng, center_lat, center_lng)
                        
                        rating = h.get("rating", 4.0)
                        # Assign realistic price based on rating/placeId
                        if rating < 4.2:
                            price = 85.0 + (rating * 5.0)
                            cat = "Economic"
                        elif rating < 4.6:
                            price = 140.0 + (rating * 10.0)
                            cat = "Balanced"
                        else:
                            price = 300.0 + (rating * 40.0)
                            cat = "Luxury"
                            
                        mapped.append({
                            "id": h.get("placeId"),
                            "name": h.get("name"),
                            "rating": rating,
                            "reviews": h.get("reviewCount", 50),
                            "price": round(price, 2),
                            "address": h.get("address", ""),
                            "area": h.get("address", "").split(",")[0] if h.get("address") else "Central",
                            "distance_from_center": round(dist, 1),
                            "image": h.get("photoUrls", [""])[0] if h.get("photoUrls") else "",
                            "amenities": ["Wifi", "Breakfast", "Pool"] if cat == "Luxury" else ["Wifi", "Breakfast"] if cat == "Balanced" else ["Wifi"],
                            "recommendation_reason": f"Category: {cat} Stay. Rated {rating} stars, {round(dist, 1)} km from activities.",
                            "category": cat
                        })
                    return mapped
        except Exception as e:
            logger.error(f"Failed to fetch hotels from places service: {e}")
    return []


def _rank_hotels_heuristic(
    hotels: List[Dict],
    preferences: Optional[Dict],
    feedback: Optional[str],
) -> List[Dict]:
    pref_budget = float((preferences or {}).get("budget", 200))
    budget_pref = (preferences or {}).get("budget_tier", "midrange")

    def score(h: Dict) -> float:
        rating  = float(h.get("rating", 3.0))
        price   = float(h.get("price", 200))
        h_cat   = h.get("category", "Balanced")

        if feedback == "CHEAPER":
            price_score = max(0.0, 1.0 - price / (pref_budget * 2))
            cat_score = 1.0 if h_cat == "Economic" else 0.5 if h_cat == "Balanced" else 0.0
        elif feedback == "BETTER_RATING":
            price_score = 0.1
            cat_score = 1.0 if h_cat == "Luxury" else 0.5 if h_cat == "Balanced" else 0.0
        else:
            target = {"budget": 80, "midrange": 150, "luxury": 400}.get(budget_pref, 150)
            price_score = max(0.0, 1.0 - abs(price - target) / target)
            cat_score = 1.0 if h_cat == "Balanced" else 0.5

        amenity_bonus = 0.05 * len(h.get("amenities", []))
        return rating * 0.4 + price_score * 0.3 + cat_score * 0.2 + amenity_bonus * 0.1

    return sorted(hotels, key=score, reverse=True)


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.post("/ml/generate-itinerary", response_model=ItineraryResponse)
async def generate_itinerary(request: ItineraryRequest):
    logger.info(f"Itinerary request: {request.destination} × {request.days}d, pacing={request.user_pacing}")

    personalization_applied = False
    if request.user_id:
        profile = _load_profile(request.user_id)
        request = _apply_personalization(request, profile)
        personalization_applied = True

    # Try Google Places microservice first
    places = []
    data_source = "curated"
    try:
        url = f"http://place-intelligence-service:8086/api/places/search?city={request.destination}&search_type=attractions"
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                places = resp.json()
                if places:
                    data_source = "google"
    except Exception as e:
        logger.error(f"Failed to fetch places from place-intelligence-service: {e}")

    # Curated fallback mapping
    if not places:
        places_raw = _get_pool(request.destination, request.interests)
        places = []
        for p in places_raw:
            places.append({
                "placeId": p.get("place_id"),
                "name": p["name"],
                "rating": p.get("rating", 4.0),
                "reviewCount": p.get("reviews", 50),
                "address": p.get("vicinity", request.destination),
                "latitude": p.get("lat", 0.0),
                "longitude": p.get("lng", 0.0),
                "photoUrls": [p.get("image")] if p.get("image") else [],
                "category": p.get("cat", "Tourist Attraction"),
                "openingHours": ["Open 24 hours"],
                "suggested_duration": "2 Hours",
                "why_selected": "Curated selection."
            })

    # Fetch Weather Info
    first_lat = places[0]["latitude"] if places else 48.8566
    first_lng = places[0]["longitude"] if places else 2.3522
    weather_days = await _fetch_weather(request.destination, request.days, lat=first_lat, lng=first_lng)

    try:
        result = _build_itinerary(
            destination=request.destination,
            days=request.days,
            budget=request.budget,
            interests=request.interests,
            pacing=request.user_pacing or "moderate",
            weather_days=weather_days,
            places=places,
            personalization_applied=personalization_applied,
            data_source=data_source,
        )
        return result
    except Exception as exc:
        logger.error(f"Itinerary build failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Itinerary generation failed: {exc}")


@app.post("/ml/hotel-rank")
async def rank_hotels(request: HotelRankRequest):
    logger.info(f"Ranking hotels for destination: {request.destination}, feedback={request.feedback}")
    
    # Calculate average coordinates of attractions (center)
    center_lat, center_lng = 48.8566, 2.3522
    try:
        # Check if places exist in Postgres to find center
        import psycopg2
        from psycopg2.extras import RealDictCursor
        conn = psycopg2.connect(db_conn_str)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT latitude, longitude FROM places WHERE city = %s AND category = 'attractions'", (request.destination.lower().strip(),))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if rows:
            center_lat = sum(r["latitude"] for r in rows) / len(rows)
            center_lng = sum(r["longitude"] for r in rows) / len(rows)
    except Exception as e:
        logger.warning(f"Failed to find itinerary center from DB: {e}")
        
    real_hotels = await _fetch_real_hotels(request.destination, center_lat, center_lng)
    hotels_to_rank = real_hotels if real_hotels else request.hotels
    
    try:
        ranked = _rank_hotels_heuristic(hotels_to_rank, request.preferences, request.feedback)
        # Ensure recommendations are properly annotated
        for h in ranked:
            if not h.get("recommendation_reason"):
                h["recommendation_reason"] = f"Ideal {h.get('category', 'Balanced')} option, rated {h.get('rating')} stars."
        return {"ranked_hotels": ranked, "fallback_mode": not bool(real_hotels), "count": len(ranked)}
    except Exception as exc:
        logger.error(f"Hotel ranking failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/ml/feedback")
async def process_feedback(request: FeedbackRequest, background_tasks: BackgroundTasks):
    logger.info(f"Feedback from user {request.user_id}: Day {request.day_id} = {request.score}")

    def _update_profile():
        profile = _load_profile(request.user_id)
        feedback_history = profile.get("feedback_history", [])
        feedback_history.append({
            "day_id": request.day_id,
            "score": request.score,
            "skipped": request.skipped_activities,
            "ts": time.time(),
        })
        if request.score == "packed":
            profile["pacing_preference"] = "relaxed"
        elif request.score == "slow":
            profile["pacing_preference"] = "packed"
        else:
            profile["pacing_preference"] = "moderate"
        profile["feedback_history"] = feedback_history[-20:]
        _save_profile(request.user_id, profile)

    background_tasks.add_task(_update_profile)
    return {
        "status": "memory_updated",
        "adjustment": "Pacing adapted based on feedback",
        "new_pacing": "relaxed" if request.score == "packed" else "packed" if request.score == "slow" else "moderate",
    }


@app.put("/ml/profile")
async def update_profile(request: UserProfileUpdate):
    profile = _load_profile(request.user_id)
    if request.budget_preference:  profile["budget_preference"] = request.budget_preference
    if request.pacing_preference:  profile["pacing_preference"] = request.pacing_preference
    if request.interests:          profile["interests"]          = request.interests
    if request.hotel_preference:   profile["hotel_preference"]   = request.hotel_preference
    _save_profile(request.user_id, profile)
    return {"status": "profile_updated", "profile": profile}


@app.get("/ml/profile/{user_id}")
async def get_profile(user_id: str):
    return _load_profile(user_id)


@app.get("/ml/weather/{destination}")
async def get_weather(destination: str, days: int = 5):
    weather = await _fetch_weather(destination, days)
    return {"destination": destination, "forecast": [w.model_dump() for w in weather]}


@app.get("/health")
async def health():
    google_places = "Offline"
    google_photos = "Offline"
    openweather = "Offline"
    
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get("http://place-intelligence-service:8086/health")
            if resp.status_code == 200:
                data = resp.json()
                google_places = data.get("google_places", "Offline")
                google_photos = data.get("google_photos", "Offline")
    except Exception as e:
        logger.warning(f"Place service health check failed: {e}")
        
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get("http://weather-service:8087/health")
            if resp.status_code == 200:
                data = resp.json()
                openweather = data.get("openweather", "Offline")
    except Exception as e:
        logger.warning(f"Weather service health check failed: {e}")
        
    return {
        "status": "ok",
        "service": "ml-service",
        "version": "3.0.0",
        "ml_libraries": ML_AVAILABLE,
        "google_places": google_places,
        "google_photos": google_photos,
        "openweather": openweather,
        "eureka": EUREKA_AVAILABLE,
        "mode": "full" if (ML_AVAILABLE and google_places == "Healthy") else "heuristic_fallback",
    }


@app.get("/")
def root():
    return {"service": "TripForge ML Service", "status": "running", "docs": "/docs"}
