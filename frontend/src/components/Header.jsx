import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import helpIcon from "../assets/vectors/help.svg";
import pulseIcon from "../assets/vectors/pulse.svg";
import settingsIcon from "../assets/vectors/settings.svg";
import { clearAuthSession } from '../services/api/client.api';

export default function Header({ onMenuClick }) {
  const navigate = useNavigate();
  const [settingsOpen, setSettingsOpen] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const handleOutsideClick = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setSettingsOpen(false);
      }
    };

    const handleEscape = (event) => {
      if (event.key === 'Escape') {
        setSettingsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleOutsideClick);
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('mousedown', handleOutsideClick);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  const handleLogout = () => {
    clearAuthSession();
    setSettingsOpen(false);
    navigate('/login', { replace: true });
  };

  const handleBack = () => {
    if (window.history.length > 1) {
      navigate(-1);
      return;
    }
    navigate('/');
  };

  return (
    <header className="header">
      <div className="header-left">
        <button className="hamburger-btn" onClick={onMenuClick}>
          <span /><span /><span />
        </button>
        <button className="back-button" onClick={handleBack} aria-label="Go back">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor">
            <path d="M12 4L6 10l6 6" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
        <h1 className="top-title">Dashboard</h1>
      </div>
      
      <div className="header-center">
        <div className="search-bar">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor">
            <circle cx="8" cy="8" r="6" strokeWidth="2"/>
            <path d="M13 13l4 4" strokeWidth="2" strokeLinecap="round"/>
          </svg>
          <input 
            type="text" 
            placeholder="Search for anything here..." 
          />
        </div>
      </div>
      
      <div className="header-right">
        <button className="icon-button">
          <img src={helpIcon} alt="Help" width="20" height="20" />
        </button>
        
        <button className="icon-button">
          <img src={pulseIcon} alt="Activity" width="20" height="20" />
        </button>
        
        <div className="settings-menu" ref={menuRef}>
          <button
            className="icon-button"
            type="button"
            aria-haspopup="menu"
            aria-expanded={settingsOpen}
            onClick={() => setSettingsOpen((prev) => !prev)}
          >
            <img src={settingsIcon} alt="Settings" width="20" height="20" />
          </button>

          {settingsOpen ? (
            <div className="settings-dropdown" role="menu">
              <button
                type="button"
                className="settings-dropdown-item"
                role="menuitem"
                onClick={handleLogout}
              >
                Logout
              </button>
            </div>
          ) : null}
        </div>
      </div>
    </header>
  );
}