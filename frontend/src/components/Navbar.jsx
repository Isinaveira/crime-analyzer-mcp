import React from 'react';
import { Bell, Settings, LogOut, Shield } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import '../components.css';

const Navbar = () => {
  const { logout, user } = useAuth();

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="navbar-content">
          <div className="navbar-brand">
            <div className="navbar-logo-bg">
                <Shield size={24} color="white" />
            </div>
            <span className="navbar-title">NYPD Intelligence</span>
          </div>
          
          <div className="navbar-actions">
            <button className="navbar-icon-btn">
              <Bell size={20} />
            </button>
            <button className="navbar-icon-btn">
              <Settings size={20} />
            </button>
            
            <div className="navbar-user">
              <div className="navbar-avatar">
                {user?.email?.charAt(0).toUpperCase() || 'A'}
              </div>
              <button onClick={logout} className="navbar-logout" title="Cerrar Sesión">
                <LogOut size={20} />
              </button>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
