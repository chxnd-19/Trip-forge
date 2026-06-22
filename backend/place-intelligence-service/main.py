import os
import time
import logging
import json
import httpx
import redis
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any

# Setup Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Config Env
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
EUREKA_SERVER_URL = os.getenv("EUREKA_SERVER_URL", "http://eureka-server:8761/eureka")
REDIS_HOST = os.getenv("SPRING_REDIS_HOST", "redis")
POSTGRES_URL = os.getenv("SPRING_DATASOURCE_URL", "jdbc:postgresql://postgres:5432/tripforge")

# Parse PostgreSQL URL from JDBC to standard connection string
# example: jdbc:postgresql://postgres:5432/tripforge
db_conn_str = "host=postgres dbname=tripforge user=tf_user password=tf_password port=5432"
if "postgres:" in POSTGRES_URL:
    try:
        parts = POSTGRES_URL.replace("jdbc:", "").split("//")[1]
        host_port, dbname = parts.split("/")
        host, port = host_port.split(":")
        db_conn_str = f"host={host} port={port} dbname={dbname} user=tf_user password=tf_password"
    except Exception as e:
        logger.warning(f"Error parsing JDBC URL: {e}, using default connection string.")

# Eureka client
EUREKA_AVAILABLE = False
try:
    from py_eureka_client import eureka_client as py_eureka
    EUREKA_AVAILABLE = True
except ImportError:
    pass

app = FastAPI(title="Place Intelligence Service", version="1.0.0")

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

# Database initialization
def init_db():
    retries = 5
    conn = None
    while retries > 0:
        try:
            conn = psycopg2.connect(db_conn_str)
            cur = conn.cursor()
            
            # Create places table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS places (
                    place_id VARCHAR(255) PRIMARY KEY,
                    city VARCHAR(255),
                    name VARCHAR(255),
                    rating DOUBLE PRECISION,
                    review_count INTEGER,
                    address TEXT,
                    latitude DOUBLE PRECISION,
                    longitude DOUBLE PRECISION,
                    opening_hours TEXT,
                    photo_urls TEXT,
                    category VARCHAR(100),
                    suggested_duration VARCHAR(100) DEFAULT '2 Hours',
                    why_selected TEXT
                )
            """)
            
            # Create place_photos table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS place_photos (
                    id SERIAL PRIMARY KEY,
                    place_id VARCHAR(255) REFERENCES places(place_id) ON DELETE CASCADE,
                    photo_url TEXT,
                    is_hero BOOLEAN
                )
            """)
            
            # Create hotel_recommendations table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS hotel_recommendations (
                    id SERIAL PRIMARY KEY,
                    city VARCHAR(255),
                    name VARCHAR(255),
                    rating DOUBLE PRECISION,
                    review_count INTEGER,
                    price DOUBLE PRECISION,
                    address TEXT,
                    lat DOUBLE PRECISION,
                    lng DOUBLE PRECISION,
                    distance DOUBLE PRECISION,
                    image TEXT,
                    amenities TEXT,
                    category VARCHAR(100)
                )
            """)
            
            conn.commit()
            cur.close()
            conn.close()
            logger.info("Database tables initialized successfully.")
            break
        except Exception as e:
            logger.warning(f"Database connection failed, retrying in 5s... ({retries} left). Error: {e}")
            retries -= 1
            time.sleep(5)

@app.on_event("startup")
async def startup_event():
    # Run DB init
    init_db()
    
    # Register with Eureka
    if EUREKA_AVAILABLE:
        try:
            await py_eureka.init_async(
                eureka_server=EUREKA_SERVER_URL,
                app_name="place-intelligence-service",
                instance_port=8086,
            )
            logger.info("Registered with Eureka as place-intelligence-service")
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

def set_cached(key: str, data: Any, ttl: int = 21600): # 6 hours default
    if redis_client:
        try:
            redis_client.setex(key, ttl, json.dumps(data))
        except Exception as e:
            logger.warning(f"Redis set failed: {e}")

# Models
class PlaceResponse(BaseModel):
    placeId: str
    name: str
    rating: float
    reviewCount: int
    address: str
    latitude: float
    longitude: float
    openingHours: List[str]
    photoUrls: List[str]
    category: str
    suggested_duration: str = "2 Hours"
    why_selected: str = ""

# API Details
PLACES_GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"
PLACES_NEARBY_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
PLACES_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"
PLACES_PHOTO_URL = "https://maps.googleapis.com/maps/api/place/photo"

async def geocode_destination(city: str) -> Optional[dict]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(PLACES_GEOCODE_URL, params={"address": city, "key": GOOGLE_API_KEY})
        if resp.status_code == 200:
            data = resp.json()
            if data.get("results"):
                loc = data["results"][0]["geometry"]["location"]
                return {"lat": loc["lat"], "lng": loc["lng"]}
    return None

# Fallback Curated Places to return when API Key is missing or invalid
FALLBACK_PLACES = {
    "paris": [
        {"placeId": "p1", "name": "Eiffel Tower", "rating": 4.8, "reviewCount": 320000, "address": "Champ de Mars, 5 Avenue Anatole France, 75007 Paris", "latitude": 48.8584, "longitude": 2.2945, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=800&q=80"], "category": "Tourist Attraction"},
        {"placeId": "p2", "name": "Louvre Museum", "rating": 4.7, "reviewCount": 250000, "address": "Rue de Rivoli, 75001 Paris", "latitude": 48.8606, "longitude": 2.3376, "openingHours": ["Open · 9:00 AM – 6:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1499856871958-5b9627545d1a?auto=format&fit=crop&w=800&q=80"], "category": "Museum"},
        {"placeId": "p3", "name": "Arc de Triomphe", "rating": 4.7, "reviewCount": 180000, "address": "Place Charles de Gaulle, 75008 Paris", "latitude": 48.8738, "longitude": 2.2950, "openingHours": ["Open · 10:00 AM – 11:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1509060464153-44667396260f?auto=format&fit=crop&w=800&q=80"], "category": "Landmark"},
        {"placeId": "p4", "name": "Montmartre", "rating": 4.7, "reviewCount": 120000, "address": "Montmartre, 75018 Paris", "latitude": 48.8867, "longitude": 2.3431, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1516483638261-f4dbaf036963?auto=format&fit=crop&w=800&q=80"], "category": "Neighborhood"},
        {"placeId": "p5", "name": "Tuileries Garden", "rating": 4.6, "reviewCount": 95000, "address": "Place de la Concorde, 75001 Paris", "latitude": 48.8635, "longitude": 2.3275, "openingHours": ["Open · 7:00 AM – 9:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1467269204594-9661b134dd2b?auto=format&fit=crop&w=800&q=80"], "category": "Park"},
        {"placeId": "p6", "name": "Sainte-Chapelle", "rating": 4.8, "reviewCount": 55000, "address": "10 Boulevard du Palais, 75001 Paris", "latitude": 48.8550, "longitude": 2.3450, "openingHours": ["Open · 9:00 AM – 5:00 PM"], "photoUrls": ["https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?auto=format&fit=crop&w=800&q=80"], "category": "Museum"}
    ]
}

@app.get("/api/places/search")
async def search_places(
    city: str = Query(..., description="Destination city name"),
    search_type: str = Query("attractions", description="Type of search: attractions | lodging")
):
    city_key = city.lower().strip()
    type_key = search_type.lower().strip()
    cache_key = f"places:{city_key}:{type_key}"
    
    # 1. Check Redis
    cached = get_cached(cache_key)
    if cached:
        logger.info(f"Redis hit for places in {city} ({type_key})")
        return cached

    # 2. Check Postgres
    try:
        conn = psycopg2.connect(db_conn_str)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM places WHERE city = %s AND category = %s", (city_key, type_key))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        if rows:
            logger.info(f"Postgres hit for places in {city} ({type_key})")
            places_list = []
            for r in rows:
                photo_urls = r["photo_urls"].split(",") if r["photo_urls"] else []
                opening_hours = json.loads(r["opening_hours"]) if r["opening_hours"] else []
                places_list.append({
                    "placeId": r["place_id"],
                    "name": r["name"],
                    "rating": r["rating"],
                    "reviewCount": r["review_count"],
                    "address": r["address"],
                    "latitude": r["latitude"],
                    "longitude": r["longitude"],
                    "openingHours": opening_hours,
                    "photoUrls": photo_urls,
                    "category": r["category"],
                    "suggested_duration": r["suggested_duration"],
                    "why_selected": r["why_selected"] or ""
                })
            set_cached(cache_key, places_list)
            return places_list
    except Exception as e:
        logger.error(f"Postgres query failed: {e}")

    # 3. Fetch from Google API
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_API_KEY_HERE":
        logger.warning(f"Google API Key missing — returning fallback curated {type_key}")
        if type_key == "lodging":
            fallback_hotels = [
                {"placeId": f"h_{city_key}_1", "name": f"Grand Imperial Hotel {city.title()}", "rating": 4.8, "reviewCount": 1200, "address": f"12 Central Ave, {city.title()}", "latitude": 48.8566, "longitude": 2.3522, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80"], "category": "lodging", "suggested_duration": "1 Night", "why_selected": "Luxury selection"},
                {"placeId": f"h_{city_key}_2", "name": f"Urban Oasis Hotel {city.title()}", "rating": 4.5, "reviewCount": 850, "address": f"88 Fashion Street, {city.title()}", "latitude": 48.8600, "longitude": 2.3400, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80"], "category": "lodging", "suggested_duration": "1 Night", "why_selected": "Balanced selection"},
                {"placeId": f"h_{city_key}_3", "name": f"City Budget Inn {city.title()}", "rating": 4.1, "reviewCount": 400, "address": f"50 Station Road, {city.title()}", "latitude": 48.8500, "longitude": 2.3600, "openingHours": ["Open 24 hours"], "photoUrls": ["https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80"], "category": "lodging", "suggested_duration": "1 Night", "why_selected": "Economic selection"}
            ]
            return fallback_hotels
        else:
            fallback = FALLBACK_PLACES.get(city_key, FALLBACK_PLACES["paris"])
            return fallback

    try:
        coords = await geocode_destination(city)
        if not coords:
            raise HTTPException(status_code=404, detail="Destination coordinates not found.")
        
        lat, lng = coords["lat"], coords["lng"]
        
        # Determine types to search
        if type_key == "lodging":
            types_to_fetch = ["lodging"]
        else:
            types_to_fetch = ["tourist_attraction", "museum", "park", "restaurant", "shopping_mall"]
            
        all_places = []
        seen_ids = set()

        async with httpx.AsyncClient(timeout=12.0) as client:
            for p_type in types_to_fetch:
                params = {
                    "location": f"{lat},{lng}",
                    "radius": 15000,
                    "type": p_type,
                    "key": GOOGLE_API_KEY
                }
                resp = await client.get(PLACES_NEARBY_URL, params=params)
                if resp.status_code == 200:
                    results = resp.json().get("results", [])
                    for p in results[:10]:  # Get top 10
                        pid = p.get("place_id")
                        if not pid or pid in seen_ids:
                            continue
                        seen_ids.add(pid)
                        
                        # Generate photo URL references
                        photo_urls = []
                        if p.get("photos"):
                            for idx, photo in enumerate(p["photos"][:5]):
                                photo_ref = photo.get("photo_reference")
                                if photo_ref:
                                    photo_urls.append(f"{PLACES_PHOTO_URL}?maxwidth=800&photoreference={photo_ref}&key={GOOGLE_API_KEY}")
                        
                        # Fetch detail for opening hours & exact address
                        opening_hours = ["Open 24 hours"]
                        address = p.get("vicinity", city)
                        try:
                            detail_resp = await client.get(
                                PLACES_DETAILS_URL,
                                params={"place_id": pid, "fields": "opening_hours,formatted_address", "key": GOOGLE_API_KEY}
                            )
                            if detail_resp.status_code == 200:
                                detail_data = detail_resp.json().get("result", {})
                                address = detail_data.get("formatted_address", address)
                                if detail_data.get("opening_hours"):
                                    opening_hours = detail_data["opening_hours"].get("weekday_text", ["Open Now"])
                        except Exception as detail_err:
                            logger.warning(f"Failed to fetch details for {pid}: {detail_err}")

                        # Check if photo_urls is empty, use unsplash fallback
                        if not photo_urls:
                            photo_urls = [f"https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80&sig={pid[:8]}"]

                        place_data = {
                            "placeId": pid,
                            "name": p.get("name", "Attraction"),
                            "rating": float(p.get("rating", 4.2)),
                            "reviewCount": int(p.get("user_ratings_total", 0)),
                            "address": address,
                            "latitude": p["geometry"]["location"]["lat"],
                            "longitude": p["geometry"]["location"]["lng"],
                            "openingHours": opening_hours,
                            "photoUrls": photo_urls,
                            "category": type_key,
                            "suggested_duration": "2 Hours" if type_key != "lodging" else "1 Night",
                            "why_selected": f"Top rated {p_type.replace('_', ' ')} in {city}."
                        }
                        all_places.append(place_data)

        # Save to PostgreSQL
        try:
            conn = psycopg2.connect(db_conn_str)
            cur = conn.cursor()
            for p in all_places:
                cur.execute("""
                    INSERT INTO places (place_id, city, name, rating, review_count, address, latitude, longitude, opening_hours, photo_urls, category, suggested_duration, why_selected)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (place_id) DO UPDATE SET
                        rating = EXCLUDED.rating,
                        review_count = EXCLUDED.review_count,
                        opening_hours = EXCLUDED.opening_hours,
                        photo_urls = EXCLUDED.photo_urls;
                """, (
                    p["placeId"],
                    city_key,
                    p["name"],
                    p["rating"],
                    p["reviewCount"],
                    p["address"],
                    p["latitude"],
                    p["longitude"],
                    json.dumps(p["openingHours"]),
                    ",".join(p["photoUrls"]),
                    p["category"],
                    p["suggested_duration"],
                    p["why_selected"]
                ))
                
                # Insert photo details into place_photos
                for idx, photo_url in enumerate(p["photoUrls"]):
                    cur.execute("""
                        INSERT INTO place_photos (place_id, photo_url, is_hero)
                        VALUES (%s, %s, %s)
                        ON CONFLICT DO NOTHING;
                    """, (p["placeId"], photo_url, idx == 0))
            conn.commit()
            cur.close()
            conn.close()
            logger.info(f"Saved {len(all_places)} places to Postgres for {city} ({type_key})")
        except Exception as e:
            logger.error(f"Failed to save places to Postgres: {e}")

        # Save to Redis
        set_cached(cache_key, all_places)
        return all_places

    except Exception as e:
        logger.error(f"Failed to search places: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/places/details")
async def get_place_details(placeId: str = Query(..., description="Google Place ID")):
    cache_key = f"place_details:{placeId}"
    cached = get_cached(cache_key)
    if cached:
        return cached
        
    try:
        conn = psycopg2.connect(db_conn_str)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM places WHERE place_id = %s", (placeId,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        if row:
            opening_hours = json.loads(row["opening_hours"]) if row["opening_hours"] else []
            photo_urls = row["photo_urls"].split(",") if row["photo_urls"] else []
            details = {
                "placeId": row["place_id"],
                "name": row["name"],
                "rating": row["rating"],
                "reviewCount": row["review_count"],
                "address": row["address"],
                "latitude": row["latitude"],
                "longitude": row["longitude"],
                "openingHours": opening_hours,
                "photoUrls": photo_urls,
                "category": row["category"],
                "suggested_duration": row["suggested_duration"],
                "why_selected": row["why_selected"]
            }
            set_cached(cache_key, details)
            return details
    except Exception as e:
        logger.error(f"Postgres details lookup failed: {e}")

    # Call Google Place Details directly
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_API_KEY_HERE":
        raise HTTPException(status_code=404, detail="Place details not found in cache and Google API Key is unavailable.")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                PLACES_DETAILS_URL,
                params={"place_id": placeId, "key": GOOGLE_API_KEY}
            )
            if resp.status_code == 200:
                result = resp.json().get("result", {})
                photo_urls = []
                if result.get("photos"):
                    for photo in result["photos"][:5]:
                        photo_ref = photo.get("photo_reference")
                        if photo_ref:
                            photo_urls.append(f"{PLACES_PHOTO_URL}?maxwidth=800&photoreference={photo_ref}&key={GOOGLE_API_KEY}")
                
                opening_hours = result.get("opening_hours", {}).get("weekday_text", ["Open 24 hours"])
                details = {
                    "placeId": placeId,
                    "name": result.get("name", "Attraction"),
                    "rating": float(result.get("rating", 4.2)),
                    "reviewCount": int(result.get("user_ratings_total", 0)),
                    "address": result.get("formatted_address", ""),
                    "latitude": result["geometry"]["location"]["lat"],
                    "longitude": result["geometry"]["location"]["lng"],
                    "openingHours": opening_hours,
                    "photoUrls": photo_urls,
                    "category": "Tourist Attraction",
                    "suggested_duration": "2 Hours",
                    "why_selected": "Google verified attraction."
                }
                set_cached(cache_key, details)
                return details
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/places/photos")
async def get_place_photos(placeId: str = Query(..., description="Google Place ID")):
    cache_key = f"place_photos:{placeId}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    try:
        conn = psycopg2.connect(db_conn_str)
        cur = conn.cursor()
        cur.execute("SELECT photo_url FROM place_photos WHERE place_id = %s", (placeId,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        if rows:
            urls = [r[0] for r in rows]
            set_cached(cache_key, urls)
            return urls
    except Exception as e:
        logger.error(f"Postgres photos lookup failed: {e}")

    # Call Place Details to extract photo references
    details = await get_place_details(placeId)
    return details.get("photoUrls", [])

@app.get("/health")
async def health():
    google_places_status = "Offline"
    google_photos_status = "Offline"
    
    if GOOGLE_API_KEY and GOOGLE_API_KEY != "YOUR_API_KEY_HERE":
        try:
            # Quick Geocoding test
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.get(PLACES_GEOCODE_URL, params={"address": "Paris", "key": GOOGLE_API_KEY})
                if resp.status_code == 200:
                    google_places_status = "Healthy"
                    google_photos_status = "Healthy"
                else:
                    google_places_status = "Degraded"
                    google_photos_status = "Degraded"
        except Exception:
            google_places_status = "Degraded"
            google_photos_status = "Degraded"

    return {
        "status": "UP",
        "google_places": google_places_status,
        "google_photos": google_photos_status,
        "redis": "Healthy" if redis_client else "Offline"
    }
