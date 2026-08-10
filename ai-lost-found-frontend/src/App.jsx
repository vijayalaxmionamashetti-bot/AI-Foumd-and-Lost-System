import React, { useState, useEffect } from 'react';
import { LayoutDashboard, PlusCircle, Search, Sparkles, LogOut, User, ShieldCheck } from 'lucide-react';
import ConnectionStatus from './components/ConnectionStatus';
import Dashboard from './pages/Dashboard';
import ReportItem from './pages/ReportItem';
import Items from './pages/Items';
import AIMatch from './pages/AIMatch';
import Login from './pages/Login';
import Register from './pages/Register';
import styles from './App.module.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [currentUser, setCurrentUser] = useState(null);
  const [authView, setAuthView] = useState('login'); // 'login' | 'register'
  const [selectedMatchItem, setSelectedMatchItem] = useState(null);

  // Restore session from localStorage
  useEffect(() => {
    const savedUser = localStorage.getItem('ai_lost_found_user');
    if (savedUser) {
      try {
        setCurrentUser(JSON.parse(savedUser));
      } catch (e) {
        localStorage.removeItem('ai_lost_found_user');
      }
    }
  }, []);

  const handleLoginSuccess = (user) => {
    setCurrentUser(user);
    localStorage.setItem('ai_lost_found_user', JSON.stringify(user));
  };

  const handleLogout = () => {
    setCurrentUser(null);
    localStorage.removeItem('ai_lost_found_user');
  };

  const handleTrackMatch = (item) => {
    setSelectedMatchItem(item);
    setActiveTab('ai-match');
  };

  return (
    <div className={styles.app}>
      <header className={styles.navbar}>
        <div className={styles.navContainer}>
          <div className={styles.brand} onClick={() => setActiveTab('dashboard')}>
            <Sparkles className={styles.brandIcon} size={24} />
            <div className={styles.brandText}>
              Smart <span>Lost & Found</span>
            </div>
          </div>

          <nav className={styles.navLinks}>
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`${styles.navBtn} ${activeTab === 'dashboard' ? styles.activeNavBtn : ''}`}
            >
              <LayoutDashboard size={16} />
              <span>Dashboard</span>
            </button>

            <button
              onClick={() => setActiveTab('items')}
              className={`${styles.navBtn} ${activeTab === 'items' ? styles.activeNavBtn : ''}`}
            >
              <Search size={16} />
              <span>Directory</span>
            </button>

            <button
              onClick={() => setActiveTab('report')}
              className={`${styles.navBtn} ${activeTab === 'report' ? styles.activeNavBtn : ''}`}
            >
              <PlusCircle size={16} />
              <span>Report Item</span>
            </button>

            <button
              onClick={() => {
                setSelectedMatchItem(null);
                setActiveTab('ai-match');
              }}
              className={`${styles.navBtn} ${activeTab === 'ai-match' ? styles.activeNavBtn : ''}`}
            >
              <Sparkles size={16} />
              <span>AI Match Portal</span>
            </button>
          </nav>

          <div className={styles.navRight}>
            <ConnectionStatus />

            {currentUser ? (
              <div className={styles.userMenu}>
                <User size={15} color="#818cf8" />
                <span className={styles.userName}>{currentUser.name}</span>
                <button onClick={handleLogout} className={styles.logoutBtn} title="Sign Out">
                  <LogOut size={16} />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setActiveTab('auth')}
                className={styles.navBtn}
              >
                <User size={16} />
                <span>Sign In</span>
              </button>
            )}
          </div>
        </div>
      </header>

      <main className={styles.mainContent}>
        {!currentUser && activeTab === 'auth' ? (
          authView === 'login' ? (
            <Login
              onLoginSuccess={(user) => {
                handleLoginSuccess(user);
                setActiveTab('dashboard');
              }}
              onSwitchToRegister={() => setAuthView('register')}
            />
          ) : (
            <Register
              onRegisterSuccess={(user) => {
                handleLoginSuccess(user);
                setActiveTab('dashboard');
              }}
              onSwitchToLogin={() => setAuthView('login')}
            />
          )
        ) : (
          <>
            {activeTab === 'dashboard' && <Dashboard onNavigate={(tab) => setActiveTab(tab)} />}
            {activeTab === 'report' && (
              <ReportItem
                currentUser={currentUser}
                onItemCreated={() => setActiveTab('items')}
              />
            )}
            {activeTab === 'items' && <Items onFindMatchForTrackedItem={handleTrackMatch} />}
            {activeTab === 'ai-match' && <AIMatch initialSelectedItem={selectedMatchItem} />}
          </>
        )}
      </main>

      <footer className={styles.footer}>
        <p>AI-Powered Smart Lost & Found System © 2026 — FastAPI + MongoDB Atlas + OpenRouter AI</p>
      </footer>
    </div>
  );
}
