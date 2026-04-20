import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { MapPin, Utensils, Bath, LogOut, Activity, Eye, Play } from 'lucide-react';
import Map from './components/Map';
import AIRecommendation from './components/AIRecommendation';

const API_BASE = '/api';

function App() {
  const [zones, setZones] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [isPredicted, setIsPredicted] = useState(false);
  const [selectedZone, setSelectedZone] = useState('1');
  const [intent, setIntent] = useState('food');
  const [route, setRoute] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [eventPhase, setEventPhase] = useState('PRE_GAME');

  const fetchData = async () => {
    try {
      const densityRes = await axios.get(`${API_BASE}/density`);
      setZones(densityRes.data.data);
      setEventPhase(densityRes.data.event_phase);

      const predictionRes = await axios.get(`${API_BASE}/prediction`);
      setPredictions(predictionRes.data.data);

      const recRes = await axios.post(`${API_BASE}/ai-recommendation`);
      setRecommendation(recRes.data.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      app.logger?.error(`Data fetch failed: ${error.message}`);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleRoute = async (newIntent) => {
    setIntent(newIntent);
    try {
      const res = await axios.post(`${API_BASE}/route`, {
        start_id: selectedZone,
        intent: newIntent
      });
      setRoute(res.data.data.route);
    } catch (error) {
      console.error('Error finding route:', error);
      setRoute(null);
    }
  };

  const handlePhaseChange = async (newPhase) => {
    try {
      await axios.post(`${API_BASE}/event-phase`, { phase: newPhase });
      setEventPhase(newPhase);
      fetchData();
    } catch (error) {
      console.error('Error changing phase:', error);
    }
  };

  return (
    <div className="flex flex-col min-h-screen w-screen bg-[#0f172a] text-white overflow-y-auto font-sans">
      {/* Top Header/Controls */}
      <header className="p-8 flex items-center justify-between z-20">
        <div className="flex items-center gap-4">
          <div className="glass p-3 rounded-2xl">
            <Activity className="text-blue-400" />
          </div>
          <div>
            <h1 className="text-2xl font-black tracking-tight">CrowdFlow</h1>
            <p className="text-xs text-white/40 uppercase tracking-widest font-bold">{eventPhase}</p>
          </div>
        </div>

        {/* Intent Selector */}
        <div className="glass flex p-1.5 rounded-2xl gap-1">
          {[
            { id: 'food', icon: <Utensils size={18} />, label: 'Food' },
            { id: 'restroom', icon: <Bath size={18} />, label: 'Restroom' },
            { id: 'exit', icon: <LogOut size={18} />, label: 'Exit' },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => handleRoute(item.id)}
              className={`flex items-center gap-2 px-6 py-2.5 rounded-xl transition-all font-bold text-sm
                ${intent === item.id ? 'bg-white text-slate-900 shadow-xl' : 'hover:bg-white/10 text-white/60'}
              `}
            >
              {item.icon} {item.label}
            </button>
          ))}
        </div>

        {/* Live/Predicted Toggle */}
        <div className="flex items-center gap-3">
          <span className={`text-xs font-bold uppercase tracking-wider ${!isPredicted ? 'text-white' : 'text-white/40'}`}>Live</span>
          <button
            onClick={() => setIsPredicted(!isPredicted)}
            className={`relative w-14 h-8 rounded-full transition-colors duration-300 ${isPredicted ? 'bg-blue-600' : 'bg-white/20'}`}
          >
            <div className={`absolute top-1 left-1 w-6 h-6 bg-white rounded-full transition-transform duration-300 ${isPredicted ? 'translate-x-6' : ''}`} />
          </button>
          <span className={`text-xs font-bold uppercase tracking-wider ${isPredicted ? 'text-white' : 'text-white/40'}`}>Predicted</span>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 flex gap-8 p-8 relative">
        {/* Stadium Map */}
        <div className="flex-1 glass rounded-[40px] flex flex-col relative overflow-hidden">
          <div className="absolute top-8 left-8 p-1 px-3 glass rounded-lg text-[10px] font-bold uppercase tracking-wider text-white/60">
            Stadium Heatmap
          </div>

          <Map
            zones={zones}
            predictions={predictions}
            isPredicted={isPredicted}
            selectedZone={selectedZone}
            onZoneClick={setSelectedZone}
            route={route}
          />

          {/* Quick Phase Controls (For Demo) */}
          <div className="absolute bottom-6 left-1/2 -translate-x-1/2 glass flex p-1 rounded-xl">
            {['PRE_GAME', 'IN_GAME', 'HALFTIME', 'POST_GAME'].map(phase => (
              <button
                key={phase}
                onClick={() => handlePhaseChange(phase)}
                className={`px-3 py-1 text-[9px] font-bold rounded-lg transition-colors ${eventPhase === phase ? 'bg-white/20 text-white' : 'text-white/30 hover:text-white/50'}`}
              >
                {phase}
              </button>
            ))}
          </div>
        </div>

        {/* Right Sidebar */}
        <div className="w-80 flex flex-col gap-6 mr-8">
          <AIRecommendation recommendation={recommendation} />
        </div>
      </main>
    </div>
  );
}

export default App;
