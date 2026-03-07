import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Overview from './pages/Overview';
import SentimentsInsights from './pages/SentimentsInsights';
import CommunityInsights from './pages/CommunityInsights';
import TrackerInsights from './pages/TrackerInsights';
import CoursesManagement from './pages/CoursesManagement';
import AIChat from './pages/AIChat';
import ManageUsers from './pages/ManageUsers';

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
