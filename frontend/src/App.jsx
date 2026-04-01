import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './styles/index.css';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Login from './components/Login';
import Overview from './pages/Overview';
import SentimentsInsights from './pages/SentimentsInsights';
import CommunityInsights from './pages/CommunityInsights';
import PhysicalInsights from './pages/PhysicalInsights';
import CoursesManagement from './pages/CoursesManagement';
import AIChat from './pages/AIChat';
import ManageUsers from './pages/ManageUsers';
import DevPreview from './pages/DevPreview'; // ONLY FOR DISPLAY TO BE REMOVED

const isAuthenticated = () => {
  const token = localStorage.getItem('token');
  const companyId = localStorage.getItem('companyId');
  return Boolean(token && companyId);
};

const ProtectedRoute = ({ children }) => {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

const DashboardLayout = ({ sidebarOpen, setSidebarOpen }) => (
  <div className="app-container">
    <Sidebar
      isOpen={sidebarOpen}
      onClose={() => setSidebarOpen(false)}
    />
    <main className="main-content">
      <Header onMenuClick={() => setSidebarOpen((prev) => !prev)} />
      <Routes>
        <Route path="/" element={<Overview />} />
        <Route path="/sentiments" element={<SentimentsInsights />} />
        <Route path="/community" element={<CommunityInsights />} />
        <Route path="/physical" element={<PhysicalInsights />} />
        <Route path="/courses" element={<CoursesManagement />} />
        <Route path="/ai-chat" element={<AIChat />} />
        <Route path="/users" element={<ManageUsers />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </main>
  </div>
);

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  return (
    <Router>
      <Routes>
        <Route
          path="/login"
          element={isAuthenticated() ? <Navigate to="/" replace /> : <Login />}
        />
        <Route path="/dev" element={<DevPreview />} /> // ONLY FOR DISPLAY TO BE REMOVED

        <Route
          path="*"
          element={(
            <ProtectedRoute>
              <DashboardLayout sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen} />
            </ProtectedRoute>
          )}
        />
      </Routes>
    </Router>
  );
}

export default App;
