/**
 * PHASE 7 — CreateTrip Page
 * Always renders. Handles Loading, Error, and Empty states explicitly.
 * Never returns null. Never shows a blank screen.
 */
import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  Calendar, Users, Sparkles, ArrowLeft, Target, AlertTriangle, Loader, WifiOff,
} from 'lucide-react';
import { tripApi } from '../services/api';
import LoadingOverlay from '../components/LoadingOverlay';
import ErrorBanner from '../components/ErrorBanner';
import BackendOfflineBanner from '../components/BackendOfflineBanner';
import ServiceStatus from '../components/ServiceStatus';

const INTERESTS = ['Culture', 'Food', 'Nature', 'Adventure', 'Shopping', 'Nightlife'];
const getToday = () => new Date().toISOString().split('T')[0];

// ─────────────────────────────────────────────
// Main component
// ─────────────────────────────────────────────

export default function CreateTrip() {
  const navigate = useNavigate();

  // Page state
  const [pageState, setPageState] = useState('idle'); // idle | loading | error | success
  const [error, setError] = useState(null);
  const [backendReady, setBackendReady] = useState(true); // optimistic

  // Form data
  const [formData, setFormData] = useState({
    destination: '',
    startDate: getToday(),
    endDate: '',
    budget: 2000,
    travelers: 2,
    interests: ['Culture', 'Food'],
  });
  const [formErrors, setFormErrors] = useState({});

  // Check backend availability on mount
  useEffect(() => {
    let cancelled = false;
    const apiBase = import.meta.env.VITE_API_URL || 'http://localhost:8080';

    const probe = async () => {
      try {
        const res = await fetch(`${apiBase}/actuator/health`, {
          signal: AbortSignal.timeout(3000),
        });
        if (!cancelled) setBackendReady(res.ok);
      } catch {
        if (!cancelled) setBackendReady(false);
      }
    };

    probe();
    const id = setInterval(probe, 5000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  const validate = () => {
    const errs = {};
    if (!formData.destination.trim()) errs.destination = 'Destination required.';
    if (!formData.startDate) errs.startDate = 'Departure date required.';
    if (!formData.endDate) errs.endDate = 'Return date required.';
    if (formData.endDate && formData.startDate && formData.endDate < formData.startDate) {
      errs.endDate = 'Return date must be after departure date.';
    }
    setFormErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setPageState('loading');
    setError(null);

    try {
      const response = await tripApi.createTrip(formData);
      setPageState('success');
      navigate(`/trip/${response.data.id}`);
    } catch (err) {
      setPageState('error');
      if (!err.response) {
        setError('Services are starting up. Please wait a moment and try again.');
      } else {
        setError(err.userMessage || 'Trip generation failed. Please try again.');
      }
    }
  };

  const handleRetry = () => {
    setPageState('idle');
    setError(null);
  };

  const toggleInterest = (interest) => {
    setFormData((prev) => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter((i) => i !== interest)
        : [...prev.interests, interest],
    }));
  };

  const isSubmitting = pageState === 'loading';

  // SAFETY: always render a full page — never null
  return (
    <div className="max-w-4xl mx-auto py-20 px-10 animate-in fade-in slide-in-from-bottom-10 duration-700 min-h-[600px]">
      {/* Back nav */}
      <button
        onClick={() => navigate('/dashboard')}
        className="mb-10 flex items-center gap-2 text-gray-500 hover:text-white transition-all font-black uppercase text-xs tracking-[0.3em] group"
      >
        <ArrowLeft className="w-4 h-4 group-hover:-translate-x-2 transition-transform" />
        Mission Control
      </button>

      {/* Heading */}
      <div className="mb-16 space-y-4">
        <h1 className="text-6xl font-black text-white tracking-tighter italic">
          Forge New <span className="accent-gradient">Odyssey</span>
        </h1>
        <p className="text-gray-400 text-xl font-medium max-w-2xl">
          Specify your operational parameters to architect the perfect travel matrix.
        </p>
      </div>

      {/* Banners */}
      {!backendReady && <BackendOfflineBanner />}

      {error && (
        <ErrorBanner
          message={error}
          onDismiss={handleRetry}
          onRetry={pageState === 'error' ? handleRetry : undefined}
        />
      )}

      {/* Form card */}
      <div className="glass-card rounded-[3.5rem] overflow-hidden relative border-white/10 shadow-[0_30px_100px_rgba(0,0,0,0.5)]">
        {isSubmitting && <LoadingOverlay />}

        <form onSubmit={handleSubmit} className="p-14 lg:p-20 space-y-14">

          {/* Destination */}
          <div className="space-y-4">
            <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
              Target Destination
            </label>
            <div className="relative">
              <Target className="absolute left-5 top-1/2 -translate-y-1/2 w-5 h-5 text-blue-500" />
              <input
                type="text"
                required
                value={formData.destination}
                onChange={(e) => setFormData({ ...formData, destination: e.target.value })}
                className="input-premium pl-14 text-xl font-black"
                placeholder="e.g. PARIS, TOKYO, GOA"
                disabled={isSubmitting}
              />
            </div>
            {formErrors.destination && (
              <p className="text-red-500 text-xs font-black uppercase ml-2 tracking-widest">
                {formErrors.destination}
              </p>
            )}
          </div>

          {/* Dates */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
            <div className="space-y-4">
              <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
                Departure Date
              </label>
              <div className="relative">
                <Calendar className="absolute left-5 top-1/2 -translate-y-1/2 w-4 h-4 text-blue-500" />
                <input
                  type="date"
                  required
                  value={formData.startDate}
                  onChange={(e) => setFormData({ ...formData, startDate: e.target.value })}
                  className="input-premium pl-14 font-black"
                  disabled={isSubmitting}
                />
              </div>
              {formErrors.startDate && (
                <p className="text-red-500 text-xs font-black uppercase ml-2 tracking-widest">
                  {formErrors.startDate}
                </p>
              )}
            </div>
            <div className="space-y-4">
              <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
                Return Date
              </label>
              <div className="relative">
                <Calendar className="absolute left-5 top-1/2 -translate-y-1/2 w-4 h-4 text-indigo-500" />
                <input
                  type="date"
                  required
                  value={formData.endDate}
                  onChange={(e) => setFormData({ ...formData, endDate: e.target.value })}
                  className="input-premium pl-14 font-black"
                  disabled={isSubmitting}
                />
              </div>
              {formErrors.endDate && (
                <p className="text-red-500 text-xs font-black uppercase ml-2 tracking-widest">
                  {formErrors.endDate}
                </p>
              )}
            </div>
          </div>

          {/* Budget & Travelers */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
            <div className="space-y-4">
              <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
                Budget (USD)
              </label>
              <input
                type="number"
                min="100"
                value={formData.budget}
                onChange={(e) => setFormData({ ...formData, budget: Number(e.target.value) })}
                className="input-premium text-xl font-black italic"
                disabled={isSubmitting}
              />
            </div>
            <div className="space-y-4">
              <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
                Participants
              </label>
              <div className="relative">
                <Users className="absolute left-5 top-1/2 -translate-y-1/2 w-4 h-4 text-blue-500" />
                <select
                  value={formData.travelers}
                  onChange={(e) => setFormData({ ...formData, travelers: Number(e.target.value) })}
                  className="input-premium pl-14 font-black uppercase tracking-widest appearance-none cursor-pointer"
                  disabled={isSubmitting}
                >
                  {[1, 2, 3, 4, 5, 6].map((n) => (
                    <option key={n} value={n} className="bg-[#111827]">
                      {n} Participant{n > 1 ? 's' : ''}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Interests */}
          <div className="space-y-6">
            <label className="text-xs font-black text-gray-500 uppercase tracking-[0.4em] ml-2">
              Experience Vectors
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              {INTERESTS.map((interest) => {
                const selected = formData.interests.includes(interest);
                return (
                  <button
                    key={interest}
                    type="button"
                    onClick={() => toggleInterest(interest)}
                    disabled={isSubmitting}
                    className={`px-6 py-4 rounded-2xl border-2 text-xs font-black transition-all duration-300 uppercase tracking-widest ${
                      selected
                        ? 'bg-blue-600/20 border-blue-600 text-blue-400 shadow-xl shadow-blue-500/10'
                        : 'bg-white/5 border-white/5 text-gray-500 hover:border-gray-700 hover:text-gray-300'
                    }`}
                  >
                    {interest}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={isSubmitting || !backendReady}
            className={`btn-gradient w-full justify-center text-xl py-7 mt-4 transition-all ${
              (!backendReady || isSubmitting) ? 'opacity-50 cursor-not-allowed' : ''
            }`}
          >
            {isSubmitting ? (
              <span className="flex items-center gap-3">
                <Loader className="w-5 h-5 animate-spin" /> Forging…
              </span>
            ) : !backendReady ? (
              <span className="flex items-center gap-3">
                <Loader className="w-5 h-5 animate-spin" /> Waiting for services…
              </span>
            ) : (
              <span className="flex items-center gap-3">
                Forge Odyssey <Sparkles className="w-6 h-6 text-yellow-400" />
              </span>
            )}
          </button>
        </form>
      </div>

      {/* Live System Diagnostics Link */}
      <div className="mt-12 text-center">
        <Link
          to="/diagnostics"
          className="text-gray-500 hover:text-white transition-colors text-xs font-black uppercase tracking-widest flex items-center justify-center gap-2"
        >
          <ServiceStatus compact={true} /> · View Detailed System Diagnostics →
        </Link>
      </div>
    </div>
  );
}
