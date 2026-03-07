import React from 'react';
import helpIcon from "../assets/vectors/help.svg";
import pulseIcon from "../assets/vectors/pulse.svg";
import settingsIcon from "../assets/vectors/settings.svg";

export default function Header({ onMenuClick }) {
  return (
    <header className="header">
      <div className="header-left">
        <button className="hamburger-btn" onClick={onMenuClick}>
          <span /><span /><span />
        </button>
        <button className="back-button">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor">
            <path d="M12 4L6 10l6 6" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
        <h1 className="page-title">Dashboard</h1>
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
        
        <button className="icon-button">
          <img src={settingsIcon} alt="Settings" width="20" height="20" />
        </button>
      </div>
    </header>
  );
}