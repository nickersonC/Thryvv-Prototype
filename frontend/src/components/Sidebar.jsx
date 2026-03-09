import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import logoIcon from "../assets/vectors/logo.svg";
import overviewIcon from "../assets/vectors/overview.svg";
import calendarIcon from "../assets/vectors/calendar.svg";
import communityIcon from "../assets/vectors/community.svg";
import physicalIcon from "../assets/vectors/tracker.svg";
import coursesIcon from "../assets/vectors/course.svg";
import chatIcon from "../assets/vectors/chatbot.svg";
import usersIcon from "../assets/vectors/users.svg";

export default function Sidebar({ isOpen, onClose }) {
  const location = useLocation();
  
  const navItems = [
    { icon: overviewIcon, label: 'Overview', path: '/', hasArrow: true },
    { icon: calendarIcon, label: 'Sentiments Insights', path: '/sentiments' },
    { icon: communityIcon, label: 'Community Insights', path: '/community' },
    { icon: physicalIcon, label: 'Physical Insights', path: '/physical' },
    { icon: coursesIcon, label: 'Courses Management', path: '/courses' },
    { icon: chatIcon, label: 'AI chat', path: '/ai-chat' },
    { icon: usersIcon, label: 'Manage Users', path: '/users' },
  ];

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <>
      {isOpen && <div className="sidebar-overlay" onClick={onClose} />}
      
      <aside className={`sidebar ${isOpen ? 'sidebar--open' : ''}`}>
        <div className="logo">
          <img src={logoIcon} alt="Thrivv Logo" className="logo-icon" />
        </div>

        <nav className="sidebar-nav">
          <div className="nav-section">
            <span className="nav-label">MAIN</span>
            {navItems.map((item, index) => (
              <Link
                key={index}
                to={item.path}
                className={`nav-item ${isActive(item.path) ? 'active' : ''}`}
                onClick={onClose}
              >
                <span className="nav-icon">
                  <img src={item.icon} alt="" width="20" height="20" />
                </span>
                <span>{item.label}</span>
                {item.hasArrow && <span className="nav-arrow">›</span>}
              </Link>
            ))}
          </div>
        </nav>

        <div className="sidebar-footer">
          <div className="user-profile">
            <img src={communityIcon} alt="User" className="user-avatar" />
            <div className="user-info">
              <div className="user-name">Alex Chen</div>
              <div className="user-role">HR Director</div>
            </div>
            <button className="user-menu-toggle">›</button>
          </div>
        </div>
      </aside>
    </>
  );
}
