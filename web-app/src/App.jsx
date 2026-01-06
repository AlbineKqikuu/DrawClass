import React, { useState, useEffect, useRef } from 'react';
import { Video, VideoOff, Mic, MicOff, Share, Shield, Settings, Users, ArrowRight, Palette } from 'lucide-react';
import Classroom from './components/Classroom';
import './index.css';

function App() {
  const [inSession, setInSession] = useState(false);
  const [userName, setUserName] = useState('');
  const [isTeacher, setIsTeacher] = useState(true);

  if (!inSession) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen p-4 bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 text-white font-sans">
        <div className="max-w-md w-full bg-white/10 backdrop-blur-xl p-8 rounded-3xl border border-white/20 shadow-2xl">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-green-500 rounded-2xl shadow-lg shadow-green-500/50">
              <Palette size={32} />
            </div>
            <h1 className="text-3xl font-bold tracking-tight">Coloring Class</h1>
          </div>

          <p className="text-gray-300 mb-8 text-lg">
            Welcome to the AI Classroom! Ready to teach the kids how to color?
          </p>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-400 mb-2">Teacher Name</label>
              <input
                type="text"
                placeholder="Enter your name..."
                className="w-full bg-white/5 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500 transition-all"
                value={userName}
                onChange={(e) => setUserName(e.target.value)}
              />
            </div>

            <button
              onClick={() => setInSession(true)}
              className="w-full bg-green-500 hover:bg-green-400 text-white font-bold py-4 rounded-xl shadow-lg shadow-green-500/30 transition-all flex items-center justify-center gap-2 group"
            >
              Start Classroom
              <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <Classroom
      teacherName={userName || 'Teacher'}
      onExit={() => setInSession(false)}
    />
  );
}

export default App;
