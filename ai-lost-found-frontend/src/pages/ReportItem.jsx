import React, { useState } from 'react';
import { Send, Sparkles, Wand2, CheckCircle2 } from 'lucide-react';
import apiService from '../services/api';
import styles from './FormPage.module.css';

export default function ReportItem({ currentUser, onItemCreated }) {
  const [formData, setFormData] = useState({
    type: 'lost',
    item_name: '',
    description: '',
    location: '',
    date: new Date().toISOString().split('T')[0],
    category: '',
    subcategory: '',
    color: '',
    brand: '',
  });

  const [aiLoading, setAiLoading] = useState(false);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  const handleAICategorize = async () => {
    if (!formData.item_name || !formData.description) {
      setMessage({ type: 'error', text: 'Please enter Item Name and Description first for AI analysis.' });
      return;
    }
    setAiLoading(true);
    setMessage({ type: '', text: '' });
    try {
      const result = await apiService.categorizeItemAI({
        item_name: formData.item_name,
        description: formData.description,
      });
      setFormData((prev) => ({
        ...prev,
        category: result.category || prev.category,
        subcategory: result.subcategory || prev.subcategory,
        color: result.color || prev.color,
        brand: result.brand || prev.brand,
      }));
      setMessage({ type: 'success', text: 'AI Categorization completed successfully!' });
    } catch (err) {
      setMessage({ type: 'error', text: err.message || 'AI Categorization failed.' });
    } finally {
      setAiLoading(false);
    }
  };

  const handleAIImproveDescription = async () => {
    if (!formData.item_name || !formData.description) {
      setMessage({ type: 'error', text: 'Please enter Item Name and Description first for AI enhancement.' });
      return;
    }
    setAiLoading(true);
    setMessage({ type: '', text: '' });
    try {
      const result = await apiService.improveDescriptionAI({
        item_name: formData.item_name,
        description: formData.description,
      });
      setFormData((prev) => ({
        ...prev,
        description: result.improved_description || prev.description,
      }));
      setMessage({ type: 'success', text: 'Description enhanced using AI!' });
    } catch (err) {
      setMessage({ type: 'error', text: err.message || 'AI Enhancement failed.' });
    } finally {
      setAiLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ type: '', text: '' });

    if (!currentUser || !currentUser.id) {
      setMessage({ type: 'error', text: 'You must be logged in to submit a report.' });
      setLoading(false);
      return;
    }

    try {
      const payload = {
        ...formData,
        user_id: currentUser.id,
      };
      const createdItem = await apiService.createItem(payload);
      setMessage({ type: 'success', text: 'Item report created successfully!' });
      if (onItemCreated) onItemCreated(createdItem);
      // Reset form
      setFormData({
        type: 'lost',
        item_name: '',
        description: '',
        location: '',
        date: new Date().toISOString().split('T')[0],
        category: '',
        subcategory: '',
        color: '',
        brand: '',
      });
    } catch (err) {
      setMessage({ type: 'error', text: err.message || 'Failed to submit report.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        <h2 className={styles.title}>Submit Lost / Found Report</h2>
        <p className={styles.subtitle}>Fill in details to register an item report and trigger AI assistance</p>

        {message.text && (
          <div className={`${styles.message} ${styles[message.type]}`}>
            {message.text}
          </div>
        )}

        <form onSubmit={handleSubmit} className={styles.form}>
          <div className={styles.row}>
            <div className={styles.field}>
              <label className={styles.label}>Report Type</label>
              <select
                value={formData.type}
                onChange={(e) => setFormData({ ...formData, type: e.target.value })}
                className={styles.select}
              >
                <option value="lost">Lost Item</option>
                <option value="found">Found Item</option>
              </select>
            </div>

            <div className={styles.field}>
              <label className={styles.label}>Date Reported</label>
              <input
                type="date"
                required
                value={formData.date}
                onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                className={styles.input}
              />
            </div>
          </div>

          <div className={styles.field}>
            <label className={styles.label}>Item Name</label>
            <input
              type="text"
              required
              placeholder="e.g. Black HP Laptop Bag"
              value={formData.item_name}
              onChange={(e) => setFormData({ ...formData, item_name: e.target.value })}
              className={styles.input}
            />
          </div>

          <div className={styles.field}>
            <label className={styles.label}>Detailed Description</label>
            <textarea
              required
              placeholder="Describe the item, features, contents, or distinguishing details..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className={styles.textarea}
            />
            <div className={styles.aiBar}>
              <button
                type="button"
                onClick={handleAICategorize}
                disabled={aiLoading}
                className={styles.aiBtn}
              >
                <Sparkles size={14} />
                <span>AI Categorize</span>
              </button>

              <button
                type="button"
                onClick={handleAIImproveDescription}
                disabled={aiLoading}
                className={styles.aiBtn}
              >
                <Wand2 size={14} />
                <span>AI Enhance Description</span>
              </button>
            </div>
          </div>

          <div className={styles.field}>
            <label className={styles.label}>Location</label>
            <input
              type="text"
              required
              placeholder="e.g. College Library Desk 4"
              value={formData.location}
              onChange={(e) => setFormData({ ...formData, location: e.target.value })}
              className={styles.input}
            />
          </div>

          <div className={styles.row}>
            <div className={styles.field}>
              <label className={styles.label}>Category</label>
              <input
                type="text"
                placeholder="e.g. Electronics"
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                className={styles.input}
              />
            </div>

            <div className={styles.field}>
              <label className={styles.label}>Subcategory</label>
              <input
                type="text"
                placeholder="e.g. Laptop Bag"
                value={formData.subcategory}
                onChange={(e) => setFormData({ ...formData, subcategory: e.target.value })}
                className={styles.input}
              />
            </div>
          </div>

          <div className={styles.row}>
            <div className={styles.field}>
              <label className={styles.label}>Color</label>
              <input
                type="text"
                placeholder="e.g. Black"
                value={formData.color}
                onChange={(e) => setFormData({ ...formData, color: e.target.value })}
                className={styles.input}
              />
            </div>

            <div className={styles.field}>
              <label className={styles.label}>Brand</label>
              <input
                type="text"
                placeholder="e.g. HP"
                value={formData.brand}
                onChange={(e) => setFormData({ ...formData, brand: e.target.value })}
                className={styles.input}
              />
            </div>
          </div>

          <button type="submit" className={styles.submitBtn} disabled={loading}>
            <Send size={18} />
            <span>{loading ? 'Submitting Report...' : 'Submit Report'}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
