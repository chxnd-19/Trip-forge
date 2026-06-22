/**
 * PHASE 6 — Login Page
 * Dark luxury glassmorphism, animated gradient background.
 * Shows "Platform services are starting" when backend is unavailable.
 * Never crashes or shows a blank screen.
 */
import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Plane, Mail, Lock, ArrowRight, Sparkles, ShieldCheck, Loader, AlertTriangle, RefreshCw } from 'lucide-react';
import { authApi } from '../services/api';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8080';
const BACKEND_POLL_MS = 5000;

function useBackendStatus() {
  const [online, setOnline] = useState(null); // null = unknown

  useEffect(() => {
    let cancelled = false;

    const probe = async () => {
      try {
        const res = await fetch(`${API_BASE}/actuator/health`, {
          signal: AbortSignal.timeout(3000),
        });
        if (!cancelled) setOnline(res.ok);
      } catch {
        if (!cancelled) setOnline(false);
      }
    };

    probe();
    const id = setInterval(probe, BACKEND_POLL_MS);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  return online;
}

export default function Login() {
  const [formData, setFormData] = useState({ username: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const backendOnline = useBackendStatus();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!backendOnline) {
      setError('Platform services are still starting. Please wait a moment and try again.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const response = await authApi.login(formData);
      localStorage.setItem('token', response.data.token);
      navigate('/dashboard');
    } catch (err) {
      if (!err.response) {
        setError('Platform services are starting. Please wait and retry in a few seconds.');
      } else {
        setError(err.userMessage || 'Access denied. Verify your credentials.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0F1A] flex items-center justify-center relative overflow-hidden px-6">
      {/* Animated gradient orbs */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/4 -left-24 w-[600px] h-[600px] bg-blue-600/8 rounded-full blur-[160px] animate-pulse" />
        <div className="absolute bottom-1/4 -right-24 w-[600px] h-[600px] bg-indigo-600/8 rounded-full blur-[160px] animate-pulse delay-1000" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-purple-600/5 rounded-full blur-[120px] animate-pulse delay-500" />
      </div>

      <div className="w-full max-w-md relative z-10 animate-in fade-in zoom-in duration-700">

        {/* Backend status banner */}
        {backendOnline === false && (
          <div className="mb-8 flex items-center gap-4 px-6 py-4 rounded-2xl bg-amber-500/10 border border-amber-500/20 animate-in slide-in-from-top-2">
            <Loader className="w-4 h-4 text-amber-400 animate-spin shrink-0" />
            <div>
              <p className="text-amber-300 text-xs font-black uppercase tracking-widest leading-none">
                Platform services are starting
              </p>
              <p className="text-amber-600 text-[10px] mt-1">
                Backend initializing — retrying every {BACKEND_POLL_MS / 1000}s
              </p>
            </div>
          </div>
        )}
        {backendOnline === true && (
          <div className="mb-8 flex items-center gap-3 px-6 py-3 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 animate-in slide-in-from-top-2">
            <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
            <p className="text-emerald-400 text-[10px] font-black uppercase tracking-widest">
              Systems operational
            </p>
          </div>
        )}

        {/* Logo */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-blue-600 to-indigo-700 rounded-[2rem] shadow-[0_20px_50px_rgba(59,130,246,0.3)] mb-8 animate-float">
            <Plane className="text-white w-10 h-10 rotate-45" />
          </div>
          <h1 className="text-5xl font-black tracking-tighter text-white mb-3 leading-tight">
            Trip<span className="accent-gradient italic">Forge</span>
          </h1>
          <p className="text-gray-500 text-base font-medium tracking-tight">
            Re-enter the world of intelligent travel.
          </p>
        </div>

        {/* Glass card */}
        <div className="glass-card rounded-[3rem] p-10 border-white/5 shadow-[0_40px_100px_rgba(0,0,0,0.7)] relative overflow-hidden">
          <div className="absolute -top-20 -right-20 w-40 h-40 bg-blue-500/8 rounded-full blur-3xl pointer-events-none" />

          <form onSubmit={handleSubmit} className="space-y-7 relative z-10">
            {/* Username */}
            <div className="space-y-2">
              <label className="text-[10px] font-black text-gray-500 uppercase tracking-[0.4em] ml-4">
                Operational ID
              </label>
              <div className="relative group">
                <Mail className="absolute left-5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-600 group-focus-within:text-blue-500 transition-colors" />
                <input
                  type="text"
                  required
                  className="input-premium pl-14 bg-white/[0.03] border-white/5 focus:bg-white/[0.06]"
                  placeholder="Username or email"
                  value={formData.username}
                  onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                  autoComplete="username"
                />
              </div>
            </div>

            {/* Password */}
            <div className="space-y-2">
              <label className="text-[10px] font-black text-gray-500 uppercase tracking-[0.4em] ml-4">
                Security Key
              </label>
              <div className="relative group">
                <Lock className="absolute left-5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-600 group-focus-within:text-blue-500 transition-colors" />
                <input
                  type="password"
                  required
                  className="input-premium pl-14 bg-white/[0.03] border-white/5 focus:bg-white/[0.06]"
                  placeholder="••••••••"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  autoComplete="current-password"
                />
              </div>
            </div>

            {/* Error */}
            {(error || backendOnline === false) && (
              <div className="flex items-start gap-3 p-4 bg-amber-500/10 border border-amber-500/20 rounded-2xl animate-in slide-in-from-top-2">
                <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                <p className="text-amber-300 text-xs font-bold leading-relaxed">
                  {backendOnline === false ? 'Platform services are starting...' : error}
                </p>
                {backendOnline === false && (
                  <button
                    type="button"
                    className="ml-auto shrink-0 text-amber-600 hover:text-amber-400 transition-colors"
                    onClick={() => setError('')}
                  >
                    <RefreshCw className="w-3 h-3" />
                  </button>
                )}
              </div>
            )}

            {/* Submit */}
            <button
              type="submit"
              disabled={loading || backendOnline === false}
              className={`btn-gradient w-full justify-center text-lg py-5 mt-2 transition-all ${
                backendOnline === false ? 'opacity-50 cursor-not-allowed' : ''
              }`}
            >
              {loading ? (
                <Loader className="w-5 h-5 animate-spin" />
              ) : backendOnline === false ? (
                <span className="flex items-center gap-2">
                  <Loader className="w-4 h-4 animate-spin" /> Waiting for services…
                </span>
              ) : (
                <span className="flex items-center gap-2">
                  Initialize Dashboard <ArrowRight className="w-5 h-5" />
                </span>
              )}
            </button>
          </form>

          <div className="mt-10 text-center border-t border-white/5 pt-8">
            <p className="text-gray-600 font-bold text-sm">
              New to the forge?{' '}
              <Link to="/register" className="text-blue-400 hover:text-blue-300 font-black transition-colors ml-1">
                Establish Account
              </Link>
            </p>
          </div>
        </div>

        {/* Footer badges */}
        <div className="mt-10 flex flex-col items-center gap-3">
          <div className="flex items-center gap-2 text-gray-700 text-[10px] font-black uppercase tracking-[0.4em]">
            <Sparkles className="w-3 h-3 text-blue-500/50" /> Secure AI Infrastructure
          </div>
          <div className="flex items-center gap-2 text-emerald-500/30 text-[9px] font-black uppercase tracking-widest">
            <ShieldCheck className="w-3 h-3" /> Encrypted Endpoint
          </div>
          <Link
            to="/diagnostics"
            className="text-gray-700 hover:text-gray-500 text-[9px] uppercase tracking-widest font-black transition-colors"
          >
            System Diagnostics →
          </Link>
        </div>
      </div>
    </div>
  );
}
