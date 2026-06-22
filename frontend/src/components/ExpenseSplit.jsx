import { Users, User, CreditCard, Sparkles } from 'lucide-react';

export default function ExpenseSplit({ total, travelers, perPerson }) {
  return (
    <div className="premium-card rounded-[2.5rem] p-10 space-y-10 relative overflow-hidden group border-white/10 shadow-[0_20px_50px_rgba(0,0,0,0.4)]">
      <div className="absolute bottom-0 left-0 w-32 h-32 bg-indigo-600/5 rounded-full blur-3xl -ml-16 -mb-16" />

      <div className="flex items-center justify-between relative z-10">
        <h3 className="text-2xl font-black text-white tracking-tighter flex items-center gap-4 italic">
          Resource <span className="text-indigo-500">Distribution</span>
        </h3>
        <div className="px-4 py-1.5 bg-indigo-600/20 border border-indigo-500/30 rounded-full text-[10px] font-black uppercase tracking-widest text-indigo-400">
          Equitable Mode
        </div>
      </div>

      <div className="space-y-10 relative z-10">
        <div className="flex items-center gap-8">
          <div className="w-16 h-16 bg-[#1F2937] rounded-3xl flex items-center justify-center border border-white/5 shadow-inner">
            <CreditCard className="w-8 h-8 text-gray-500 group-hover:text-indigo-400 transition-colors" />
          </div>
          <div>
            <span className="text-gray-600 text-[10px] font-black uppercase tracking-widest block mb-1">Gross Allocation</span>
            <span className="text-3xl font-black text-white italic tracking-tighter">${total.toLocaleString()}</span>
          </div>
        </div>

        <div className="bg-gradient-to-br from-indigo-600 to-blue-700 p-10 rounded-[3rem] shadow-2xl shadow-indigo-900/40 text-white border border-white/10 group-hover:scale-[1.03] transition-transform duration-500">
          <div className="flex items-center justify-between mb-8">
            <span className="text-[10px] font-black uppercase tracking-[0.3em] opacity-70">Individual Liability</span>
            <div className="flex -space-x-3">
              {[...Array(Math.min(travelers, 4))].map((_, i) => (
                <div key={i} className="w-10 h-10 rounded-full bg-white/20 border-2 border-[#111827] flex items-center justify-center shadow-lg">
                  <User className="w-5 h-5" />
                </div>
              ))}
              {travelers > 4 && (
                <div className="w-10 h-10 rounded-full bg-indigo-900 border-2 border-[#111827] flex items-center justify-center text-[10px] font-black shadow-lg">
                  +{travelers - 4}
                </div>
              )}
            </div>
          </div>
          <div className="text-6xl font-black italic tracking-tighter">
            ${perPerson.toLocaleString()}
            <span className="text-lg not-italic opacity-50 ml-3 tracking-normal">/ unit</span>
          </div>
        </div>
      </div>

      <div className="pt-6 text-center relative z-10">
        <p className="text-[10px] font-black text-gray-600 uppercase tracking-[0.4em] flex items-center justify-center gap-3">
           <Sparkles className="w-3 h-3 text-indigo-500" /> Matrix Recalculated in Real-Time
        </p>
      </div>
    </div>
  );
}
