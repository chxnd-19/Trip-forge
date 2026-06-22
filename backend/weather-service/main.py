import os
import time
import logging
import json
import httpx
import redis
from datetime import datetime
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any

# Setup Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Config Env
OPENWEATHER_KEY = os.getenv("OPENWEATHER_API_KEY", "")
EUREKA_SERVER_URL = os.getenv("EUREKA_SERVER_URL", "http://eureka-server:8761/eureka")
REDIS_HOST = os.getenv("SPRING_REDIS_HOST", "redis")

# Eureka client
EUREKA_AVAILABLE = False
try:
    from py_eureka_client import eureka_client as py_eureka
    EUREKA_AVAILABLE = True
except ImportError:
    pass

app = FastAPI(title="Weather Intelligence Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis Client Setup
redis_client = None
try:
    redis_client = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)
    logger.info("Connected to Redis successfully.")
except Exception as e:
    logger.error(f"Failed to connect to Redis: {e}")

@app.on_event("startup")
async def startup_event():
    # Register with Eureka
    if EUREKA_AVAILABLE:
        try:
            await py_eureka.init_async(
                eureka_server=EUREKA_SERVER_URL,
                app_name="weather-service",
                instance_port=8087,
            )
            logger.info("Registered with Eureka as weather-service")
        except Exception as e:
            logger.warning(f"Eureka registration failed: {e}")

# Helper for Redis Cache
def get_cached(key: str):
    if redis_client:
        try:
            val = redis_client.get(key)
            if val:
                return json.loads(val)
        except Exception as e:
            logger.warning(f"Redis get failed: {e}")
    return None

def set_cached(key: str, data: Any, ttl: int = 3600): # 1 hour TTL
    if redis_client:
        try:
            redis_client.setex(key, ttl, json.dumps(data))
        except Exception as e:
            logger.warning(f"Redis set failed: {e}")

# Models
class WeatherInfo(BaseModel):
    temperature: float
    humidity: int
    precipitation: float  # rain probability (0.0 to 100.0)
    sunrise: str
    sunset: str
    condition: str
    icon: str
    date: Optional[str] = None

WEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
WEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

@app.get("/api/weather/current", response_model=WeatherInfo)
async def get_current_weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude")
):
    cache_key = f"weather:current:{lat}:{lon}"
    cached = get_cached(cache_key)
    if cached:
        logger.info(f"Redis hit for current weather at {lat},{lon}")
        return cached

    # Check key
    if not OPENWEATHER_KEY or OPENWEATHER_KEY == "YOUR_API_KEY_HERE":
        logger.warning("OpenWeather Key missing — returning fallback current weather")
        fallback = {
            "temperature": 22.5,
            "humidity": 60,
            "precipitation": 10.0,
            "sunrise": "06:30 AM",
            "sunset": "08:15 PM",
            "condition": "Clear",
            "icon": "https://openweathermap.org/img/wn/01d@2x.png"
        }
        return fallback

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                WEATHER_CURRENT_URL,
                params={"lat": lat, "lon": lon, "appid": OPENWEATHER_KEY, "units": "metric"}
            )
            if resp.status_code == 200:
                data = resp.json()
                sunrise_ts = data.get("sys", {}).get("sunrise", 0)
                sunset_ts = data.get("sys", {}).get("sunset", 0)
                sunrise_str = datetime.fromtimestamp(sunrise_ts).strftime("%I:%M %p") if sunrise_ts else "06:30 AM"
                sunset_str = datetime.fromtimestamp(sunset_ts).strftime("%I:%M %p") if sunset_ts else "08:15 PM"
                
                # Get rain or snow if available, or 0.0
                rain_prob = 0.0
                if "rain" in data:
                    rain_prob = data["rain"].get("1h", 0.0) or data["rain"].get("3h", 0.0)
                
                weather_info = {
                    "temperature": round(data["main"]["temp"], 1),
                    "humidity": data["main"]["humidity"],
                    "precipitation": round(rain_prob, 1),
                    "sunrise": sunrise_str,
                    "sunset": sunset_str,
                    "condition": data["weather"][0]["main"],
                    "icon": f"https://openweathermap.org/img/wn/{data['weather'][0]['icon']}@2x.png"
                }
                set_cached(cache_key, weather_info)
                return weather_info
            else:
                logger.error(f"OpenWeather current failed with status {resp.status_code}")
                raise HTTPException(status_code=resp.status_code, detail="Failed to fetch current weather.")
    except Exception as e:
        logger.error(f"Weather error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/weather/forecast", response_model=List[WeatherInfo])
async def get_weather_forecast(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    days: int = Query(5, description="Number of days")
):
    cache_key = f"weather:forecast:{lat}:{lon}:{days}"
    cached = get_cached(cache_key)
    if cached:
        logger.info(f"Redis hit for forecast at {lat},{lon}")
        return cached

    # Check key
    if not OPENWEATHER_KEY or OPENWEATHER_KEY == "YOUR_API_KEY_HERE":
        logger.warning("OpenWeather Key missing — returning fallback weather forecast")
        fallback_list = []
        for i in range(days):
            date_str = (datetime.now().timestamp() + i * 86400)
            fallback_list.append({
                "temperature": 20.0 + (i % 3),
                "humidity": 55 + (i * 2) % 20,
                "precipitation": 15.0 if i % 4 == 0 else 5.0,
                "sunrise": "06:30 AM",
                "sunset": "08:15 PM",
                "condition": "Partly Cloudy" if i % 2 == 0 else "Clear",
                "icon": "https://openweathermap.org/img/wn/02d@2x.png",
                "date": datetime.fromtimestamp(date_str).strftime("%Y-%m-%d")
            })
        return fallback_list

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            # Current weather for sunrise/sunset
            current_resp = await client.get(
                WEATHER_CURRENT_URL,
                params={"lat": lat, "lon": lon, "appid": OPENWEATHER_KEY, "units": "metric"}
            )
            sunrise_str = "06:30 AM"
            sunset_str = "08:15 PM"
            if current_resp.status_code == 200:
                c_data = current_resp.json()
                sunrise_ts = c_data.get("sys", {}).get("sunrise", 0)
                sunset_ts = c_data.get("sys", {}).get("sunset", 0)
                sunrise_str = datetime.fromtimestamp(sunrise_ts).strftime("%I:%M %p") if sunrise_ts else "06:30 AM"
                sunset_str = datetime.fromtimestamp(sunset_ts).strftime("%I:%M %p") if sunset_ts else "08:15 PM"

            # Forecast weather
            resp = await client.get(
                WEATHER_FORECAST_URL,
                params={"lat": lat, "lon": lon, "appid": OPENWEATHER_KEY, "units": "metric", "cnt": min(days * 8, 40)}
            )
            if resp.status_code == 200:
                data = resp.json()
                forecast_list = []
                seen_dates = set()
                
                for entry in data.get("list", []):
                    dt = datetime.fromtimestamp(entry["dt"])
                    date_str = dt.strftime("%Y-%m-%d")
                    if date_str in seen_dates:
                        continue
                    seen_dates.add(date_str)
                    
                    if len(forecast_list) >= days:
                        break
                    
                    rain_prob = entry.get("pop", 0.0) * 100.0  # openweather returns 0 to 1 for pop
                    
                    forecast_list.append({
                        "temperature": round(entry["main"]["temp"], 1),
                        "humidity": entry["main"]["humidity"],
                        "precipitation": round(rain_prob, 1),
                        "sunrise": sunrise_str,
                        "sunset": sunset_str,
                        "condition": entry["weather"][0]["main"],
                        "icon": f"https://openweathermap.org/img/wn/{entry['weather'][0]['icon']}@2x.png",
                        "date": date_str
                    })
                
                set_cached(cache_key, forecast_list)
                return forecast_list
            else:
                logger.error(f"OpenWeather forecast failed with status {resp.status_code}")
                raise HTTPException(status_code=resp.status_code, detail="Failed to fetch weather forecast.")
    except Exception as e:
        logger.error(f"Weather forecast error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    openweather_status = "Offline"
    if OPENWEATHER_KEY and OPENWEATHER_KEY != "YOUR_API_KEY_HERE":
        try:
            # Test weather call (coordinates for Paris)
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.get(WEATHER_CURRENT_URL, params={"lat": 48.8566, "lon": 2.3522, "appid": OPENWEATHER_KEY})
                if resp.status_code == 200:
                    openweather_status = "Healthy"
                else:
                    openweather_status = "Degraded"
        except Exception:
            openweather_status = "Degraded"
            
    return {
        "status": "UP",
        "openweather": openweather_status,
        "redis": "Healthy" if redis_client else "Offline"
    }
