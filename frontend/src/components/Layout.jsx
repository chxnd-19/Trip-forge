import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { Plane, Plus, LayoutDashboard, LogOut, Zap } from 'lucide-react';
import ServiceStatus from './ServiceStatus';

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  const handleLogout = () => {
    localStorage.removeItem('token');
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-[#0B0F1A] selection:bg-blue-500/30">
      <header className="sticky top-0 z-[60] bg-[#0B0F1A]/80 backdrop-blur-2xl border-b border-white/5">
        <div className="max-w-[1600px] mx-auto px-10 h-28 flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-5 group">
            <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-700 rounded-[1.5rem] flex items-center justify-center shadow-[0_15px_40px_rgba(59,130,246,0.3)] group-hover:scale-110 transition-all duration-700">
              <Plane className="text-white w-8 h-8 rotate-45" />
            </div>
            <div className="flex flex-col">
              <span className="text-3xl font-black tracking-tighter text-white italic leading-none">Trip<span className="accent-gradient">Forge</span></span>
              <span className="text-[10px] font-black uppercase text-gray-600 tracking-[0.5em] mt-1 ml-0.5">Intelligence Active</span>
            </div>
          </Link>
          
          <nav className="flex items-center gap-10">
            <Link 
              to="/dashboard" 
              className={`flex items-center gap-3 px-6 py-3 rounded-2xl text-sm font-black uppercase tracking-widest transition-all ${
                isActive('/dashboard') ? 'bg-blue-600/10 text-blue-400' : 'text-gray-500 hover:text-white'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" /> Dashboard
            </Link>
            <Link 
              to="/create" 
              className="flex items-center gap-3 px-10 py-5 bg-white/5 border border-white/10 text-white rounded-[1.5rem] text-xs font-black hover:border-blue-500 hover:bg-blue-600 hover:shadow-[0_0_30px_rgba(59,130,246,0.3)] transition-all uppercase tracking-widest"
            >
              <Plus className="w-4 h-4" /> New Forge
            </Link>
            <div className="h-10 w-[1px] bg-white/5 mx-2" />
            <button 
              onClick={handleLogout}
              className="w-16 h-16 flex items-center justify-center text-gray-600 hover:text-red-500 hover:bg-red-500/10 rounded-[1.5rem] transition-all"
              title="Deauthenticate"
            >
              <LogOut className="w-7 h-7" />
            </button>
          </nav>
        </div>
      </header>
      
      <main className="max-w-[1600px] mx-auto px-10 py-16 animate-in fade-in duration-1000">
        <Outlet />
      </main>
      
      <footer className="max-w-[1600px] mx-auto px-10 py-20 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-12">
        <div className="flex flex-col gap-3">
           <p className="text-gray-500 text-[10px] font-black uppercase tracking-[0.6em]">
             Core System Infrastructure: TF-AI v4.1.0-STABLE
           </p>
           <div className="flex items-center gap-2 text-gray-700 text-[8px] font-black uppercase tracking-[0.4em]">
             <Zap className="w-3 h-3 text-blue-500/50 fill-blue-500/20" /> Low Latency Cluster Synchronized
           </div>
           <ServiceStatus compact />
        </div>
        <div className="flex gap-12 text-[10px] font-black uppercase tracking-widest text-gray-700">
          <Link to="/diagnostics" className="hover:text-blue-400 cursor-pointer transition-colors">Diagnostics</Link>
          <span className="hover:text-blue-400 cursor-pointer transition-colors">Security</span>
          <span className="hover:text-blue-400 cursor-pointer transition-colors">Nodes</span>
        </div>
      </footer>
    </div>
  );
}
