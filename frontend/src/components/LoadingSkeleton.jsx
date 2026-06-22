export default function LoadingSkeleton({ type = 'card' }) {
  if (type === 'card') {
    return (
      <div className="premium-card rounded-[2.5rem] p-10 animate-pulse space-y-8 h-[450px]">
        <div className="h-48 bg-[#1F2937] rounded-[2rem] border border-white/5" />
        <div className="space-y-4">
          <div className="h-10 bg-[#1F2937] rounded-full w-3/4 border border-white/5" />
          <div className="h-6 bg-[#1F2937] rounded-full w-1/2 border border-white/5" />
        </div>
        <div className="pt-10 border-t border-white/5 flex justify-between">
          <div className="h-14 bg-[#1F2937] rounded-2xl w-24 border border-white/5" />
          <div className="h-14 bg-[#1F2937] rounded-2xl w-24 border border-white/5" />
        </div>
      </div>
    );
  }

  if (type === 'itinerary') {
    return (
      <div className="premium-card rounded-[3rem] p-12 animate-pulse space-y-12">
        <div className="h-12 bg-[#1F2937] rounded-full w-1/3 mb-12 border border-white/5" />
        {[1, 2, 3].map(i => (
          <div key={i} className="flex gap-8">
            <div className="w-14 h-14 bg-[#1F2937] rounded-2xl shrink-0 border border-white/5" />
            <div className="flex-1 space-y-6">
              <div className="h-8 bg-[#1F2937] rounded-full w-1/2 border border-white/5" />
              <div className="h-24 bg-[#1F2937] rounded-[2.5rem] w-full border border-white/5" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  return null;
}
