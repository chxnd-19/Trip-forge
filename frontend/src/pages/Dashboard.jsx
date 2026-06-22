import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plane, Calendar, Wallet, Users, Plus, Trash2, MapPin, Sparkles, Navigation } from 'lucide-react';
import { tripApi } from '../services/api';

export default function Dashboard() {
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchTrips();
  }, []);

  const fetchTrips = async () => {
    try {
      const response = await tripApi.getAllTrips();
      setTrips(response.data);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch trips');
      setError(err.userMessage || "Systems offline. Retrying connection...");
    } finally {
      setLoading(false);
    }
  };

  const deleteTrip = async (e, id) => {
    e.stopPropagation();
    if (!window.confirm('Archive this odyssey? This action is irreversible.')) return;
    try {
      await tripApi.deleteTrip(id);
      fetchTrips();
    } catch (err) {
      alert('Archive failed. Connection unstable.');
    }
  };

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center bg-[#0B0F1A]">
      <div className="flex flex-col items-center gap-8">
        <div className="w-16 h-16 border-4 border-blue-600/20 border-t-blue-600 rounded-full animate-spin shadow-[0_0_40px_rgba(59,130,246,0.2)]" />
        <p className="text-gray-500 font-black uppercase text-[10px] tracking-[0.5em] animate-pulse italic">Synchronizing Odysseys</p>
      </div>
    </div>
  );

  return (
    <div className="max-w-[1600px] mx-auto px-10 py-16 animate-in fade-in duration-1000">
      <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-10 mb-24">
        <div>
          <div className="flex items-center gap-3 text-blue-500 font-black uppercase tracking-[0.4em] text-[10px] mb-4">
            <Sparkles className="w-4 h-4 fill-blue-500" /> Operational Overview
          </div>
          <h1 className="text-7xl font-black tracking-tighter text-white italic leading-tight">
            Active <span className="accent-gradient">Odysseys</span>
          </h1>
          <p className="text-gray-400 mt-6 text-2xl font-medium max-w-2xl leading-relaxed">Manage your high-fidelity travel blueprints and mission parameters.</p>
        </div>
        <button 
          onClick={() => navigate('/create')}
          className="btn-gradient px-12 py-6 text-xl shadow-[0_20px_50px_rgba(59,130,246,0.2)]"
        >
          <Plus className="w-6 h-6" /> Forge New Trip
        </button>
      </header>

      {error && (
        <div className="glass-card rounded-3xl p-8 border-orange-500/20 bg-orange-500/5 mb-16 flex items-center gap-8 animate-pulse">
          <Navigation className="text-orange-500 w-8 h-8 animate-spin-slow" />
          <p className="text-white font-black uppercase text-xs tracking-widest leading-relaxed">
            {error}
          </p>
        </div>
      )}

      {trips.length === 0 && !error ? (
        <div className="glass-card rounded-[4rem] p-32 text-center border-dashed border-white/10 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-blue-600/5 to-transparent pointer-events-none" />
          <div className="w-28 h-28 bg-white/5 rounded-full flex items-center justify-center mx-auto mb-10 shadow-2xl">
            <Navigation className="w-12 h-12 text-gray-700" />
          </div>
          <h2 className="text-4xl font-black text-white italic mb-6">No active odysseys</h2>
          <p className="text-gray-500 mb-12 max-w-md mx-auto text-lg font-medium leading-relaxed italic">Your travel history is currently empty. Initialize your first expedition to begin architecting the future.</p>
          <button onClick={() => navigate('/create')} className="btn-outline px-16 py-6 text-lg mx-auto shadow-2xl">
            Initialize First Expedition
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-16">
          {trips.map((trip) => (
            <div 
              key={trip.id}
              onClick={() => navigate(`/trip/${trip.id}`)}
              className="glass-card rounded-[4rem] overflow-hidden group cursor-pointer glass-card-hover border-white/5 hover:border-blue-500/30"
            >
              <div className="relative h-80 overflow-hidden">
                <img 
                  src={`https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=800&q=80&sig=${trip.destination}`}
                  className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-[2s] ease-out"
                  alt={trip.destination}
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#0B0F1A] via-transparent to-transparent opacity-90" />
                
                <div className="absolute top-8 left-8 flex items-center gap-3 px-5 py-2.5 bg-black/50 backdrop-blur-xl border border-white/10 rounded-2xl text-[10px] font-black uppercase tracking-widest text-white shadow-2xl">
                  <MapPin className="w-4 h-4 text-blue-500" /> {trip.destination}
                </div>

                <button 
                  onClick={(e) => deleteTrip(e, trip.id)}
                  className="absolute top-8 right-8 p-4 bg-red-500/20 hover:bg-red-500 text-red-500 hover:text-white rounded-[1.5rem] transition-all duration-500 opacity-0 group-hover:opacity-100 backdrop-blur-xl shadow-2xl"
                >
                  <Trash2 className="w-5 h-5" />
                </button>

                <div className="absolute bottom-10 left-10 right-10">
                  <h3 className="text-4xl font-black text-white tracking-tighter mb-4 group-hover:text-blue-400 transition-colors leading-tight italic">
                    {trip.destination}
                  </h3>
                  <div className="flex items-center gap-6 text-gray-300 text-sm font-bold italic">
                     <span className="flex items-center gap-2.5"><Calendar className="w-5 h-5 text-blue-500" /> {trip.startDate}</span>
                     <span className="w-2 h-2 bg-white/20 rounded-full" />
                     <span className="flex items-center gap-2.5"><Users className="w-5 h-5 text-indigo-500" /> {trip.travelers} Travelers</span>
                  </div>
                </div>
              </div>

              <div className="p-10 flex items-center justify-between bg-white/5 border-t border-white/5 relative overflow-hidden group/footer">
                <div className="absolute inset-0 bg-blue-600/0 group-hover:bg-blue-600/5 transition-all duration-700" />
                <div className="flex items-center gap-4 relative z-10">
                  <div className="w-14 h-14 bg-blue-600/10 rounded-[1.5rem] flex items-center justify-center border border-blue-500/10 group-hover:border-blue-500/30 transition-all">
                    <Wallet className="w-6 h-6 text-blue-500" />
                  </div>
                  <div>
                    <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest leading-none mb-2">Resource Pool</p>
                    <p className="text-2xl font-black text-white leading-none italic">${trip.budget.toLocaleString()}</p>
                  </div>
                </div>
                <div className="p-4 bg-white/5 rounded-2xl group-hover:bg-blue-600 group-hover:scale-110 transition-all duration-500 relative z-10 shadow-xl">
                  <Plane className="w-6 h-6 text-gray-600 group-hover:text-white" />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
