import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Plane, Mail, Lock, User, Sparkles, ArrowRight } from 'lucide-react';
import { authApi } from '../services/api';

export default function Register() {
  const [formData, setFormData] = useState({ username: '', email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      console.log("Initiating account initialization...");
      await authApi.register(formData);
      console.log("Account initialized successfully. Redirecting to login.");
      navigate('/login');
    } catch (err) {
      console.error("Initialization failed:", err);
      setError(err.userMessage || 'Initialization failed. Deployment identifier may be taken.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0F1A] flex items-center justify-center relative overflow-hidden px-6">
      {/* Deep Space Background Effects */}
      <div className="absolute top-0 left-0 w-full h-full">
        <div className="absolute top-1/4 -right-20 w-[500px] h-[500px] bg-purple-600/10 rounded-full blur-[150px] animate-pulse" />
        <div className="absolute bottom-1/4 -left-20 w-[500px] h-[500px] bg-blue-600/10 rounded-full blur-[150px] animate-pulse delay-1000" />
      </div>
      
      <div className="w-full max-w-md relative z-10 animate-in fade-in zoom-in duration-1000">
        <div className="text-center mb-16">
          <div className="inline-flex items-center justify-center w-24 h-24 bg-gradient-to-br from-indigo-600 to-purple-700 rounded-[2.5rem] shadow-[0_20px_50px_rgba(139,92,246,0.3)] mb-10 animate-float">
            <Plane className="text-white w-12 h-12 rotate-45" />
          </div>
          <h1 className="text-6xl font-black tracking-tighter text-white mb-4 leading-tight">
            Start your <span className="accent-gradient italic">odyssey</span>
          </h1>
          <p className="text-gray-400 text-lg font-medium tracking-tight">Establish your credentials for the next era.</p>
        </div>

        <div className="glass-card rounded-[3.5rem] p-12 border-white/5 shadow-[0_40px_100px_rgba(0,0,0,0.8)] relative overflow-hidden">
          <div className="absolute -top-24 -left-24 w-48 h-48 bg-purple-500/10 rounded-full blur-3xl" />
          
          <form onSubmit={handleSubmit} className="space-y-8 relative z-10">
            <div className="space-y-3">
              <label className="text-[10px] font-black text-gray-500 uppercase tracking-[0.4em] ml-5">Codename</label>
              <div className="relative group">
                <User className="absolute left-6 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-600 group-focus-within:text-indigo-500 transition-colors" />
                <input
                  type="text"
                  required
                  className="input-premium pl-16 bg-white/[0.03] border-white/5 focus:bg-white/[0.07]"
                  placeholder="Operational username"
                  value={formData.username}
                  onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                />
              </div>
            </div>

            <div className="space-y-3">
              <label className="text-[10px] font-black text-gray-500 uppercase tracking-[0.4em] ml-5">Comm Channel</label>
              <div className="relative group">
                <Mail className="absolute left-6 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-600 group-focus-within:text-indigo-500 transition-colors" />
                <input
                  type="email"
                  required
                  className="input-premium pl-16 bg-white/[0.03] border-white/5 focus:bg-white/[0.07]"
                  placeholder="Email identifier"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                />
              </div>
            </div>

            <div className="space-y-3">
              <label className="text-[10px] font-black text-gray-500 uppercase tracking-[0.4em] ml-5">Security Key</label>
              <div className="relative group">
                <Lock className="absolute left-6 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-600 group-focus-within:text-indigo-500 transition-colors" />
                <input
                  type="password"
                  required
                  className="input-premium pl-16 bg-white/[0.03] border-white/5 focus:bg-white/[0.07]"
                  placeholder="••••••••"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                />
              </div>
            </div>

            {error && (
              <div className="p-5 bg-red-500/10 border border-red-500/20 rounded-2xl text-red-400 text-xs font-black text-center uppercase tracking-widest leading-relaxed">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="btn-gradient from-indigo-600 to-purple-700 hover:from-indigo-500 hover:to-purple-600 w-full justify-center text-xl py-6 mt-4 shadow-[0_15px_40px_rgba(139,92,246,0.2)]"
            >
              {loading ? (
                <div className="w-7 h-7 border-4 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <span className="flex items-center gap-3">Initialize Account <ArrowRight className="w-6 h-6" /></span>
              )}
            </button>
          </form>

          <div className="mt-12 text-center border-t border-white/5 pt-10">
            <p className="text-gray-500 font-bold text-sm">
              Already a traveler?{' '}
              <Link to="/login" className="text-indigo-400 hover:text-indigo-300 font-black transition-colors ml-1">
                Continue Journey
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
