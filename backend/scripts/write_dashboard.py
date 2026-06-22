content = """import { useState } from 'react';
import HotelCard from '../components/HotelCard';
import ItineraryCard from '../components/ItineraryCard';
import BudgetSummary from '../components/BudgetSummary';

export default function Dashboard() {
  const hotelPool = [
    {
      id: 1,
      name: 'The Ritz-Carlton, Tokyo',
      image: 'https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
      rating: 4.8,
      distance: '0.5 miles',
      price: 450
    },
    {
      id: 2,
      name: 'Shinjuku Granbell Hotel',
      image: 'https://images.unsplash.com/photo-1542314831-c53cd4b85ca4?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
      rating: 4.2,
      distance: '1.2 miles',
      price: 180
    },
    {
      id: 3,
      name: 'Aman Tokyo',
      image: 'https://images.unsplash.com/photo-1582719478250-c89af14fbbee?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
      rating: 4.9,
      distance: '0.8 miles',
      price: 850
    }
  ];

  const [selectedHotel, setSelectedHotel] = useState(hotelPool[0]);

  const handleHotelChange = (feedback) => {
    let newHotel;
    if (feedback === 'cheaper') {
      newHotel = [...hotelPool].sort((a, b) => a.price - b.price)[0];
    } else if (feedback === 'better_rating') {
      newHotel = [...hotelPool].sort((a, b) => b.rating - a.rating)[0];
    }
    
    if (newHotel && newHotel.id !== selectedHotel.id) {
      setSelectedHotel(newHotel);
    } else {
      const nextIndex = (hotelPool.findIndex(h => h.id === selectedHotel.id) + 1) % hotelPool.length;
      setSelectedHotel(hotelPool[nextIndex]);
    }
  };

  const dummyActivities = [
    { time: '09:00 AM', title: 'Tsukiji Outer Market', description: 'Explore the bustling market and enjoy fresh sushi.' },
    { time: '01:00 PM', title: 'Meiji Shrine', description: 'Visit the serene Shinto shrine in Shibuya.' },
    { time: '06:00 PM', title: 'Shibuya Crossing', description: 'Experience the world crossing.' }
  ];

  const flightsCost = 1200;
  const foodCost = 600;
  const activitiesCost = 450;
  const travelers = 2;
  const stayDurationDays = 6;

  const dynamicHotelCost = selectedHotel.price * stayDurationDays;

  return (
    <div className="space-y-12">
      <section>
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-4">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Your Tokyo Trip</h1>
            <p className="text-slate-500 mt-1">Oct 12 - Oct 18 • {stayDurationDays} Nights • {travelers} Travelers</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-8">
            <div>
              <h2 className="text-xl font-bold text-slate-900 mb-4">Recommended Stay</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <HotelCard 
                  hotel={selectedHotel} 
                  onChangeRequest={handleHotelChange} 
                />
              </div>
            </div>

            <div>
              <h2 className="text-xl font-bold text-slate-900 mb-6">Itinerary</h2>
              <ItineraryCard day={1} activities={dummyActivities} />
            </div>
          </div>
          
          <div className="lg:col-span-1">
             <div className="sticky top-24">
               <BudgetSummary 
                 hotelCost={dynamicHotelCost}
                 flightsCost={flightsCost}
                 foodCost={foodCost}
                 activitiesCost={activitiesCost}
                 travelers={travelers}
               />
             </div>
          </div>
        </div>
      </section>
    </div>
  );
}
"""
with open('frontend/src/pages/Dashboard.jsx', 'w', encoding='utf-8') as f:
    f.write(content)
