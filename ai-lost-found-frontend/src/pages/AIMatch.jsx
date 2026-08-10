import React, { useState, useEffect } from 'react';
import { Sparkles, Search, CheckCircle, AlertTriangle, ArrowRight, Trash2 } from 'lucide-react';
import apiService from '../services/api';
import styles from './ListPage.module.css';

export default function AIMatch({ initialSelectedItem }) {
  const [lostItems, setLostItems] = useState([]);
  const [foundItems, setFoundItems] = useState([]);
  const [selectedLostId, setSelectedLostId] = useState('');
  const [selectedFoundId, setSelectedFoundId] = useState('');
  
  const [targetItemForAuto, setTargetItemForAuto] = useState(initialSelectedItem ? initialSelectedItem.id : '');
  const [autoMatches, setAutoMatches] = useState([]);
  const [autoLoading, setAutoLoading] = useState(false);

  const [matchResult, setMatchResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [savedMatches, setSavedMatches] = useState([]);
  const [error, setError] = useState('');

  // Load items and saved matches
  const loadData = async () => {
    try {
      const lost = await apiService.getItems({ type: 'lost' });
      const found = await apiService.getItems({ type: 'found' });
      setLostItems(lost);
      setFoundItems(found);

      const history = await apiService.getMatches();
      setSavedMatches(history);
    } catch (err) {
      console.error('Failed to load matching data:', err);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (initialSelectedItem) {
      setTargetItemForAuto(initialSelectedItem.id);
      handleAutoMatch(initialSelectedItem.id);
    }
  }, [initialSelectedItem]);

  const handlePairMatch = async (e) => {
    e.preventDefault();
    if (!selectedLostId || !selectedFoundId) {
      setError('Please select both a Lost Item and a Found Item.');
      return;
    }
    setError('');
    setLoading(true);
    setMatchResult(null);

    try {
      const result = await apiService.matchItemsAI({
        lost_item_id: selectedLostId,
        found_item_id: selectedFoundId,
      });
      setMatchResult(result);
      loadData(); // Refresh history & items
    } catch (err) {
      setError(err.message || 'AI Match calculation failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleAutoMatch = async (itemId) => {
    const idToUse = itemId || targetItemForAuto;
    if (!idToUse) {
      setError('Please select an item for automatic match search.');
      return;
    }
    setError('');
    setAutoLoading(true);
    setAutoMatches([]);

    try {
      const res = await apiService.getItemMatchesAI(idToUse);
      setAutoMatches(res.matches || []);
    } catch (err) {
      setError(err.message || 'Automatic match search failed.');
    } finally {
      setAutoLoading(false);
    }
  };

  const handleDeleteMatch = async (matchId) => {
    try {
      await apiService.deleteMatch(matchId);
      setSavedMatches((prev) => prev.filter((m) => m.id !== matchId));
    } catch (err) {
      alert(err.message || 'Failed to delete match record');
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>AI Item Matching Portal</h1>
        <p className={styles.subtitle}>Semantic lost & found comparison powered by OpenRouter AI</p>
      </div>

      {error && (
        <div style={{ padding: '12px 16px', background: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(239, 68, 68, 0.3)', color: '#f87171', borderRadius: '10px', fontSize: '0.88rem' }}>
          {error}
        </div>
      )}

      {/* Manual Pair Comparison Section */}
      <div style={{ background: 'rgba(30, 41, 59, 0.7)', backdropFilter: 'blur(16px)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '16px', padding: '24px' }}>
        <h3 style={{ color: '#f8fafc', margin: '0 0 16px 0', fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sparkles size={18} color="#818cf8" />
          <span>Manual Pair Match Analysis</span>
        </h3>

        <form onSubmit={handlePairMatch} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr auto', gap: '16px', alignItems: 'end' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', color: '#cbd5e1', marginBottom: '6px' }}>Select Lost Item</label>
            <select
              value={selectedLostId}
              onChange={(e) => setSelectedLostId(e.target.value)}
              className={styles.selectFilter}
              style={{ width: '100%' }}
            >
              <option value="">-- Choose Lost Item --</option>
              {lostItems.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.item_name} ({item.location} - {item.date})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', color: '#cbd5e1', marginBottom: '6px' }}>Select Found Item</label>
            <select
              value={selectedFoundId}
              onChange={(e) => setSelectedFoundId(e.target.value)}
              className={styles.selectFilter}
              style={{ width: '100%' }}
            >
              <option value="">-- Choose Found Item --</option>
              {foundItems.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.item_name} ({item.location} - {item.date})
                </option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            disabled={loading}
            style={{ padding: '10px 20px', background: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)', color: '#fff', border: 'none', borderRadius: '10px', fontWeight: '600', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', boxShadow: '0 4px 15px rgba(99, 102, 241, 0.3)' }}
          >
            <Sparkles size={16} />
            <span>{loading ? 'Analyzing...' : 'Run AI Match'}</span>
          </button>
        </form>

        {/* Pair Match Result Output */}
        {matchResult && (
          <div style={{ marginTop: '20px', padding: '20px', background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(99, 102, 241, 0.3)', borderRadius: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ fontSize: '1.8rem', fontWeight: '800', color: matchResult.match_score >= 70 ? '#4ade80' : '#facc15' }}>
                  {matchResult.match_score}%
                </span>
                <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>AI Match Score</span>
              </div>
              <span style={{ padding: '4px 12px', borderRadius: '20px', fontSize: '0.8rem', fontWeight: '700', textTransform: 'uppercase', background: matchResult.likely_match ? 'rgba(34, 197, 94, 0.15)' : 'rgba(234, 179, 8, 0.15)', color: matchResult.likely_match ? '#4ade80' : '#facc15', border: `1px solid ${matchResult.likely_match ? 'rgba(34, 197, 94, 0.3)' : 'rgba(234, 179, 8, 0.3)'}` }}>
                {matchResult.likely_match ? 'Likely Match' : 'Unlikely Match'}
              </span>
            </div>
            <p style={{ margin: 0, fontSize: '0.92rem', color: '#e2e8f0', lineHeight: '1.5' }}>
              <strong>AI Reasoning:</strong> {matchResult.reason}
            </p>
          </div>
        )}
      </div>

      {/* Automatic Match Finder Section */}
      <div style={{ background: 'rgba(30, 41, 59, 0.7)', backdropFilter: 'blur(16px)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '16px', padding: '24px' }}>
        <h3 style={{ color: '#f8fafc', margin: '0 0 16px 0', fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Search size={18} color="#818cf8" />
          <span>Automatic Candidate Search (Top 5 Matches)</span>
        </h3>

        <div style={{ display: 'flex', gap: '12px', marginBottom: '20px' }}>
          <select
            value={targetItemForAuto}
            onChange={(e) => setTargetItemForAuto(e.target.value)}
            className={styles.selectFilter}
            style={{ flex: 1 }}
          >
            <option value="">-- Choose Item to Auto-Match --</option>
            {[...lostItems, ...foundItems].map((item) => (
              <option key={item.id} value={item.id}>
                [{item.type.toUpperCase()}] {item.item_name} ({item.location})
              </option>
            ))}
          </select>

          <button
            onClick={() => handleAutoMatch()}
            disabled={autoLoading || !targetItemForAuto}
            style={{ padding: '10px 20px', background: 'rgba(99, 102, 241, 0.2)', border: '1px solid rgba(99, 102, 241, 0.4)', color: '#a5b4fc', borderRadius: '10px', fontWeight: '600', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
          >
            <Search size={16} />
            <span>{autoLoading ? 'Searching AI...' : 'Find Matches'}</span>
          </button>
        </div>

        {autoLoading ? (
          <div style={{ color: '#94a3b8', fontSize: '0.9rem', textAlign: 'center', padding: '20px' }}>
            Evaluating top candidates using OpenRouter AI...
          </div>
        ) : autoMatches.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {autoMatches.map((cand, idx) => (
              <div key={idx} style={{ background: 'rgba(15, 23, 42, 0.5)', border: '1px solid rgba(255, 255, 255, 0.08)', padding: '14px 18px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ fontWeight: '700', color: cand.match_score >= 70 ? '#4ade80' : '#facc15' }}>
                      Score: {cand.match_score}%
                    </span>
                    <span style={{ fontSize: '0.78rem', color: '#94a3b8' }}>Item ID: {cand.item_id}</span>
                  </div>
                  <p style={{ margin: 0, fontSize: '0.85rem', color: '#cbd5e1' }}>{cand.reason}</p>
                </div>
                <span style={{ fontSize: '0.75rem', fontWeight: '700', padding: '3px 8px', borderRadius: '4px', background: cand.likely_match ? 'rgba(34, 197, 94, 0.15)' : 'rgba(234, 179, 8, 0.15)', color: cand.likely_match ? '#4ade80' : '#facc15' }}>
                  {cand.likely_match ? 'Likely Match' : 'Unlikely'}
                </span>
              </div>
            ))}
          </div>
        ) : null}
      </div>

      {/* Saved Match Records History */}
      <div style={{ background: 'rgba(30, 41, 59, 0.7)', backdropFilter: 'blur(16px)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '16px', padding: '24px' }}>
        <h3 style={{ color: '#f8fafc', margin: '0 0 16px 0', fontSize: '1.2rem' }}>Saved Match Records ({savedMatches.length})</h3>

        {savedMatches.length === 0 ? (
          <p style={{ color: '#94a3b8', fontSize: '0.9rem', margin: 0 }}>No saved match records in MongoDB yet.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {savedMatches.map((m) => (
              <div key={m.id} style={{ background: 'rgba(15, 23, 42, 0.4)', padding: '12px 16px', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.06)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
                <div>
                  <div style={{ fontSize: '0.85rem', color: '#f8fafc', fontWeight: '600', marginBottom: '2px' }}>
                    Match Score: {m.match_score}% — {m.likely_match ? 'Likely Match' : 'Unlikely Match'}
                  </div>
                  <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>
                    Reason: {m.reason}
                  </div>
                </div>
                <button
                  onClick={() => handleDeleteMatch(m.id)}
                  style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '4px' }}
                  title="Delete match record"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
