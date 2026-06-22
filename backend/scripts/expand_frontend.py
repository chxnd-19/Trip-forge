import os

pages_dir = "frontend/src/pages"
os.makedirs(pages_dir, exist_ok=True)

# 1. Login.jsx
login_code = """import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { PlaneTakeoff } from 'lucide-react';

export default function Login() {
  const navigate = useNavigate();
  const handleSubmit = (e) => {
    e.preventDefault();
    navigate('/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <div className="max-w-md w-full bg-white rounded-3xl shadow-xl p-8 border border-slate-100">
        <div className="flex flex-col items-center mb-8">
          <div className="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center mb-4 shadow-lg shadow-blue-200">
            <PlaneTakeoff className="text-white w-6 h-6" />
          </div>
          <h1 className="text-2xl font-black text-slate-900 tracking-tight">Welcome to TripForge</h1>
          <p className="text-slate-500 mt-2">Sign in to start your adventure</p>
        </div>
        
        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-2">Email Address</label>
            <input type="email" required className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all" placeholder="name@example.com" />
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-2">Password</label>
            <input type="password" required className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all" placeholder="••••••••" />
          </div>
          <button type="submit" className="w-full py-4 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg shadow-blue-200 transition-all transform active:scale-95">
            Sign In
          </button>
        </form>
        
        <p className="text-center text-slate-600 mt-8">
          Don't have an account? <Link to="/register" className="text-blue-600 font-bold hover:underline">Create one</Link>
        </p>
      </div>
    </div>
  );
}
"""
with open(f"{pages_dir}/Login.jsx", "w") as f: f.write(login_code)

# 2. Register.jsx
register_code = """import { useNavigate, Link } from 'react-router-dom';
import { PlaneTakeoff } from 'lucide-react';

export default function Register() {
  const navigate = useNavigate();
  const handleSubmit = (e) => {
    e.preventDefault();
    navigate('/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <div className="max-w-md w-full bg-white rounded-3xl shadow-xl p-8 border border-slate-100">
        <div className="flex flex-col items-center mb-8">
          <div className="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center mb-4 shadow-lg shadow-blue-200">
            <PlaneTakeoff className="text-white w-6 h-6" />
          </div>
          <h1 className="text-2xl font-black text-slate-900 tracking-tight">Join TripForge</h1>
          <p className="text-slate-500 mt-2">Create your account to start planning</p>
        </div>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Full Name</label>
            <input type="text" required className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none" placeholder="John Doe" />
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Email Address</label>
            <input type="email" required className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none" placeholder="name@example.com" />
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Password</label>
            <input type="password" required className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none" placeholder="••••••••" />
          </div>
          <button type="submit" className="w-full py-4 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg mt-4 transition-all">
            Get Started
          </button>
        </form>
        
        <p className="text-center text-slate-600 mt-8">
          Already have an account? <Link to="/" className="text-blue-600 font-bold hover:underline">Sign In</Link>
        </p>
      </div>
    </div>
  );
}
"""
with open(f"{pages_dir}/Register.jsx", "w") as f: f.write(register_code)

# 3. CreateTrip.jsx
create_trip_code = """import { useNavigate } from 'react-router-dom';
import { Calendar, MapPin, DollarSign, Users, Sparkles } from 'lucide-react';

export default function CreateTrip() {
  const navigate = useNavigate();
  const handleSubmit = (e) => {
    e.preventDefault();
    navigate('/dashboard');
  };

  return (
    <div className="max-w-2xl mx-auto py-12">
      <div className="mb-12">
        <h1 className="text-4xl font-black text-slate-900 tracking-tight">Plan Your Next Trip</h1>
        <p className="text-slate-500 mt-2 text-lg">Enter your details and let our AI forge the perfect itinerary.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8 bg-white p-8 rounded-3xl shadow-xl border border-slate-100">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="md:col-span-2">
            <label className="flex items-center gap-2 text-sm font-bold text-slate-700 mb-2">
              <MapPin className="w-4 h-4 text-blue-600" /> Destination
            </label>
            <input type="text" required className="w-full px-4 py-4 bg-slate-50 border border-slate-200 rounded-2xl outline-none focus:ring-2 focus:ring-blue-500" placeholder="e.g. Tokyo, Japan" />
          </div>
          
          <div>
            <label className="flex items-center gap-2 text-sm font-bold text-slate-700 mb-2">
              <Calendar className="w-4 h-4 text-blue-600" /> Start Date
            </label>
            <input type="date" required className="w-full px-4 py-4 bg-slate-50 border border-slate-200 rounded-2xl outline-none" />
          </div>
          
          <div>
            <label className="flex items-center gap-2 text-sm font-bold text-slate-700 mb-2">
              <Calendar className="w-4 h-4 text-blue-600" /> End Date
            </label>
            <input type="date" required className="w-full px-4 py-4 bg-slate-50 border border-slate-200 rounded-2xl outline-none" />
          </div>

          <div>
            <label className="flex items-center gap-2 text-sm font-bold text-slate-700 mb-2">
              <DollarSign className="w-4 h-4 text-blue-600" /> Budget (USD)
            </label>
            <input type="number" required className="w-full px-4 py-4 bg-slate-50 border border-slate-200 rounded-2xl outline-none" placeholder="2500" />
          </div>

          <div>
            <label className="flex items-center gap-2 text-sm font-bold text-slate-700 mb-2">
              <Users className="w-4 h-4 text-blue-600" /> Travelers
            </label>
            <select className="w-full px-4 py-4 bg-slate-50 border border-slate-200 rounded-2xl outline-none">
              <option>1 Traveler</option>
              <option selected>2 Travelers</option>
              <option>3 Travelers</option>
              <option>4+ Travelers</option>
            </select>
          </div>
        </div>

        <button type="submit" className="w-full py-5 bg-blue-600 hover:bg-blue-700 text-white font-black rounded-2xl flex items-center justify-center gap-2 shadow-2xl transition-all transform active:scale-[0.98]">
          <Sparkles className="w-5 h-5 text-yellow-400" /> Forge Itinerary
        </button>
      </form>
    </div>
  );
}
"""
with open(f"{pages_dir}/CreateTrip.jsx", "w") as f: f.write(create_trip_code)

# 4. Update App.jsx
app_code = """import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import CreateTrip from './pages/CreateTrip';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route element={<Layout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/create-trip" element={<CreateTrip />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
"""
with open("frontend/src/App.jsx", "w") as f: f.write(app_code)

# 5. Update Layout.jsx
layout_code = """import { Outlet, Link, useNavigate } from 'react-router-dom';
import { PlaneTakeoff, Plus, LayoutDashboard, LogOut } from 'lucide-react';

export default function Layout() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans">
      <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-3 group">
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-100 group-hover:scale-105 transition-transform">
              <PlaneTakeoff className="text-white w-5 h-5" />
            </div>
            <span className="text-xl font-black tracking-tight">TripForge</span>
          </Link>
          
          <nav className="flex items-center gap-4">
            <Link to="/dashboard" className="flex items-center gap-2 px-4 py-2 text-sm font-bold text-slate-600 hover:text-blue-600 transition-colors">
              <LayoutDashboard className="w-4 h-4" /> Dashboard
            </Link>
            <Link to="/create-trip" className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-xl text-sm font-bold hover:bg-blue-700 transition-all">
              <Plus className="w-4 h-4" /> New Trip
            </Link>
            <button 
              onClick={() => navigate('/')}
              className="w-10 h-10 flex items-center justify-center text-slate-400 hover:text-red-500 transition-colors"
              title="Logout"
            >
              <LogOut className="w-5 h-5" />
            </button>
          </nav>
        </div>
      </header>
      
      <main className="max-w-7xl mx-auto px-6 py-12">
        <Outlet />
      </main>
    </div>
  );
}
"""
with open("frontend/src/components/Layout.jsx", "w") as f: f.write(layout_code)

print("Frontend expansion complete.")
