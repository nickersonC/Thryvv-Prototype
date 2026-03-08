import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Overview from './pages/Overview.tsx';
import SentimentsInsights from './pages/SentimentsInsights.tsx';
import CommunityInsights from './pages/CommunityInsights.tsx';
import TrackerInsights from './pages/TrackerInsights.tsx';
import CoursesManagement from './pages/CoursesManagement.tsx';
import AIChat from './pages/AIChat.tsx';
import ManageUsers from './pages/ManageUsers.tsx';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  return (
    <Router>
      <div className="app-container">
        <Sidebar
          isOpen={sidebarOpen} 
          onClose={() => setSidebarOpen(false)} 
        />
        <main className="main-content">
          <Header onMenuClick={() => setSidebarOpen(prev => !prev)} />
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/sentiments" element={<SentimentsInsights />} />
            <Route path="/community" element={<CommunityInsights />} />
            <Route path="/tracker" element={<TrackerInsights />} />
            <Route path="/courses" element={<CoursesManagement />} />
            <Route path="/ai-chat" element={<AIChat />} />
            <Route path="/users" element={<ManageUsers />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
