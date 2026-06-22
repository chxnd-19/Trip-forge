import os
import json

base_dir = "frontend"

os.makedirs(f"{base_dir}/src/components", exist_ok=True)
os.makedirs(f"{base_dir}/src/pages", exist_ok=True)

package_json = {
  "name": "tripforge-frontend",
  "private": True,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint . --ext js,jsx --report-unused-disable-directives --max-warnings 0",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.22.3",
    "lucide-react": "^0.365.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.66",
    "@types/react-dom": "^18.2.22",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.19",
    "eslint": "^8.57.0",
    "eslint-plugin-react": "^7.34.1",
    "eslint-plugin-react-hooks": "^4.6.0",
    "eslint-plugin-react-refresh": "^0.4.6",
    "postcss": "^8.4.38",
    "tailwindcss": "^3.4.3",
    "vite": "^5.2.0"
  }
}

with open(f"{base_dir}/package.json", "w") as f:
    json.dump(package_json, f, indent=2)

vite_config = """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
"""
with open(f"{base_dir}/vite.config.js", "w") as f: f.write(vite_config)

tailwind_config = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
"""
with open(f"{base_dir}/tailwind.config.js", "w") as f: f.write(tailwind_config)

postcss_config = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""
with open(f"{base_dir}/postcss.config.js", "w") as f: f.write(postcss_config)

index_html = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>TripForge - AI Travel Planner</title>
  </head>
  <body class="bg-gray-50 text-gray-900">
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""
with open(f"{base_dir}/index.html", "w") as f: f.write(index_html)

index_css = """@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  font-family: 'Inter', sans-serif;
}
"""
with open(f"{base_dir}/src/index.css", "w") as f: f.write(index_css)

main_jsx = """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
"""
with open(f"{base_dir}/src/main.jsx", "w") as f: f.write(main_jsx)

app_jsx = """import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
"""
with open(f"{base_dir}/src/App.jsx", "w") as f: f.write(app_jsx)

layout_jsx = """import { Link } from 'react-router-dom';
import { PlaneTakeoff, User } from 'lucide-react';

export default function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2">
            <PlaneTakeoff className="h-8 w-8 text-blue-600" />
            <span className="text-xl font-bold tracking-tight text-slate-900">TripForge</span>
          </Link>
          <nav>
            <button className="flex items-center gap-2 p-2 rounded-full hover:bg-slate-100 transition-colors">
              <User className="h-5 w-5 text-slate-600" />
            </button>
          </nav>
        </div>
      </header>
      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  );
}
"""
with open(f"{base_dir}/src/components/Layout.jsx", "w") as f: f.write(layout_jsx)

hotel_card_jsx = """import { Star, MapPin, RefreshCcw } from 'lucide-react';

export default function HotelCard({ hotel }) {
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden hover:shadow-md transition-shadow group relative">
      <div className="h-48 bg-slate-200 overflow-hidden relative">
        <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 to-transparent z-10"></div>
        <img src={hotel.image} alt={hotel.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
        <div className="absolute bottom-3 left-3 z-20 flex items-center gap-1 text-white">
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            <span className="font-semibold">{hotel.rating}</span>
        </div>
      </div>
      <div className="p-5">
        <h3 className="font-bold text-lg text-slate-900 mb-1 line-clamp-1">{hotel.name}</h3>
        <div className="flex items-center gap-1 text-slate-500 text-sm mb-4">
          <MapPin className="h-4 w-4" />
          <span>{hotel.distance} from center</span>
        </div>
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-100">
          <div>
            <p className="text-xs text-slate-500 uppercase tracking-wider font-medium">Per Night</p>
            <p className="text-xl font-bold text-slate-900">${hotel.price}</p>
          </div>
          <button className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-sm font-medium transition-colors">
            <RefreshCcw className="h-4 w-4" />
            Change
          </button>
        </div>
      </div>
    </div>
  );
}
"""
with open(f"{base_dir}/src/components/HotelCard.jsx", "w") as f: f.write(hotel_card_jsx)

itinerary_card_jsx = """import { Clock, Map } from 'lucide-react';

export default function ItineraryCard({ day, activities }) {
  return (
    <div className="mb-8">
      <h3 className="text-lg font-bold text-slate-900 mb-4 sticky top-16 bg-slate-50 py-2 z-10">Day {day}</h3>
      <div className="space-y-4 relative before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-slate-300 before:to-transparent">
        {activities.map((activity, index) => (
          <div key={index} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
            <div className="flex items-center justify-center w-10 h-10 rounded-full border-4 border-white bg-blue-100 text-blue-600 shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 z-10">
              <Map className="w-4 h-4" />
            </div>
            <div className="w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <div className="flex items-center gap-2 mb-1">
                <Clock className="w-4 h-4 text-slate-400" />
                <time className="text-sm font-medium text-slate-500">{activity.time}</time>
              </div>
              <h4 className="font-bold text-slate-900">{activity.title}</h4>
              <p className="text-sm text-slate-600 mt-1">{activity.description}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
"""
with open(f"{base_dir}/src/components/ItineraryCard.jsx", "w") as f: f.write(itinerary_card_jsx)

dashboard_jsx = """import HotelCard from '../components/HotelCard';
import ItineraryCard from '../components/ItineraryCard';

export default function Dashboard() {
  const dummyHotel = {
    name: "The Ritz-Carlton, Tokyo",
    image: "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
    rating: 4.8,
    distance: "0.5 miles",
    price: 450
  };

  const dummyActivities = [
    { time: "09:00 AM", title: "Tsukiji Outer Market", description: "Explore the bustling market and enjoy fresh sushi." },
    { time: "01:00 PM", title: "Meiji Shrine", description: "Visit the serene Shinto shrine in Shibuya." },
    { time: "06:00 PM", title: "Shibuya Crossing", description: "Experience the world's busiest pedestrian crossing." }
  ];

  return (
    <div className="space-y-12">
      <section>
        <div className="flex items-end justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Your Tokyo Trip</h1>
            <p className="text-slate-500 mt-1">Oct 12 - Oct 18 • 2 Travelers</p>
          </div>
        </div>
        
        <h2 className="text-xl font-bold text-slate-900 mb-4">Recommended Stay</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <HotelCard hotel={dummyHotel} />
        </div>
      </section>

      <section>
        <h2 className="text-xl font-bold text-slate-900 mb-6">Itinerary</h2>
        <div className="max-w-3xl">
          <ItineraryCard day={1} activities={dummyActivities} />
        </div>
      </section>
    </div>
  );
}
"""
with open(f"{base_dir}/src/pages/Dashboard.jsx", "w") as f: f.write(dashboard_jsx)

dockerfile_content = """FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
with open(f"{base_dir}/Dockerfile", "w") as f: f.write(dockerfile_content)

print("React UI generated successfully.")
