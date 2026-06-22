import { AlertOctagon, RefreshCw } from 'lucide-react';

export default function ErrorBanner({ message = 'An unexpected error occurred.', onRetry }) {
  return (
    <div className="glass-card border-red-500/20 bg-red-950/20 rounded-2xl p-6 flex items-start gap-4 shadow-lg">
      <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/25 text-red-400 shrink-0">
        <AlertOctagon className="w-6 h-6" />
      </div>
      <div className="flex-1 space-y-2">
        <h4 className="font-semibold text-red-200">System Warning</h4>
        <p className="text-gray-400 text-sm leading-relaxed">{message}</p>
        {onRetry && (
          <button
            onClick={onRetry}
            className="mt-2 inline-flex items-center gap-2 text-xs font-bold text-blue-400 hover:text-blue-300 transition-colors uppercase tracking-wider"
          >
            <RefreshCw className="w-3 h-3" />
            Retry Connection
          </button>
        )}
      </div>
    </div>
  );
}
