import { useState } from 'react';
import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import { Brain, Droplets, Utensils, TrendingUp, CheckCircle, Flame } from 'lucide-react';
import HealthForm from '../components/HealthForm';
import HistoryList from '../components/HistoryList';

const API_BASE = 'http://localhost:8000';

export default function Dashboard() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [historyKey, setHistoryKey] = useState(0); // Used to refresh history

  const handlePredict = async (formData, bmi) => {
    setLoading(true);
    const token = localStorage.getItem('token');
    
    try {
      const res = await fetch(`${API_BASE}/api/predict`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          ...(token ? { 'Authorization': `Bearer ${token}` } : {})
        },
        body: JSON.stringify({ ...formData, bmi: parseFloat(bmi) })
      });
      
      if (!res.ok) {
        if (res.status === 401) {
          alert("Please login to use the prediction feature");
          // Could redirect here
          return;
        }
        throw new Error('Prediction failed');
      }
      
      const data = await res.json();
      setResult(data);
      // Trigger history refresh
      setHistoryKey(prev => prev + 1);
    } catch (e) {
      console.error(e);
      alert('Error connecting to backend');
    } finally {
      setLoading(false);
    }
  };

  const pieData = result ? Object.entries(result.probabilities).map(([name, value]) => ({ name, value })) : [];
  const COLORS = ['#22c55e', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#ec4899'];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-10 grid grid-cols-1 lg:grid-cols-12 gap-8">
      
      {/* LEFT COLUMN - FORM & HISTORY */}
      <motion.div 
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        className="lg:col-span-4 space-y-6"
      >
        <HealthForm onPredict={handlePredict} loading={loading} />
        <HistoryList key={historyKey} />
      </motion.div>

      {/* RIGHT COLUMN - RESULTS */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="lg:col-span-8"
      >
        {result ? (
          <div className="space-y-6">
            
            {/* Top Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="glass-panel p-6 bg-gradient-to-br from-white to-primary-50 dark:from-dark-800 dark:to-primary-900/20 relative overflow-hidden">
                <div className="relative z-10">
                  <div className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1">Predicted Diet</div>
                  <div className="text-2xl font-bold text-slate-800 dark:text-white">{result.recommended_diet}</div>
                  <div className="mt-2 inline-flex items-center gap-1 text-sm text-primary-600 bg-primary-100 dark:bg-primary-900/50 dark:text-primary-300 px-2 py-1 rounded-md">
                    <CheckCircle className="w-4 h-4" /> {result.confidence.toFixed(1)}% Match
                  </div>
                </div>
                <Brain className="absolute -bottom-4 -right-4 w-24 h-24 text-primary-500/10 rotate-12" />
              </div>

              <div className="glass-panel p-6">
                <div className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center gap-1"><Flame className="w-4 h-4"/> Target Calories</div>
                <div className="text-2xl font-bold text-slate-800 dark:text-white">{result.recommendations?.daily_calories || '2,200'} kcal</div>
                <div className="mt-2 text-sm text-slate-500">Based on your BMI & goal</div>
              </div>

              <div className="glass-panel p-6">
                <div className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center gap-1"><Droplets className="w-4 h-4 text-blue-500"/> Hydration Goal</div>
                <div className="text-2xl font-bold text-slate-800 dark:text-white">{result.recommendations?.water_intake_suggestion || '2.5 L/day'}</div>
                <div className="mt-2 text-sm text-slate-500">Stay hydrated for metabolism</div>
              </div>
            </div>

            {/* Advanced Recommendations & Explainability */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="glass-panel p-6">
                <h3 className="text-lg font-bold mb-4 dark:text-white flex items-center gap-2">
                  <Utensils className="w-5 h-5 text-orange-500" /> Smart Recommendations
                </h3>
                {result.recommendations?.recommended_foods ? (
                  <div className="space-y-4">
                    <div>
                      <div className="text-sm font-semibold text-green-600 mb-2">✅ Recommend Foods</div>
                      <div className="flex flex-wrap gap-2">
                        {result.recommendations.recommended_foods.map((food, i) => (
                          <span key={i} className="px-3 py-1 bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300 text-sm rounded-full border border-green-200 dark:border-green-800">{food}</span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <div className="text-sm font-semibold text-red-600 mb-2">❌ Foods to Avoid</div>
                      <div className="flex flex-wrap gap-2">
                        {result.recommendations.foods_to_avoid.map((food, i) => (
                          <span key={i} className="px-3 py-1 bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 text-sm rounded-full border border-red-200 dark:border-red-800">{food}</span>
                        ))}
                      </div>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-dark-900/50 rounded-xl border border-slate-200 dark:border-slate-700 mt-4">
                      <div className="text-sm font-bold text-slate-700 dark:text-slate-300 mb-1">Weekly Plan</div>
                      <p className="text-sm text-slate-600 dark:text-slate-400">{result.recommendations.weekly_meal_plan}</p>
                    </div>
                  </div>
                ) : (
                  <p className="text-slate-500 text-sm italic">Recommendations unavailable.</p>
                )}
              </div>

              <div className="glass-panel p-6">
                <h3 className="text-lg font-bold mb-4 dark:text-white flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-blue-500" /> AI Explainability
                </h3>
                {result.explainability ? (
                  <div className="space-y-4 text-sm text-slate-600 dark:text-slate-300">
                    <p><strong>Insight:</strong> {result.explainability.why_prediction}</p>
                    <div>
                      <strong>Key Risk Indicators:</strong>
                      <ul className="list-disc pl-5 mt-1">
                        {result.explainability.risk_indicators.map((risk, i) => (
                          <li key={i} className={risk.includes("High") ? "text-red-500 font-medium" : "text-green-600"}>{risk}</li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <strong>Feature Importance:</strong>
                      <div className="mt-2 space-y-2">
                        {Object.entries(result.explainability.feature_importance).slice(0, 3).map(([feat, val]) => (
                          <div key={feat}>
                            <div className="flex justify-between text-xs mb-1">
                              <span className="capitalize">{feat.replace('_', ' ')}</span>
                              <span>{Math.round(val*100)}%</span>
                            </div>
                            <div className="w-full bg-slate-200 dark:bg-slate-700 rounded-full h-1.5">
                              <div className="bg-blue-500 h-1.5 rounded-full" style={{ width: `${val*100}%` }}></div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="h-48 w-full">
                    {/* Fallback to Probability Chart */}
                    <p className="text-sm text-slate-500 mb-2">Model Confidence Distribution</p>
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={60} fill="#8884d8" label>
                          {pieData.map((entry, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
            </div>

            {/* If explainability is present, show chart below */}
            {result.explainability && (
               <div className="glass-panel p-6">
                 <h3 className="text-lg font-bold mb-4 dark:text-white">Probability Breakdown</h3>
                 <div className="h-64 w-full">
                   <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} fill="#8884d8" label>
                          {pieData.map((entry, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                 </div>
               </div>
            )}

          </div>
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-center p-12 glass-panel min-h-[500px]">
            <div className="w-24 h-24 bg-primary-100 dark:bg-primary-900/30 text-primary-500 rounded-full flex items-center justify-center mb-6">
              <Brain className="w-12 h-12" />
            </div>
            <h3 className="text-2xl font-bold text-slate-800 dark:text-white mb-2">Ready to Decode Your Health?</h3>
            <p className="text-slate-500 dark:text-slate-400 max-w-md">
              Fill out the health profile on the left and our advanced ML models will generate a highly personalized, scientifically-backed diet recommendation.
            </p>
          </div>
        )}
      </motion.div>
    </div>
  );
}
