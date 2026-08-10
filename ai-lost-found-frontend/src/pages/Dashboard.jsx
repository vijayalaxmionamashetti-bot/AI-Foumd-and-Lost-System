import React, { useState, useEffect } from 'react';
import { Package, Search, CheckCircle, AlertTriangle, Sparkles, PlusCircle } from 'lucide-react';
import apiService from '../services/api';
import styles from './Dashboard.module.css';

export default function Dashboard({ onNavigate }) {
  const [stats, setStats] = useState({
    total_items: 0,
    lost_items: 0,
    found_items: 0,
    active_items: 0,
    possible_matches: 0,
    claimed_items: 0,
    returned_items: 0,
    closed_items: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await apiService.getDashboardStats();
        setStats(data);
      } catch (err) {
        console.error('Failed to load dashboard stats:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  return (
    <div className={styles.dashboard}>
      <div className={styles.header}>
        <h1 className={styles.title}>System Overview</h1>
        <p className={styles.subtitle}>Real-time metrics for lost and found items & AI match status</p>
      </div>

      <div className={styles.statsGrid}>
        <div className={styles.statCard}>
          <div className={`${styles.iconWrapper} ${styles.iconTotal}`}>
            <Package size={24} />
          </div>
          <div className={styles.statContent}>
            <span className={styles.statValue}>{loading ? '...' : stats.total_items}</span>
            <span className={styles.statLabel}>Total Item Reports</span>
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={`${styles.iconWrapper} ${styles.iconLost}`}>
            <AlertTriangle size={24} />
          </div>
          <div className={styles.statContent}>
            <span className={styles.statValue}>{loading ? '...' : stats.lost_items}</span>
            <span className={styles.statLabel}>Lost Items</span>
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={`${styles.iconWrapper} ${styles.iconFound}`}>
            <CheckCircle size={24} />
          </div>
          <div className={styles.statContent}>
            <span className={styles.statValue}>{loading ? '...' : stats.found_items}</span>
            <span className={styles.statLabel}>Found Items</span>
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={`${styles.iconWrapper} ${styles.iconMatch}`}>
            <Sparkles size={24} />
          </div>
          <div className={styles.statContent}>
            <span className={styles.statValue}>{loading ? '...' : stats.possible_matches}</span>
            <span className={styles.statLabel}>Possible AI Matches</span>
          </div>
        </div>
      </div>

      <div className={styles.breakdownGrid}>
        <div className={styles.miniCard}>
          <div className={styles.miniValue}>{stats.active_items}</div>
          <div className={styles.miniLabel}>Active</div>
        </div>
        <div className={styles.miniCard}>
          <div className={styles.miniValue}>{stats.claimed_items}</div>
          <div className={styles.miniLabel}>Claimed</div>
        </div>
        <div className={styles.miniCard}>
          <div className={styles.miniValue}>{stats.returned_items}</div>
          <div className={styles.miniLabel}>Returned</div>
        </div>
        <div className={styles.miniCard}>
          <div className={styles.miniValue}>{stats.closed_items}</div>
          <div className={styles.miniLabel}>Closed</div>
        </div>
      </div>

      <div className={styles.quickActions}>
        <button
          onClick={() => onNavigate('report')}
          className={styles.actionBtn}
        >
          <PlusCircle size={18} />
          <span>Report Lost/Found Item</span>
        </button>

        <button
          onClick={() => onNavigate('items')}
          className={styles.actionBtn}
        >
          <Search size={18} />
          <span>Browse Item Directory</span>
        </button>

        <button
          onClick={() => onNavigate('ai-match')}
          className={styles.actionBtn}
        >
          <Sparkles size={18} />
          <span>Run AI Matching Portal</span>
        </button>
      </div>
    </div>
  );
}
