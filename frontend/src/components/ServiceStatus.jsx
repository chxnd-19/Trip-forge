/**
 * ServiceStatus — lightweight live health indicator used across the app.
 * Polls /actuator/health on the gateway every 5 seconds.
 */
import { useState, useEffect, useCallback } from 'react';
import { CheckCircle, XCircle, Loader, RefreshCw } from 'lucide-react';

const POLL_INTERVAL_MS = 5000;

const STATUS = {
  CHECKING: 'checking',
  UP: 'up',
  DOWN: 'down',
};

export function useGatewayHealth() {
  const [status, setStatus] = useState(STATUS.CHECKING);
  const [lastChecked, setLastChecked] = useState(null);

  const check = useCallback(async () => {
    try {
      const apiBase =
        import.meta.env.VITE_API_URL || 'http://localhost:8080';
      const res = await fetch(`${apiBase}/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      setStatus(res.ok ? STATUS.UP : STATUS.DOWN);
    } catch {
      setStatus(STATUS.DOWN);
    } finally {
      setLastChecked(new Date());
    }
  }, []);

  useEffect(() => {
    check();
    const id = setInterval(check, POLL_INTERVAL_MS);
    return () => clearInterval(id);
  }, [check]);

  return { status, lastChecked, refresh: check };
}

export default function ServiceStatus({ compact = false }) {
  const { status, lastChecked, refresh } = useGatewayHealth();

  if (compact) {
    return (
      <span className="inline-flex items-center gap-1.5 text-[10px] font-black uppercase tracking-widest">
        {status === STATUS.CHECKING && (
          <Loader className="w-3 h-3 animate-spin text-yellow-400" />
        )}
        {status === STATUS.UP && (
          <CheckCircle className="w-3 h-3 text-emerald-400" />
        )}
        {status === STATUS.DOWN && (
          <XCircle className="w-3 h-3 text-red-400" />
        )}
        <span
          className={
            status === STATUS.UP
              ? 'text-emerald-500'
              : status === STATUS.DOWN
              ? 'text-red-500'
              : 'text-yellow-500'
          }
        >
          {status === STATUS.CHECKING
            ? 'Connecting...'
            : status === STATUS.UP
            ? 'Online'
            : 'Offline'}
        </span>
      </span>
    );
  }

  return (
    <div className="flex items-center gap-3 text-sm">
      {status === STATUS.CHECKING && (
        <Loader className="w-4 h-4 animate-spin text-yellow-400" />
      )}
      {status === STATUS.UP && (
        <CheckCircle className="w-4 h-4 text-emerald-400" />
      )}
      {status === STATUS.DOWN && (
        <XCircle className="w-4 h-4 text-red-400" />
      )}
      <span
        className={
          status === STATUS.UP
            ? 'text-emerald-400 font-semibold'
            : status === STATUS.DOWN
            ? 'text-red-400 font-semibold'
            : 'text-yellow-400 font-semibold'
        }
      >
        {status === STATUS.CHECKING
          ? 'Services are starting…'
          : status === STATUS.UP
          ? 'All systems operational'
          : 'Services unavailable — retrying…'}
      </span>
      <button
        onClick={refresh}
        className="p-1 text-gray-600 hover:text-white transition-colors"
        title="Refresh status"
      >
        <RefreshCw className="w-3 h-3" />
      </button>
      {lastChecked && (
        <span className="text-gray-700 text-[10px]">
          {lastChecked.toLocaleTimeString()}
        </span>
      )}
    </div>
  );
}
