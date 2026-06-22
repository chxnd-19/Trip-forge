/**
 * PHASE 9 — System Diagnostics Dashboard
 * Live service health display, refreshed every 5 seconds.
 */
import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle,
  XCircle,
  Loader,
  RefreshCw,
  Cpu,
  Database,
  Server,
  Globe,
  Zap,
  Brain,
  ArrowLeft,
  Sun,
} from 'lucide-react';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8080';
const POLL_MS = 5000;

const SERVICES = [
  {
    id: 'frontend',
    label: 'Frontend',
    description: 'React SPA (Nginx)',
    icon: Globe,
    check: async () => ({ ok: true, status: 'Healthy', detail: 'Loaded' }),
  },
  {
    id: 'gateway',
    label: 'API Gateway',
    description: 'Spring Cloud Gateway :8080',
    icon: Server,
    check: async () => {
      const r = await fetch(`${API_BASE}/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'eureka',
    label: 'Eureka Registry',
    description: 'Discovery Server :8761',
    icon: Zap,
    check: async () => {
      const r = await fetch('http://localhost:8761/actuator/health', {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'auth',
    label: 'Auth Service',
    description: 'Identity & JWT Auth :8081',
    icon: Cpu,
    check: async () => {
      const r = await fetch(`${API_BASE}/api/auth/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'trip',
    label: 'Trip Service',
    description: 'Trip Generation :8082',
    icon: Cpu,
    check: async () => {
      const r = await fetch(`${API_BASE}/api/trips/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'hotel',
    label: 'Hotel Service',
    description: 'Hotel Query :8083',
    icon: Cpu,
    check: async () => {
      const r = await fetch(`${API_BASE}/api/hotels/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'budget',
    label: 'Budget Service',
    description: 'Costing Engine :8084',
    icon: Cpu,
    check: async () => {
      const r = await fetch(`${API_BASE}/api/budgets/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'split',
    label: 'Split Service',
    description: 'Bill Splitting :8085',
    icon: Cpu,
    check: async () => {
      const r = await fetch(`${API_BASE}/api/splits/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      return {
        ok: r.ok,
        status: r.ok ? 'Healthy' : 'Down',
        detail: body.status || (r.ok ? 'UP' : 'DOWN'),
      };
    },
  },
  {
    id: 'database',
    label: 'Database',
    description: 'PostgreSQL :5432',
    icon: Database,
    check: async () => {
      // Query auth-service's health endpoint to check postgres component
      const r = await fetch(`${API_BASE}/api/auth/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      const dbStatus = body?.components?.db?.status || body?.components?.postgres?.status;
      if (dbStatus === 'UP') {
        return { ok: true, status: 'Healthy', detail: 'ONLINE' };
      }
      return { ok: false, status: 'Down', detail: dbStatus || 'OFFLINE' };
    },
  },
  {
    id: 'redis',
    label: 'Redis Cache',
    description: 'Caching Store :6379',
    icon: Zap,
    check: async () => {
      // Query trip-service actuator endpoint for Redis
      const r = await fetch(`${API_BASE}/api/trips/actuator/health`, {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      const redisStatus = body?.components?.redis?.status;
      if (redisStatus === 'UP') {
        return { ok: true, status: 'Healthy', detail: 'ONLINE' };
      }
      return { ok: false, status: 'Down', detail: redisStatus || 'OFFLINE' };
    },
  },
  {
    id: 'ml',
    label: 'ML Service',
    description: 'Python AI Engine :8000',
    icon: Brain,
    optional: true,
    check: async () => {
      const r = await fetch('http://localhost:8000/health', {
        signal: AbortSignal.timeout(4000),
      });
      const body = await r.json().catch(() => ({}));
      if (r.ok) {
        return {
          ok: true,
          status: body.mode === 'heuristic_fallback' ? 'Degraded' : 'Healthy',
          detail: body.mode ? `${body.status} (${body.mode})` : 'UP',
        };
      }
      return { ok: false, status: 'OptionalDown', detail: 'OFFLINE' };
    },
  },
  {
    id: 'google_places',
    label: 'Google Places API',
    description: 'External Places Search',
    icon: Globe,
    optional: true,
    check: async () => {
      try {
        const r = await fetch('http://localhost:8000/health', {
          signal: AbortSignal.timeout(4000),
        });
        const body = await r.json();
        const stat = body.google_places || 'Offline';
        return {
          ok: stat === 'Healthy' || stat === 'Degraded',
          status: stat,
          detail: stat.toUpperCase(),
        };
      } catch {
        return { ok: false, status: 'Offline', detail: 'OFFLINE' };
      }
    },
  },
  {
    id: 'google_photos',
    label: 'Google Photos API',
    description: 'External Photos Fetch',
    icon: Globe,
    optional: true,
    check: async () => {
      try {
        const r = await fetch('http://localhost:8000/health', {
          signal: AbortSignal.timeout(4000),
        });
        const body = await r.json();
        const stat = body.google_photos || 'Offline';
        return {
          ok: stat === 'Healthy' || stat === 'Degraded',
          status: stat,
          detail: stat.toUpperCase(),
        };
      } catch {
        return { ok: false, status: 'Offline', detail: 'OFFLINE' };
      }
    },
  },
  {
    id: 'openweather',
    label: 'OpenWeather API',
    description: 'External Weather Forecast',
    icon: Sun,
    optional: true,
    check: async () => {
      try {
        const r = await fetch('http://localhost:8000/health', {
          signal: AbortSignal.timeout(4000),
        });
        const body = await r.json();
        const stat = body.openweather || 'Offline';
        return {
          ok: stat === 'Healthy' || stat === 'Degraded',
          status: stat,
          detail: stat.toUpperCase(),
        };
      } catch {
        return { ok: false, status: 'Offline', detail: 'OFFLINE' };
      }
    },
  },
];

const STATUS = {
  HEALTHY: 'Healthy',
  DEGRADED: 'Degraded',
  OPTIONAL: 'Optional',
  DOWN: 'Down',
  CHECKING: 'Checking',
};

function useServiceStatuses() {
  const [statuses, setStatuses] = useState(() =>
    Object.fromEntries(SERVICES.map((s) => [s.id, { status: STATUS.CHECKING, detail: '' }]))
  );

  const runChecks = useCallback(async () => {
    const results = await Promise.allSettled(
      SERVICES.map(async (svc) => {
        try {
          const result = await svc.check();
          let finalStatus = STATUS.DOWN;
          if (result.ok) {
            finalStatus = result.status === 'Degraded' ? STATUS.DEGRADED : STATUS.HEALTHY;
          } else if (svc.optional) {
            finalStatus = STATUS.OPTIONAL;
          }
          return [svc.id, { status: finalStatus, detail: result.detail }];
        } catch {
          return [svc.id, { status: svc.optional ? STATUS.OPTIONAL : STATUS.DOWN, detail: 'Unreachable' }];
        }
      })
    );
    setStatuses(
      Object.fromEntries(
        results
          .filter((r) => r.status === 'fulfilled')
          .map((r) => r.value)
      )
    );
  }, []);

  useEffect(() => {
    runChecks();
    const id = setInterval(runChecks, POLL_MS);
    return () => clearInterval(id);
  }, [runChecks]);

  return { statuses, refresh: runChecks };
}

function StatusIndicator({ status }) {
  if (status === STATUS.CHECKING) {
    return (
      <div className="flex items-center gap-2 text-yellow-400 text-xs font-bold uppercase tracking-widest">
        <Loader className="w-4 h-4 animate-spin" /> Checking
      </div>
    );
  }
  if (status === STATUS.HEALTHY) {
    return (
      <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold uppercase tracking-widest">
        <CheckCircle className="w-4 h-4" /> Healthy
      </div>
    );
  }
  if (status === STATUS.DEGRADED) {
    return (
      <div className="flex items-center gap-2 text-yellow-500 text-xs font-bold uppercase tracking-widest animate-pulse">
        <CheckCircle className="w-4 h-4" /> Degraded
      </div>
    );
  }
  if (status === STATUS.OPTIONAL) {
    return (
      <div className="flex items-center gap-2 text-orange-400 text-xs font-bold uppercase tracking-widest">
        <XCircle className="w-4 h-4" /> Optional Down
      </div>
    );
  }
  return (
    <div className="flex items-center gap-2 text-red-500 text-xs font-bold uppercase tracking-widest">
      <XCircle className="w-4 h-4" /> Down
    </div>
  );
}

export default function SystemDiagnostics() {
  const { statuses, refresh } = useServiceStatuses();
  const [lastRefresh, setLastRefresh] = useState(new Date());
  const navigate = useNavigate();

  const handleRefresh = () => {
    refresh();
    setLastRefresh(new Date());
  };

  const criticalDown = SERVICES.filter((s) => !s.optional).some(
    (s) => statuses[s.id]?.status === STATUS.DOWN
  );

  return (
    <div className="max-w-6xl mx-auto py-20 px-10 animate-in fade-in duration-700">
      {/* Back nav */}
      <button
        onClick={() => navigate(-1)}
        className="mb-10 flex items-center gap-2 text-gray-500 hover:text-white transition-all font-black uppercase text-xs tracking-[0.3em] group"
      >
        <ArrowLeft className="w-4 h-4 group-hover:-translate-x-2 transition-transform" />
        Return
      </button>

      {/* Header */}
      <div className="mb-16 space-y-4">
        <div className="flex items-center gap-3 text-blue-500 font-black uppercase tracking-[0.4em] text-[10px]">
          <Cpu className="w-4 h-4" /> System Health Monitor
        </div>
        <h1 className="text-6xl font-black tracking-tighter text-white italic">
          Platform <span className="accent-gradient">Status</span>
        </h1>
        <div className="flex flex-wrap items-center gap-6">
          <div
            className={`flex items-center gap-2 px-5 py-2 rounded-full text-xs font-black uppercase tracking-widest border ${
              !criticalDown
                ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
                : 'border-red-500/30 bg-red-500/10 text-red-400'
            }`}
          >
            {!criticalDown ? (
              <CheckCircle className="w-3 h-3" />
            ) : (
              <Loader className="w-3 h-3 animate-spin" />
            )}
            {!criticalDown ? 'All Critical Systems Healthy' : 'Critical Services Offline'}
          </div>
          <button
            onClick={handleRefresh}
            className="flex items-center gap-2 text-gray-500 hover:text-white transition-colors text-xs font-black uppercase tracking-widest"
          >
            <RefreshCw className="w-3 h-3" /> Force Refresh
          </button>
          <span className="text-gray-700 text-[10px]">
            Last checked: {lastRefresh.toLocaleTimeString()}
          </span>
        </div>
      </div>

      {/* Service Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {SERVICES.map((svc) => {
          const { status, detail } = statuses[svc.id] || {};
          const Icon = svc.icon;

          let cardBorder = 'border-white/5 bg-[#111827]/30';
          if (status === STATUS.HEALTHY) cardBorder = 'border-emerald-500/20 bg-emerald-950/5';
          if (status === STATUS.DEGRADED) cardBorder = 'border-yellow-500/25 bg-yellow-950/5';
          if (status === STATUS.OPTIONAL) cardBorder = 'border-orange-500/20 bg-orange-950/5';
          if (status === STATUS.DOWN) cardBorder = 'border-red-500/25 bg-red-950/5';

          return (
            <div
              key={svc.id}
              className={`glass-card rounded-3xl p-8 border transition-all duration-500 ${cardBorder}`}
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-4">
                  <div
                    className={`w-12 h-12 rounded-2xl flex items-center justify-center ${
                      status === STATUS.HEALTHY
                        ? 'bg-emerald-500/10'
                        : status === STATUS.DEGRADED
                        ? 'bg-yellow-500/10'
                        : status === STATUS.OPTIONAL
                        ? 'bg-orange-500/10'
                        : 'bg-red-500/10'
                    }`}
                  >
                    <Icon
                      className={`w-5 h-5 ${
                        status === STATUS.HEALTHY
                          ? 'text-emerald-400'
                          : status === STATUS.DEGRADED
                          ? 'text-yellow-500'
                          : status === STATUS.OPTIONAL
                          ? 'text-orange-400'
                          : 'text-red-400'
                      }`}
                    />
                  </div>
                  <div>
                    <h3 className="text-white font-black text-lg leading-none">
                      {svc.label}
                      {svc.optional && (
                        <span className="ml-2 text-[9px] text-gray-500 font-bold uppercase tracking-widest">
                          optional
                        </span>
                      )}
                    </h3>
                    <p className="text-gray-600 text-xs mt-1.5 leading-relaxed">{svc.description}</p>
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between mt-6 pt-4 border-t border-white/5">
                <StatusIndicator status={status} />
                {detail && (
                  <span className="text-gray-600 text-[10px] font-mono tracking-tight uppercase">
                    {detail}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer note */}
      <p className="mt-12 text-center text-gray-700 text-xs font-medium">
        Diagnostics refresh every 5 seconds. ML Service is optional — platform works without it.
      </p>
    </div>
  );
}
