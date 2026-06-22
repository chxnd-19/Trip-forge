import { Star, MapPin, Coffee, Wifi, ShieldCheck, ChevronRight, Zap, Info } from 'lucide-react';

export default function HotelCard({ hotel, onChangeRequest, isMain }) {
  if (!hotel) return null;

  const amenitiesMap = {
    'Wifi': <Wifi className="w-4 h-4" />,
    'Pool': <ShieldCheck className="w-4 h-4" />,
    'Breakfast': <Coffee className="w-4 h-4" />,
  };

  return (
    <div className={`glass-card rounded-[3.5rem] overflow-hidden group transition-all duration-700 ${isMain ? 'neon-glow border-blue-500/30' : 'hover:border-indigo-500/30'}`}>
      <div className="relative h-72 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-t from-[#0B0F1A] via-transparent to-transparent z-10" />
        <img 
          src={hotel.image || `https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1000&q=80&sig=${hotel.id}`}
          className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-1000"
          alt={hotel.name}
        />
        <div className="absolute top-8 left-8 z-20 flex flex-col gap-3">
          {isMain ? (
            <div className="flex items-center gap-3 px-6 py-3 bg-blue-600 rounded-full text-[10px] font-black uppercase tracking-[0.2em] text-white shadow-2xl shadow-blue-500/50">
              <Zap className="w-4 h-4 fill-white" /> Primary Stay Hub
            </div>
          ) : (
            <div className="flex items-center gap-3 px-6 py-3 bg-white/10 backdrop-blur-xl border border-white/10 rounded-full text-[10px] font-black uppercase tracking-[0.2em] text-white">
              <Info className="w-4 h-4" /> Alternative Sector
            </div>
          )}
          <div className="flex items-center gap-2 px-4 py-2 bg-black/60 backdrop-blur-md rounded-full text-[10px] font-black uppercase tracking-widest text-white border border-white/10 w-fit">
            <MapPin className="w-3 h-3 text-blue-400" /> {hotel.area || 'Central District'}
          </div>
        </div>
      </div>

      <div className="p-10 space-y-8">
        <div className="flex justify-between items-start gap-8">
          <div className="space-y-3">
            <h3 className="text-3xl font-black text-white leading-tight tracking-tighter">{hotel.name}</h3>
            
            <div className="flex flex-col gap-2">
              <div className="flex items-center gap-4 text-gray-500 font-bold text-sm">
                <div className="flex items-center gap-1.5 text-yellow-500">
                  <Star className="w-4 h-4 fill-yellow-500" />
                  <span>{hotel.rating} Rating ({hotel.reviews || 50} reviews)</span>
                </div>
                <span className="w-1 h-1 bg-white/20 rounded-full" />
                <span className="text-blue-500 font-black uppercase tracking-widest text-[10px]">{hotel.area} Area</span>
              </div>
              
              {hotel.address && (
                <div className="flex items-center gap-2 text-gray-400 text-xs">
                  <MapPin className="w-3.5 h-3.5 text-red-500" />
                  <span className="truncate max-w-xs">{hotel.address}</span>
                </div>
              )}

              {hotel.distance_from_center !== undefined && (
                <div className="text-xs text-gray-500 font-bold italic">
                  Distance: {hotel.distance_from_center} km to attractions center
                </div>
              )}
            </div>
          </div>
          
          <div className="text-right shrink-0">
            <span className="text-4xl font-black text-white italic tracking-tighter shadow-blue-500/20 drop-shadow-xl">${hotel.price}</span>
            <span className="text-gray-500 text-[10px] font-black uppercase tracking-[0.2em] block mt-1">per nightly cycle</span>
          </div>
        </div>

        <div className="flex flex-wrap gap-3">
          {(hotel.amenities || ['Wifi', 'Breakfast']).map(a => (
            <div key={a} className="flex items-center gap-3 px-5 py-2.5 bg-white/5 rounded-2xl border border-white/5 text-gray-400 text-xs font-black uppercase tracking-widest group-hover:border-blue-500/30 transition-colors">
              {amenitiesMap[a] || <ShieldCheck className="w-4 h-4" />} {a}
            </div>
          ))}
        </div>

        {hotel.recommendation_reason && (
          <div className="p-6 bg-blue-600/5 rounded-[2rem] border border-blue-500/10 flex items-start gap-5">
            <div className="w-2.5 h-2.5 mt-2 bg-blue-500 rounded-full animate-pulse shadow-[0_0_10px_rgba(59,130,246,1)]" />
            <p className="text-sm font-medium text-blue-200/60 italic leading-relaxed">
              &quot;{hotel.recommendation_reason}&quot;
            </p>
          </div>
        )}

        {isMain && (
          <div className="grid grid-cols-2 gap-4 pt-4">
            <button 
              onClick={() => onChangeRequest('CHEAPER')}
              className="btn-outline justify-center py-4 text-xs group/btn"
            >
              Economic Pivot <ChevronRight className="w-4 h-4 text-blue-500 group-hover/btn:translate-x-1 transition-transform" />
            </button>
            <button 
              onClick={() => onChangeRequest('BETTER_RATING')}
              className="btn-gradient justify-center py-4 text-xs group/btn shadow-none"
            >
              Luxury Upgrade <Zap className="w-4 h-4 text-yellow-400 group-hover/btn:scale-125 transition-transform" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
