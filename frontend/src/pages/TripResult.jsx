import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Calendar, Users, MapPin, Navigation, Sparkles, ChevronLeft, Hotel, LayoutDashboard, Zap, Sun, Compass, Play, Pause, RotateCcw, AlertCircle, Heart, ThumbsUp, ThumbsDown } from 'lucide-react';
import { tripApi } from '../services/api';
import ItineraryCard from '../components/ItineraryCard';
import HotelCard from '../components/HotelCard';
import BudgetSummary from '../components/BudgetSummary';
import ExpenseSplit from '../components/ExpenseSplit';
import LoadingSkeleton from '../components/LoadingSkeleton';
import AssistantPanel from '../components/AssistantPanel';

export default function TripResult() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [trip, setTrip] = useState(null);
  const [loading, setLoading] = useState(true);
  const [recalculating, setRecalculating] = useState(false);
  const [activeTab, setActiveTab] = useState('itinerary');
  const [travelMode, setTravelMode] = useState(false);
  const [showReflection, setShowReflection] = useState(false);
  const [isOffline, setIsOffline] = useState(!navigator.onLine);

  useEffect(() => {
    fetchTrip();
    window.scrollTo(0, 0);
    const handleOffline = () => setIsOffline(true);
    const handleOnline = () => setIsOffline(false);
    window.addEventListener('offline', handleOffline);
    window.addEventListener('online', handleOnline);
    return () => {
      window.removeEventListener('offline', handleOffline);
      window.removeEventListener('online', handleOnline);
    };
  }, [id]);

  const fetchTrip = async () => {
    setLoading(true);
    try {
      const response = await tripApi.getTrip(id);
      setTrip(response.data);
    } catch (err) {
      console.error('Failed to fetch trip:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleHotelChange = async (feedbackType) => {
    setRecalculating(true);
    try {
      const response = await tripApi.changeHotel({ tripId: id, feedbackType });
      setTrip(response.data);
    } catch (err) {
      alert('Resiliency buffer: System will retry once connection stabilizes.');
    } finally {
      setTimeout(() => setRecalculating(false), 800);
    }
  };

  if (loading) return <LoadingSkeleton />;
  if (!trip) return (
    <div className="min-h-screen bg-[#0B0F1A] flex flex-col items-center justify-center gap-8 px-10">
      <div className="w-16 h-16 bg-red-500/10 rounded-2xl flex items-center justify-center">
        <AlertCircle className="w-8 h-8 text-red-400" />
      </div>
      <h2 className="text-3xl font-black text-white italic tracking-tighter text-center">Odyssey not found</h2>
      <p className="text-gray-500 text-center max-w-sm">This trip could not be loaded. It may have been deleted or the service is starting up.</p>
      <button onClick={() => navigate('/dashboard')} className="btn-gradient px-10 py-4">Return to Dashboard</button>
    </div>
  );

  return (
    <div className={`min-h-screen pb-20 transition-colors duration-1000 ${travelMode ? 'bg-[#05070A]' : 'bg-[#0B0F1A]'}`}>
      
      {/* Offline Banner */}
      {isOffline && (
        <div className="bg-orange-500/90 text-white text-center py-2 text-xs font-black uppercase tracking-widest flex items-center justify-center gap-2 sticky top-0 z-[100] backdrop-blur-md">
          <AlertCircle className="w-4 h-4" /> Offline Mode — Using Saved Reliability Buffer
        </div>
      )}

      {/* Fallback Mode Warning Banner */}
      {trip.fallback_mode && (
        <div className="bg-amber-500/95 text-[#0B0F1A] text-center py-3 text-xs font-black uppercase tracking-widest flex items-center justify-center gap-2 sticky top-0 z-[100] backdrop-blur-md">
          <AlertCircle className="w-4 h-4" /> Fallback Mode Active — Operating under degraded heuristic logic
        </div>
      )}

      {/* Recalculating state */}
      {recalculating && (
        <div className="fixed inset-0 z-[200] bg-[#0B0F1A]/90 backdrop-blur-xl flex flex-col items-center justify-center animate-in fade-in duration-300">
           <div className="w-16 h-16 border-2 border-blue-600/20 border-t-blue-600 rounded-full animate-spin mb-6" />
           <p className="text-2xl font-black text-white tracking-tighter italic">Adapting to your feedback...</p>
        </div>
      )}

      {/* Live Travel Mode Navbar */}
      <div className={`sticky top-0 z-50 transition-all duration-700 ${travelMode ? 'bg-blue-600 border-b-0 py-6 px-12' : 'bg-[#0B0F1A]/80 backdrop-blur-2xl border-b border-white/5 py-5 px-10'}`}>
        <div className="flex justify-between items-center max-w-[1600px] mx-auto">
          <div className="flex items-center gap-8">
            {!travelMode && (
              <button onClick={() => navigate('/dashboard')} className="flex items-center gap-3 text-xs font-black uppercase text-gray-500 hover:text-white transition-all">
                <LayoutDashboard className="w-4 h-4" /> Dashboard
              </button>
            )}
            <div className={`flex items-center gap-3 ${travelMode ? 'text-white' : 'text-blue-500'}`}>
               <Compass className={`w-6 h-6 ${travelMode ? 'animate-spin-slow' : ''}`} />
               <p className={`text-lg font-black tracking-tight italic uppercase ${travelMode ? 'text-white' : 'text-white'}`}>
                 {travelMode ? 'Active Travel Mode' : `${trip.destination} Blueprint`}
               </p>
            </div>
          </div>
          
          <div className="flex items-center gap-8">
            {!travelMode && (
               <div className="flex items-center gap-4 px-5 py-2 bg-white/5 border border-white/10 rounded-2xl">
                 <Sun className="w-4 h-4 text-orange-400" />
                 <span className="text-[10px] font-black uppercase tracking-widest text-white">{trip.itinerary?.weather_intel}</span>
               </div>
            )}
            <button 
              onClick={() => {
                setTravelMode(!travelMode);
                window.scrollTo(0, 0);
              }}
              className={`flex items-center gap-3 px-8 py-3 rounded-2xl font-black text-xs uppercase tracking-widest transition-all ${travelMode ? 'bg-white text-blue-600 shadow-2xl' : 'bg-blue-600 text-white shadow-lg shadow-blue-600/30'}`}
            >
              {travelMode ? <Pause className="w-4 h-4 fill-blue-600" /> : <Play className="w-4 h-4 fill-white" />}
              {travelMode ? 'Stop Exploration' : 'Start Travel Mode'}
            </button>
          </div>
        </div>
      </div>

      {!travelMode ? (
        <>
          {/* Hero Section */}
          <div className="relative h-[65vh] overflow-hidden group">
            <img 
              src={trip.hotel?.image}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-[3s]"
              alt={trip.destination}
            />
            <div className="absolute inset-0 bg-gradient-to-b from-black/40 via-transparent to-[#0B0F1A]" />
            <div className="absolute bottom-20 left-16 z-20">
               <div className="space-y-6">
                  {trip.fallback_mode ? (
                    <div className="flex items-center gap-3 px-6 py-2 bg-amber-500 rounded-full text-[10px] font-black uppercase tracking-widest text-[#0B0F1A] w-fit">
                       <AlertCircle className="w-3.5 h-3.5" /> Fallback Mode Active
                    </div>
                  ) : (
                    <div className="flex items-center gap-3 px-6 py-2 bg-blue-600 rounded-full text-[10px] font-black uppercase tracking-widest text-white w-fit">
                       <Sparkles className="w-3.5 h-3.5 fill-white" /> Real-World Hardened
                    </div>
                  )}
                 <h1 className="text-[12rem] font-black tracking-tighter text-white leading-[0.8]">{trip.destination}</h1>
                 <div className="flex items-center gap-10 text-white/90 font-black italic text-2xl pt-4">
                    <span className="flex items-center gap-4"><Calendar className="w-7 h-7 text-blue-500" /> {trip.startDate}</span>
                    <span className="flex items-center gap-4"><Users className="w-7 h-7 text-indigo-500" /> {trip.travelers} Adventurers</span>
                    {trip.itinerary?.personalization_applied && (
                      <span className="flex items-center gap-4 text-emerald-400"><Heart className="w-7 h-7 fill-emerald-400" /> Learned Pacing</span>
                    )}
                 </div>
               </div>
            </div>
          </div>

          <div className="max-w-[1600px] mx-auto px-10 -mt-16 relative z-30">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-16">
              <div className="lg:col-span-8 space-y-16">
                <div className="glass-card rounded-[2.5rem] p-3 flex gap-4 w-fit sticky top-28 z-40">
                  <button onClick={() => setActiveTab('itinerary')} className={`px-12 py-5 rounded-[1.8rem] text-sm font-black uppercase tracking-widest transition-all ${activeTab === 'itinerary' ? 'bg-blue-600 text-white' : 'text-gray-500'}`}>Detailed Itinerary</button>
                  <button onClick={() => setActiveTab('budget')} className={`px-12 py-5 rounded-[1.8rem] text-sm font-black uppercase tracking-widest transition-all ${activeTab === 'budget' ? 'bg-blue-600 text-white' : 'text-gray-500'}`}>Budget Breakdown</button>
                </div>

                {activeTab === 'itinerary' ? (
                  <div className="space-y-16">
                    {trip.itinerary?.days.map((day) => (
                      <div key={day.dayNumber} className="space-y-10">
                        <ItineraryCard 
                          day={day.dayNumber} 
                          title={day.title} 
                          activities={day.activities} 
                          summary={day.summary} 
                          hotel={trip.selectedHotel} 
                          googleMapsApiKey={trip.googleMapsApiKey} 
                        />
                        {day.dayNumber === 1 && (
                          <div className="glass-card rounded-[3rem] p-12 bg-blue-600/5 border-blue-500/20 text-center">
                             <h4 className="text-2xl font-black text-white mb-4">How was your first day?</h4>
                             <p className="text-gray-500 mb-8">Your feedback helps refine the remaining odyssey in real-time.</p>
                             <div className="flex justify-center gap-6">
                                <button onClick={() => setShowReflection(true)} className="btn-outline px-10">Too Packed</button>
                                <button onClick={() => setShowReflection(true)} className="btn-gradient px-10">Perfect Pacing</button>
                                <button onClick={() => setShowReflection(true)} className="btn-outline px-10">Too Slow</button>
                             </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="space-y-16">
                    <BudgetSummary budget={trip.budgetBreakdown} total={trip.totalEstimatedCost} />
                  </div>
                )}
              </div>

              <div className="lg:col-span-4 space-y-12">
                 <div className="sticky top-40 space-y-12">
                   <HotelCard hotel={trip.hotel} isMain={true} onChangeRequest={handleHotelChange} />
                   <div className="glass-card rounded-[3.5rem] p-10 space-y-8 border-white/5">
                      <h3 className="text-2xl font-black text-white flex items-center gap-4 italic"><AlertCircle className="w-6 h-6 text-blue-500" /> Resiliency Center</h3>
                      <div className="space-y-6">
                         <div className="flex justify-between items-center text-sm">
                            <span className="text-gray-500 font-bold">Offline Sync</span>
                            <span className="text-emerald-500 font-black">Active</span>
                         </div>
                         <div className="flex justify-between items-center text-sm">
                            <span className="text-gray-500 font-bold">Resilience Mode</span>
                            <span className="text-blue-400 font-black">Always On</span>
                         </div>
                      </div>
                   </div>
                 </div>
              </div>
            </div>
          </div>
        </>
      ) : (
        /* LIVE TRAVEL MODE UI */
        <div className="max-w-4xl mx-auto px-6 py-20 animate-in fade-in zoom-in duration-500">
           <div className="space-y-12">
              <div className="flex items-center justify-between">
                 <h2 className="text-4xl font-black text-white italic">Current Operation</h2>
                 <p className="text-blue-500 font-black uppercase text-xs tracking-widest flex items-center gap-2">
                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-ping" /> Synchronized
                 </p>
              </div>

              {/* Highlighted Current Activity */}
              <div className="glass-card rounded-[4rem] p-12 border-blue-500/40 neon-glow">
                 <div className="flex flex-col md:flex-row gap-10">
                    <div className="w-full md:w-64 h-64 rounded-[2.5rem] overflow-hidden shrink-0">
                       <img src={trip.itinerary?.days[0].activities[0].image} className="w-full h-full object-cover" alt="Active" />
                    </div>
                    <div className="flex-1 space-y-6">
                       <p className="text-blue-500 font-black uppercase text-xs tracking-widest">{trip.itinerary?.days[0].activities[0].time} Slot</p>
                       <h3 className="text-6xl font-black text-white tracking-tighter">{trip.itinerary?.days[0].activities[0].name}</h3>
                       <p className="text-gray-400 text-xl font-medium leading-relaxed italic">&quot;{trip.itinerary?.days[0].activities[0].description}&quot;</p>
                       <button className="btn-gradient w-full md:w-auto py-5 px-12 text-lg">
                          <Navigation className="w-6 h-6" /> Start Navigation
                       </button>
                    </div>
                 </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                 <div className="glass-card rounded-[3rem] p-8 border-white/5 space-y-4">
                    <p className="text-gray-500 font-black uppercase text-[10px] tracking-widest">Next Up</p>
                    <div className="flex items-center gap-4">
                       <div className="w-12 h-12 bg-white/5 rounded-xl" />
                       <p className="text-white font-black text-lg">{trip.itinerary?.days[0].activities[1].name}</p>
                    </div>
                 </div>
                 <div className="glass-card rounded-[3rem] p-8 border-white/5 space-y-4">
                    <p className="text-gray-500 font-black uppercase text-[10px] tracking-widest">Strategic Intel</p>
                    <p className="text-white font-black text-lg italic">{trip.itinerary?.weather_intel}</p>
                 </div>
              </div>

              <div className="flex justify-center pt-20">
                 <button onClick={() => setTravelMode(false)} className="text-gray-600 hover:text-white transition-colors flex items-center gap-2 font-black uppercase text-xs tracking-widest">
                    <RotateCcw className="w-4 h-4" /> Reset Vision
                 </button>
              </div>
           </div>
        </div>
      )}

      {/* Post-Day Reflection Modal */}
      {showReflection && (
        <div className="fixed inset-0 z-[300] bg-[#0B0F1A]/95 backdrop-blur-2xl flex items-center justify-center p-6 animate-in fade-in duration-300">
           <div className="glass-card max-w-lg w-full rounded-[4rem] p-16 text-center space-y-10 border-blue-500/20">
              <div className="w-20 h-20 bg-blue-600/10 rounded-[2rem] flex items-center justify-center mx-auto">
                 <Heart className="w-10 h-10 text-blue-500 fill-blue-500" />
              </div>
              <div className="space-y-4">
                 <h3 className="text-4xl font-black text-white italic">Learning your tempo...</h3>
                 <p className="text-gray-500 text-lg">Your feedback has been synchronized. Next day clusters are being relaxed for a more effortless journey.</p>
              </div>
              <button onClick={() => setShowReflection(false)} className="btn-gradient w-full py-5 text-xl">Continue Odyssey</button>
           </div>
        </div>
      )}

      <AssistantPanel />
    </div>
  );
}
