import React, { useState, useEffect } from 'react';
import { RefreshCw, CheckCircle2, AlertCircle } from 'lucide-react';
import apiService from '../services/api';
import styles from './ConnectionStatus.module.css';

export default function ConnectionStatus() {
  const [status, setStatus] = useState({
    connected: false,
    database: 'checking...',
    aiService: 'checking...',
    loading: true,
  });

  const checkHealth = async () => {
    setStatus((prev) => ({ ...prev, loading: true }));
    try {
      const data = await apiService.getHealth();
      setStatus({
        connected: data.status === 'healthy',
        database: data.database || 'disconnected',
        aiService: data.ai_service || 'not_configured',
        loading: false,
      });
    } catch (err) {
      setStatus({
        connected: false,
        database: 'disconnected',
        aiService: 'unreachable',
        loading: false,
      });
    }
  };

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div
      className={`${styles.statusWrapper} ${
        status.connected ? styles.connected : styles.disconnected
      }`}
    >
      <div
        className={`${styles.dot} ${
          status.connected ? styles.dotConnected : styles.dotDisconnected
        }`}
      />
      <div className={styles.details}>
        <span>{status.connected ? 'Backend Online' : 'Backend Offline'}</span>
        <span className={styles.badge}>DB: {status.database}</span>
        <span className={styles.badge}>AI: {status.aiService}</span>
      </div>
      <button
        onClick={checkHealth}
        className={styles.refreshBtn}
        title="Check Server Status"
        disabled={status.loading}
      >
        <RefreshCw size={13} className={status.loading ? 'spin' : ''} />
      </button>
    </div>
  );
}
