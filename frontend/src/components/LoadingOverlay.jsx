import { Loader, Sparkles } from 'lucide-react';

export default function LoadingOverlay({ message = 'Forging your odyssey...' }) {
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#0B0F1A]/80 backdrop-blur-md">
      <div className="glass-card neon-glow rounded-[2.5rem] p-12 max-w-md w-full mx-4 flex flex-col items-center text-center space-y-6">
        <div className="relative">
          <div className="absolute inset-0 bg-blue-500/20 blur-xl rounded-full animate-pulse" />
          <div className="relative w-20 h-20 rounded-full bg-gradient-to-r from-blue-600 to-indigo-600 flex items-center justify-center animate-spin">
            <Loader className="w-10 h-10 text-white" />
          </div>
        </div>
        
        <div className="space-y-2">
          <h3 className="text-xl font-bold flex items-center justify-center gap-2">
            <Sparkles className="w-5 h-5 text-indigo-400 animate-pulse" />
            <span>TripForge AI</span>
          </h3>
          <p className="text-gray-400 text-sm tracking-wide leading-relaxed animate-pulse">
            {message}
          </p>
        </div>
      </div>
    </div>
  );
}
