import React from 'react';
import { MapPin, Calendar, Tag, Sparkles, Trash2, Search } from 'lucide-react';
import styles from './ItemCard.module.css';

export default function ItemCard({ item, onStatusChange, onDelete, onFindMatch }) {
  const isLost = item.type === 'lost';

  return (
    <div className={styles.card}>
      <div className={styles.cardHeader}>
        <span
          className={`${styles.typeBadge} ${
            isLost ? styles.lostBadge : styles.foundBadge
          }`}
        >
          {item.type}
        </span>
        <select
          value={item.status}
          onChange={(e) => onStatusChange && onStatusChange(item.id, e.target.value)}
          className={styles.statusSelect}
        >
          <option value="active">Active</option>
          <option value="possible_match">Possible Match</option>
          <option value="claimed">Claimed</option>
          <option value="returned">Returned</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      <div>
        <h3 className={styles.itemName}>{item.item_name}</h3>
        <p className={styles.description}>{item.description}</p>
      </div>

      <div className={styles.metaGrid}>
        <div className={styles.metaItem} title={item.location}>
          <MapPin size={14} />
          <span>{item.location}</span>
        </div>
        <div className={styles.metaItem}>
          <Calendar size={14} />
          <span>{item.date}</span>
        </div>
        {item.category && (
          <div className={styles.metaItem}>
            <Tag size={14} />
            <span>{item.category}</span>
          </div>
        )}
        {item.brand && (
          <div className={styles.metaItem}>
            <Sparkles size={14} />
            <span>{item.brand}</span>
          </div>
        )}
      </div>

      {(item.color || item.subcategory) && (
        <div className={styles.tagRow}>
          {item.subcategory && <span className={styles.pill}>{item.subcategory}</span>}
          {item.color && <span className={styles.pill}>{item.color}</span>}
        </div>
      )}

      <div className={styles.cardFooter}>
        {onFindMatch && (
          <button
            onClick={() => onFindMatch(item)}
            className={styles.matchBtn}
          >
            <Search size={13} />
            <span>AI Matches</span>
          </button>
        )}
        {onDelete && (
          <button
            onClick={() => onDelete(item.id)}
            className={styles.deleteBtn}
            title="Delete Report"
          >
            <Trash2 size={15} />
          </button>
        )}
      </div>
    </div>
  );
}
