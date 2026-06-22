import os

pages_dir = "frontend/src/pages"

# 1. TripResult.jsx
trip_result_code = """import { useState } from 'react';
import HotelCard from '../components/HotelCard';
import ItineraryCard from '../components/ItineraryCard';
import BudgetSummary from '../components/BudgetSummary';

export default function TripResult() {
  const hotelPool = [
    { id: 1, name: "The Ritz-Carlton, Tokyo", image: "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", rating: 4.8, distance: "0.5 miles", price: 450 },
    { id: 2, name: "Shinjuku Granbell Hotel", image: "https://images.unsplash.com/photo-1542314831-c53cd4b85ca4?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", rating: 4.2, distance: "1.2 miles", price: 180 },
    { id: 3, name: "Aman Tokyo", image: "https://images.unsplash.com/photo-1582719478250-c89af14fbbee?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", rating: 4.9, distance: "0.8 miles", price: 850 }
  ];

  const [selectedHotel, setSelectedHotel] = useState(hotelPool[0]);

  const handleHotelChange = (feedback) => {
    let newHotel;
    if (feedback === 'cheaper') newHotel = [...hotelPool].sort((a, b) => a.price - b.price)[0];
    else if (feedback === 'better_rating') newHotel = [...hotelPool].sort((a, b) => b.rating - a.rating)[0];
    else if (feedback === 'closer') newHotel = [...hotelPool].sort((a, b) => parseFloat(a.distance) - parseFloat(b.distance))[0];
    
    if (newHotel && newHotel.id !== selectedHotel.id) setSelectedHotel(newHotel);
    else {
      const nextIndex = (hotelPool.findIndex(h => h.id === selectedHotel.id) + 1) % hotelPool.length;
      setSelectedHotel(hotelPool[nextIndex]);
    }
  };

  const dummyActivities = [
    { time: '09:00 AM', title: 'Tsukiji Outer Market', description: 'Explore the bustling market and enjoy fresh sushi.' },
    { time: '01:00 PM', title: 'Meiji Shrine', description: 'Visit the serene Shinto shrine in Shibuya.' },
    { time: '06:00 PM', title: 'Shibuya Crossing', description: 'Experience the world crossing.' }
  ];

  const flightsCost = 1200, foodCost = 600, activitiesCost = 450, travelers = 2, stayDurationDays = 6;
  const dynamicHotelCost = selectedHotel.price * stayDurationDays;

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-slate-200 pb-8">
        <div>
          <h1 className="text-4xl font-black text-slate-900 tracking-tight">Trip to Tokyo</h1>
          <p className="text-slate-500 mt-2 text-lg font-medium">Oct 12 - Oct 18 • {stayDurationDays} Nights • {travelers} Travelers</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-8 space-y-12">
          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
              <span className="w-2 h-8 bg-blue-600 rounded-full"></span> Recommended Stay
            </h2>
            <div className="max-w-md">
              <HotelCard hotel={selectedHotel} onChangeRequest={handleHotelChange} />
            </div>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
              <span className="w-2 h-8 bg-blue-600 rounded-full"></span> Daily Itinerary
            </h2>
            <div className="space-y-6">
              {[1, 2].map(day => (
                <ItineraryCard key={day} day={day} activities={dummyActivities} />
              ))}
            </div>
          </section>
        </div>
        
        <div className="lg:col-span-4">
          <div className="sticky top-28 space-y-6">
            <BudgetSummary 
              hotelCost={dynamicHotelCost} flightsCost={flightsCost}
              foodCost={foodCost} activitiesCost={activitiesCost} travelers={travelers}
            />
            <div className="bg-slate-900 rounded-3xl p-6 text-white shadow-xl shadow-slate-200">
              <h3 className="font-bold text-lg mb-2">Pro Tip</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                Traveling during weekdays can save you up to 20% on hotel costs in Tokyo.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
"""
with open(f"{pages_dir}/TripResult.jsx", "w") as f: f.write(trip_result_code)

# 2. Dashboard.jsx (Simplified Overview)
dashboard_code = """import { Link } from 'react-router-dom';
import { Plane, Calendar, MapPin, Plus } from 'lucide-react';

export default function Dashboard() {
  const recentTrips = [
    { id: 1, destination: "Tokyo, Japan", dates: "Oct 12 - Oct 18", image: "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?auto=format&fit=crop&w=400&q=80" },
    { id: 2, destination: "Paris, France", dates: "Dec 05 - Dec 12", image: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=400&q=80" }
  ];

  return (
    <div className="space-y-12 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-black text-slate-900 tracking-tight">Your Trips</h1>
          <p className="text-slate-500 mt-2 text-lg font-medium">Manage and explore your upcoming adventures.</p>
        </div>
        <Link to="/create-trip" className="hidden md:flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-2xl font-bold shadow-lg shadow-blue-100 hover:scale-105 transition-all">
          <Plus className="w-5 h-5" /> Plan New Trip
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
        {recentTrips.map(trip => (
          <Link key={trip.id} to={`/trip/${trip.id}`} className="group bg-white rounded-3xl overflow-hidden border border-slate-200 hover:shadow-2xl hover:shadow-slate-200 transition-all">
            <div className="h-48 overflow-hidden relative">
              <img src={trip.image} alt={trip.destination} className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700" />
              <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 to-transparent" />
              <div className="absolute bottom-4 left-4 text-white">
                <div className="flex items-center gap-2 mb-1">
                  <MapPin className="w-4 h-4 text-blue-400" />
                  <span className="font-bold">{trip.destination}</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-slate-300">
                  <Calendar className="w-3 h-3" />
                  <span>{trip.dates}</span>
                </div>
              </div>
            </div>
            <div className="p-6 flex items-center justify-between">
              <span className="text-sm font-bold text-slate-600 uppercase tracking-widest">View Itinerary</span>
              <Plane className="w-5 h-5 text-blue-600 transform group-hover:translate-x-1 transition-transform" />
            </div>
          </Link>
        ))}
        
        <Link to="/create-trip" className="flex flex-col items-center justify-center border-2 border-dashed border-slate-200 rounded-3xl p-12 hover:border-blue-400 hover:bg-blue-50/50 transition-all group">
          <div className="w-16 h-16 bg-slate-100 rounded-2xl flex items-center justify-center mb-4 group-hover:bg-blue-100 group-hover:scale-110 transition-all">
            <Plus className="w-8 h-8 text-slate-400 group-hover:text-blue-600" />
          </div>
          <span className="font-bold text-slate-500 group-hover:text-blue-600">Forge New Adventure</span>
        </Link>
      </div>
    </div>
  );
}
"""
with open(f"{pages_dir}/Dashboard.jsx", "w") as f: f.write(dashboard_code)

# 3. Update App.jsx with new route
app_code = """import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import CreateTrip from './pages/CreateTrip';
import TripResult from './pages/TripResult';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route element={<Layout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/create-trip" element={<CreateTrip />} />
          <Route path="/trip/:id" element={<TripResult />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
"""
with open("frontend/src/App.jsx", "w") as f: f.write(app_code)

print("Trip Result refactoring complete.")
