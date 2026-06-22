import { WifiOff, Loader } from 'lucide-react';
import ServiceStatus from './ServiceStatus';

export default function BackendOfflineBanner() {
  return (
    <div className="glass-card border-amber-500/25 bg-amber-950/10 rounded-[2rem] p-8 space-y-6 shadow-xl max-w-xl mx-auto text-center">
      <div className="mx-auto w-16 h-16 rounded-full bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400">
        <WifiOff className="w-8 h-8" />
      </div>
      
      <div className="space-y-2">
        <h3 className="text-xl font-bold text-amber-300">Platform Services Starting...</h3>
        <p className="text-sm text-gray-400 leading-relaxed max-w-md mx-auto">
          We are spinning up the high-performance clusters. This might take a moment as the microservices coordinate and register with discovery.
        </p>
      </div>

      <div className="pt-4 border-t border-white/5 flex flex-col items-center gap-2">
        <div className="flex items-center gap-2 text-xs text-gray-500">
          <Loader className="w-3.5 h-3.5 animate-spin text-amber-400" />
          <span>Real-time status check:</span>
        </div>
        <ServiceStatus />
      </div>
    </div>
  );
}
