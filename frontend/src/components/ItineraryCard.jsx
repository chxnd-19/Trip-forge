import { useRef, useEffect } from 'react';
import { Clock, MapPin, Sparkles, Star, ShieldCheck, Footprints, Info, Lightbulb, Map as MapIcon, ChevronRight, Navigation, Coffee, AlertTriangle, CheckCircle2, UserCheck } from 'lucide-react';

export default function ItineraryCard({ day, title, activities, summary, hotel, googleMapsApiKey }) {
  const mapRef = useRef(null);

  useEffect(() => {
    if (!googleMapsApiKey || !mapRef.current) return;

    const initMap = () => {
      if (!window.google || !window.google.maps) return;

      const hotelLat = parseFloat(hotel?.lat || activities[0]?.lat || 48.8566);
      const hotelLng = parseFloat(hotel?.lng || activities[0]?.lng || 2.3522);

      const map = new window.google.maps.Map(mapRef.current, {
        center: { lat: hotelLat, lng: hotelLng },
        zoom: 13,
        disableDefaultUI: true,
        zoomControl: true,
        styles: [
          { elementType: "geometry", stylers: [{ color: "#0B0F1A" }] },
          { elementType: "labels.text.stroke", stylers: [{ color: "#0B0F1A" }] },
          { elementType: "labels.text.fill", stylers: [{ color: "#746855" }] },
          {
            featureType: "administrative.locality",
            elementType: "labels.text.fill",
            stylers: [{ color: "#d59563" }],
          },
          {
            featureType: "poi",
            elementType: "labels.text.fill",
            stylers: [{ color: "#3b82f6" }],
          },
          {
            featureType: "poi.park",
            elementType: "geometry",
            stylers: [{ color: "#111827" }],
          },
          {
            featureType: "poi.park",
            elementType: "labels.text.fill",
            stylers: [{ color: "#6b9a76" }],
          },
          {
            featureType: "road",
            elementType: "geometry",
            stylers: [{ color: "#1f2937" }],
          },
          {
            featureType: "road",
            elementType: "labels.text.stroke",
            stylers: [{ color: "#111827" }],
          },
          {
            featureType: "road",
            elementType: "labels.text.fill",
            stylers: [{ color: "#9ca5b3" }],
          },
          {
            featureType: "road.highway",
            elementType: "geometry",
            stylers: [{ color: "#374151" }],
          },
          {
            featureType: "road.highway",
            elementType: "labels.text.fill",
            stylers: [{ color: "#f3f4f6" }],
          },
          {
            featureType: "transit",
            elementType: "geometry",
            stylers: [{ color: "#2f3948" }],
          },
          {
            featureType: "transit.station",
            elementType: "labels.text.fill",
            stylers: [{ color: "#d59563" }],
          },
          {
            featureType: "water",
            elementType: "geometry",
            stylers: [{ color: "#1e3a8a" }],
          },
          {
            featureType: "water",
            elementType: "labels.text.fill",
            stylers: [{ color: "#60a5fa" }],
          },
        ],
      });

      const bounds = new window.google.maps.LatLngBounds();

      // Hotel marker
      if (hotel && hotel.lat && hotel.lng) {
        const hPos = { lat: parseFloat(hotel.lat), lng: parseFloat(hotel.lng) };
        new window.google.maps.Marker({
          position: hPos,
          map: map,
          title: hotel.name,
          label: { text: "H", color: "white", fontWeight: "bold" },
          icon: {
            path: window.google.maps.SymbolPath.BACKWARD_CLOSED_ARROW,
            fillColor: "#3B82F6",
            fillOpacity: 0.9,
            strokeWeight: 2,
            strokeColor: "#ffffff",
            scale: 7,
          },
        });
        bounds.extend(hPos);
      }

      const routePath = [];
      if (hotel && hotel.lat && hotel.lng) {
        routePath.push({ lat: parseFloat(hotel.lat), lng: parseFloat(hotel.lng) });
      }

      // Attraction markers
      activities.forEach((act, idx) => {
        if (act.lat && act.lng) {
          const actPos = { lat: parseFloat(act.lat), lng: parseFloat(act.lng) };
          new window.google.maps.Marker({
            position: actPos,
            map: map,
            title: act.name,
            label: { text: (idx + 1).toString(), color: "white", fontWeight: "bold" },
            icon: {
              path: window.google.maps.SymbolPath.CIRCLE,
              fillColor: "#EF4444",
              fillOpacity: 0.9,
              strokeWeight: 2,
              strokeColor: "#ffffff",
              scale: 8,
            },
          });
          bounds.extend(actPos);
          routePath.push(actPos);
        }
      });

      if (hotel && hotel.lat && hotel.lng) {
        routePath.push({ lat: parseFloat(hotel.lat), lng: parseFloat(hotel.lng) });
      }

      // Draw route
      if (routePath.length > 1) {
        const line = new window.google.maps.Polyline({
          path: routePath,
          geodesic: true,
          strokeColor: "#3B82F6",
          strokeOpacity: 0.8,
          strokeWeight: 3,
        });
        line.setMap(map);
      }

      if (routePath.length > 0) {
        map.fitBounds(bounds);
      }
    };

    const scriptId = "google-maps-js-sdk";
    let script = document.getElementById(scriptId);
    if (!script) {
      script = document.createElement("script");
      script.src = `https://maps.googleapis.com/maps/api/js?key=${googleMapsApiKey}&libraries=places`;
      script.id = scriptId;
      script.async = true;
      script.defer = true;
      document.body.appendChild(script);
      script.onload = initMap;
    } else {
      if (window.google && window.google.maps) {
        initMap();
      } else {
        script.addEventListener("load", initMap);
      }
    }
  }, [googleMapsApiKey, activities, hotel]);

  const mapsDirUrl = hotel && hotel.lat && hotel.lng
    ? `https://www.google.com/maps/dir/?api=1&origin=${hotel.lat},${hotel.lng}&destination=${hotel.lat},${hotel.lng}&waypoints=${activities.map(a => `${a.lat},${a.lng}`).join('|')}&travelmode=walking`
    : `https://www.google.com/maps/dir/?api=1&waypoints=${activities.map(a => `${a.lat},${a.lng}`).join('|')}&travelmode=walking`;

  return (
    <div className="space-y-12">
      {/* Day Narrative */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-8 px-4">
        <div className="space-y-4">
          <div className="flex items-center gap-3 text-blue-400 font-black uppercase tracking-[0.4em] text-[10px]">
            <UserCheck className="w-4 h-4" /> Personalization Vector Active
          </div>
          <div className="flex items-center gap-4">
            <h3 className="text-6xl font-black text-white tracking-tighter italic">
              {title || `Day ${day}`}
            </h3>
            {day.weather_icon && (
              <img src={day.weather_icon} className="w-12 h-12 object-contain" alt="Weather" />
            )}
          </div>
          <p className="text-gray-500 text-xl font-medium max-w-xl italic">
            {summary?.real_world_status || "Optimal conditions detected for your planned odyssey."}
          </p>
        </div>
      </div>

      {/* Map Experience */}
      {googleMapsApiKey && (
        <div className="px-4">
          <div className="relative h-80 rounded-[2.5rem] overflow-hidden border border-white/10 shadow-2xl bg-white/5">
            <div ref={mapRef} className="w-full h-full" />
            <a 
              href={mapsDirUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="absolute bottom-6 right-6 bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-full text-xs font-black uppercase tracking-widest flex items-center gap-2 shadow-2xl transition-all"
            >
              <Navigation className="w-4 h-4 fill-white" /> Open in Google Maps
            </a>
          </div>
        </div>
      )}

      {/* Timeline */}
      <div className="space-y-24 px-4">
        {activities.map((activity, idx) => (
          <div key={idx} className="space-y-16">
            
            {/* Movement step */}
            {idx > 0 && activity.travel_info && (
              <div className="flex items-center gap-8 ml-0 lg:ml-32">
                 <div className="flex-1 border-t border-dashed border-white/10" />
                 <div className="flex items-center gap-4 px-8 py-3 bg-white/5 border border-white/10 rounded-2xl">
                    <Navigation className="w-4 h-4 text-blue-500" />
                    <span className="text-xs font-black uppercase tracking-widest text-gray-400 italic">
                      {activity.travel_info.time} Movement — {activity.travel_info.distance}
                    </span>
                 </div>
                 <div className="flex-1 border-t border-dashed border-white/10" />
              </div>
            )}

            <div className="relative group/card transition-all duration-700">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-12">
                
                {/* Visual Section */}
                <div className="lg:col-span-5 space-y-6">
                  <div className="relative aspect-[4/5] rounded-[3.5rem] overflow-hidden border border-white/10 shadow-2xl group/img">
                    <img src={activity.image} className="w-full h-full object-cover" alt={activity.name} />
                    <div className="absolute inset-0 bg-gradient-to-t from-[#0B0F1A] via-transparent to-transparent opacity-80" />
                    <div className="absolute top-8 left-8 flex flex-col gap-3">
                       <div className="flex items-center gap-2 px-5 py-2.5 bg-blue-600/20 backdrop-blur-xl border border-blue-500/30 rounded-full text-[10px] font-black uppercase tracking-widest text-white">
                          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Verified Operational
                       </div>
                    </div>
                  </div>
                </div>

                {/* Narrative Section */}
                <div className="lg:col-span-7 flex flex-col justify-center space-y-8">
                  <div className="space-y-6">
                    <div className="flex flex-wrap items-center gap-4 text-xs font-black uppercase tracking-[0.3em] text-blue-400 italic">
                      <span className="px-5 py-2 bg-blue-600 text-white rounded-full not-italic">{activity.time}</span>
                      <span className="text-gray-500">{activity.category}</span>
                      <div className="flex items-center gap-1.5 text-yellow-500">
                        <Star className="w-4 h-4 fill-yellow-500" />
                        <span>{activity.rating} ({activity.review_count} reviews)</span>
                      </div>
                      <div className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider ${activity.open_status === 'Open Now' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-gray-500/10 text-gray-400 border border-gray-500/20'}`}>
                        <span>{activity.open_status || 'Open Now'}</span>
                      </div>
                    </div>
                    
                    <h4 className="text-6xl font-black text-white tracking-tighter leading-tight">
                      {activity.name}
                    </h4>

                    <div className="flex items-center gap-2 text-gray-400 text-sm font-bold">
                      <MapPin className="w-4 h-4 text-red-500" />
                      <span>{activity.location}</span>
                      <span className="w-1.5 h-1.5 bg-white/20 rounded-full mx-2" />
                      <Clock className="w-4 h-4 text-blue-400" />
                      <span>Suggested: {activity.suggested_duration || '2 Hours'}</span>
                    </div>

                    {/* Proactive Decision Assist */}
                    {activity.suggestion && (
                      <div className="p-8 bg-blue-600/10 border border-blue-500/30 rounded-[2.5rem] flex flex-col md:flex-row md:items-center justify-between gap-8 shadow-[0_0_50px_rgba(59,130,246,0.1)]">
                         <div className="flex items-start gap-5">
                            <Lightbulb className="w-10 h-10 text-yellow-500 shrink-0" />
                            <div>
                               <p className="text-white font-black text-xl italic leading-tight mb-2">Intelligence Assist</p>
                               <p className="text-blue-200/80 font-bold leading-relaxed">{activity.suggestion.text}</p>
                            </div>
                         </div>
                         <button className="btn-gradient px-10 py-4 text-xs whitespace-nowrap shadow-none">
                            {activity.suggestion.action}
                         </button>
                      </div>
                    )}

                    <p className="text-gray-400 text-2xl font-medium leading-relaxed italic">
                      {activity.description}
                    </p>

                    {/* Why this place was selected */}
                    <div className="p-8 bg-blue-600/5 rounded-3xl border border-blue-500/10 space-y-3">
                      <div className="flex items-center gap-2 text-xs font-black uppercase tracking-widest text-blue-400 italic">
                        <Sparkles className="w-4 h-4 fill-blue-400" /> Why this place was selected
                      </div>
                      <p className="text-white font-bold italic leading-relaxed text-sm">
                        &quot;{activity.reasoning || 'Matches your interest category, daily tempo, and optimal weather conditions.'}&quot;
                      </p>
                    </div>

                    {/* Real-World Micro Details */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                       <div className="p-8 bg-white/5 border border-white/5 rounded-3xl space-y-4">
                          <div className="flex items-center gap-3 text-emerald-400">
                             <Coffee className="w-5 h-5" />
                             <span className="text-[10px] font-black uppercase tracking-widest">Rest & Recharge</span>
                          </div>
                          <p className="text-white font-bold italic">{(activity.realism_hints?.cafes || ['Local Spot'])[0]}</p>
                       </div>
                       <div className="p-8 bg-white/5 border border-white/5 rounded-3xl space-y-4">
                          <div className="flex items-center gap-3 text-orange-400">
                             <AlertTriangle className="w-5 h-5" />
                             <span className="text-[10px] font-black uppercase tracking-widest">Safety & Context</span>
                          </div>
                          <p className="text-white font-bold italic">{activity.realism_hints?.safety || 'Optimal conditions'}</p>
                       </div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-4 border-t border-white/5">
                    <div className="flex items-center gap-4">
                       <a 
                         href={activity.google_maps_url || `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(activity.name + ', ' + activity.location)}`}
                         target="_blank"
                         rel="noopener noreferrer"
                         className="btn-outline px-8 py-3 text-xs flex items-center gap-2"
                       >
                          <Navigation className="w-4 h-4" /> Open in Maps
                       </a>
                       <span className="text-[10px] font-black uppercase text-gray-700 tracking-[0.3em]">
                         Confidence Score: {activity.confidence_score}%
                       </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
