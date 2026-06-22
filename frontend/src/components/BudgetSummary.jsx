import { PieChart, DollarSign } from 'lucide-react';

export default function BudgetSummary({ hotelCost, foodCost, transportCost, attractionsCost, travelers }) {
  const total = hotelCost + foodCost + transportCost + attractionsCost;
  
  const items = [
    { label: 'Lodging HQ', value: hotelCost, color: 'bg-blue-600', shadow: 'shadow-blue-500/20' },
    { label: 'Nutritional Forge', value: foodCost, color: 'bg-orange-600', shadow: 'shadow-orange-500/20' },
    { label: 'Spatial Transit', value: transportCost, color: 'bg-purple-600', shadow: 'shadow-purple-500/20' },
    { label: 'Cultural Intake', value: attractionsCost, color: 'bg-emerald-600', shadow: 'shadow-emerald-500/20' },
  ];

  return (
    <div className="premium-card rounded-[2.5rem] p-10 space-y-10 border-white/10 overflow-hidden relative">
      <div className="absolute top-0 right-0 w-32 h-32 bg-blue-600/5 rounded-full blur-3xl -mr-16 -mt-16" />
      
      <div className="flex items-center justify-between relative z-10">
        <h3 className="text-2xl font-black text-white tracking-tighter flex items-center gap-4 italic">
          Financial <span className="text-blue-500">Blueprint</span>
        </h3>
        <PieChart className="w-6 h-6 text-gray-600" />
      </div>

      <div className="space-y-8 relative z-10">
        {items.map((item) => (
          <div key={item.label} className="space-y-3">
            <div className="flex justify-between text-xs font-black uppercase tracking-widest text-gray-500">
              <span>{item.label}</span>
              <span className="text-white">${item.value.toLocaleString()}</span>
            </div>
            <div className="h-4 bg-[#1F2937] rounded-full overflow-hidden border border-white/5 shadow-inner">
              <div 
                className={`h-full ${item.color} ${item.shadow} transition-all duration-1000 ease-out shadow-lg`}
                style={{ width: total > 0 ? `${(item.value / total) * 100}%` : '0%' }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="pt-10 border-t border-white/10 space-y-6 relative z-10">
        <div className="flex items-center justify-between">
          <span className="text-gray-500 text-xs font-black uppercase tracking-widest">Total Allocated</span>
          <div className="text-4xl font-black text-white italic tracking-tighter">
            ${total.toLocaleString()}
          </div>
        </div>
        
        <div className="bg-gradient-to-br from-blue-600/20 to-indigo-600/20 p-6 rounded-3xl border border-blue-500/20 flex items-center justify-between group hover:bg-blue-600/30 transition-all duration-500">
          <div>
            <span className="text-blue-400 text-[10px] font-black uppercase tracking-widest block mb-1">Per Individual</span>
            <span className="text-3xl font-black text-white italic">${(total / (travelers || 1)).toLocaleString()}</span>
          </div>
          <div className="w-14 h-14 bg-blue-600 rounded-2xl flex items-center justify-center shadow-lg shadow-blue-500/40 group-hover:scale-110 transition-transform">
             <DollarSign className="w-7 h-7 text-white" />
          </div>
        </div>
      </div>
    </div>
  );
}
