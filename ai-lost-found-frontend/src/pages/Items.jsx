import React, { useState, useEffect } from 'react';
import { Search, Filter, Inbox } from 'lucide-react';
import apiService from '../services/api';
import ItemCard from '../components/ItemCard';
import styles from './ListPage.module.css';

export default function Items({ onFindMatchForTrackedItem }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    type: '',
    status: '',
    search: '',
  });

  const fetchItems = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filters.type) params.type = filters.type;
      if (filters.status) params.status = filters.status;
      if (filters.search) params.search = filters.search;

      const data = await apiService.getItems(params);
      setItems(data);
    } catch (err) {
      console.error('Failed to fetch items:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchItems();
  }, [filters.type, filters.status]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchItems();
  };

  const handleStatusChange = async (itemId, newStatus) => {
    try {
      await apiService.updateItemStatus(itemId, newStatus);
      setItems((prev) =>
        prev.map((item) => (item.id === itemId ? { ...item, status: newStatus } : item))
      );
    } catch (err) {
      alert(err.message || 'Failed to update status');
    }
  };

  const handleDeleteItem = async (itemId) => {
    if (!window.confirm('Are you sure you want to delete this report?')) return;
    try {
      await apiService.deleteItem(itemId);
      setItems((prev) => prev.filter((item) => item.id !== itemId));
    } catch (err) {
      alert(err.message || 'Failed to delete item');
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>Item Directory</h1>
        <p className={styles.subtitle}>Browse, search, and filter all registered lost & found reports</p>
      </div>

      <div className={styles.filterBar}>
        <form onSubmit={handleSearchSubmit} className={styles.searchBox}>
          <Search size={18} className={styles.searchIcon} />
          <input
            type="text"
            placeholder="Search by keyword, item name, or description..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className={styles.searchInput}
          />
        </form>

        <select
          value={filters.type}
          onChange={(e) => setFilters({ ...filters, type: e.target.value })}
          className={styles.selectFilter}
        >
          <option value="">All Types (Lost & Found)</option>
          <option value="lost">Lost Only</option>
          <option value="found">Found Only</option>
        </select>

        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          className={styles.selectFilter}
        >
          <option value="">All Statuses</option>
          <option value="active">Active</option>
          <option value="possible_match">Possible Match</option>
          <option value="claimed">Claimed</option>
          <option value="returned">Returned</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#94a3b8' }}>
          Loading items...
        </div>
      ) : items.length === 0 ? (
        <div className={styles.emptyState}>
          <Inbox size={40} className={styles.emptyIcon} />
          <h3 className={styles.emptyTitle}>No Item Reports Found</h3>
          <p>Try adjusting your search criteria or register a new report.</p>
        </div>
      ) : (
        <div className={styles.grid}>
          {items.map((item) => (
            <ItemCard
              key={item.id}
              item={item}
              onStatusChange={handleStatusChange}
              onDelete={handleDeleteItem}
              onFindMatch={onFindMatchForTrackedItem}
            />
          ))}
        </div>
      )}
    </div>
  );
}
