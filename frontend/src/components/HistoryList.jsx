import { useState, useEffect } from 'react';
import { Trash2, History } from 'lucide-react';

const API_BASE = 'http://localhost:8000';

export default function HistoryList() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchHistory = async () => {
    setLoading(true);
    const token = localStorage.getItem('token');
    if (!token) {
      setLoading(false);
      return;
    }
    
    try {
      const res = await fetch(`${API_BASE}/api/history`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleDelete = async (id) => {
    const token = localStorage.getItem('token');
    try {
      const res = await fetch(`${API_BASE}/api/history/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        setHistory(history.filter(run => run.id !== id));
      }
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) {
    return <div className="text-sm text-slate-500">Loading history...</div>;
  }

  if (history.length === 0) {
    return (
      <div className="glass-panel p-6 mt-6">
        <h3 className="text-lg font-bold mb-4 dark:text-white flex items-center gap-2">
          <History className="w-5 h-5 text-primary-500" /> Past Predictions
        </h3>
        <p className="text-slate-500 text-sm">No history runs found. Generate a prediction first!</p>
      </div>
    );
  }

  return (
    <div className="glass-panel p-6 mt-6">
      <h3 className="text-lg font-bold mb-4 dark:text-white flex items-center gap-2">
        <History className="w-5 h-5 text-primary-500" /> Past Predictions
      </h3>
      <div className="space-y-3">
        {history.map((run) => (
          <div key={run.id} className="flex justify-between items-center p-3 bg-slate-50 dark:bg-dark-800 rounded-lg border border-slate-200 dark:border-slate-700">
            <div>
              <div className="text-sm font-bold text-slate-800 dark:text-white">
                {run.recommended_diet} <span className="text-xs font-normal text-slate-500">({run.confidence}%)</span>
              </div>
              <div className="text-xs text-slate-500">
                {new Date(run.created_at).toLocaleString()} • BMI: {run.bmi}
              </div>
            </div>
            <button 
              onClick={() => handleDelete(run.id)}
              className="p-2 text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-md transition-colors"
              title="Delete Run"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
