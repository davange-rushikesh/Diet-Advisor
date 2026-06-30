import { useState } from 'react';
import { Activity, Brain } from 'lucide-react';

export default function HealthForm({ onPredict, loading }) {
  const [formData, setFormData] = useState({
    age: 25, 
    gender: '0', 
    height: 170, 
    weight: 70,
    activity_level: 1, 
    sugar_level: 95, 
    cholesterol: 180, 
    goal: 1,
    model_name: 'xgboost'
  });

  const bmi = (formData.height && formData.weight) 
    ? (formData.weight / ((formData.height / 100) ** 2)).toFixed(1)
    : 0;

  const handleSubmit = () => {
    onPredict(formData, bmi);
  };

  return (
    <div className="glass-panel p-6">
      <h2 className="text-xl font-bold mb-6 flex items-center gap-2 dark:text-white">
        <Activity className="text-primary-500" />
        Health Profile
      </h2>
      
      <div className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Age</label>
            <input 
              type="number" 
              className="input-field" 
              value={formData.age} 
              onChange={e => setFormData({...formData, age: Number(e.target.value)})} 
            />
          </div>
          <div>
            <label className="label">Gender</label>
            <select 
              className="input-field" 
              value={formData.gender} 
              onChange={e => setFormData({...formData, gender: e.target.value})}
            >
              <option value="0">Male</option>
              <option value="1">Female</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Height (cm)</label>
            <input 
              type="number" 
              className="input-field" 
              value={formData.height} 
              onChange={e => setFormData({...formData, height: Number(e.target.value)})} 
            />
          </div>
          <div>
            <label className="label">Weight (kg)</label>
            <input 
              type="number" 
              className="input-field" 
              value={formData.weight} 
              onChange={e => setFormData({...formData, weight: Number(e.target.value)})} 
            />
          </div>
        </div>

        {/* Auto BMI */}
        <div className="bg-primary-50 dark:bg-primary-900/20 p-4 rounded-xl flex justify-between items-center border border-primary-100 dark:border-primary-800">
          <div>
            <div className="text-sm text-primary-600 dark:text-primary-400 font-medium">Calculated BMI</div>
            <div className="text-2xl font-bold text-primary-700 dark:text-primary-300">{bmi}</div>
          </div>
          <Activity className="text-primary-500 w-8 h-8 opacity-50" />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Blood Sugar (mg/dL)</label>
            <input 
              type="number" 
              className="input-field" 
              value={formData.sugar_level} 
              onChange={e => setFormData({...formData, sugar_level: Number(e.target.value)})} 
            />
          </div>
          <div>
            <label className="label">Cholesterol (mg/dL)</label>
            <input 
              type="number" 
              className="input-field" 
              value={formData.cholesterol} 
              onChange={e => setFormData({...formData, cholesterol: Number(e.target.value)})} 
            />
          </div>
        </div>

        <div>
          <label className="label">Activity Level</label>
          <select 
            className="input-field" 
            value={formData.activity_level} 
            onChange={e => setFormData({...formData, activity_level: Number(e.target.value)})}
          >
            <option value={0}>Sedentary / Light</option>
            <option value={1}>Moderate</option>
            <option value={2}>Highly Active</option>
          </select>
        </div>

        <div>
          <label className="label">Primary Goal</label>
          <select 
            className="input-field" 
            value={formData.goal} 
            onChange={e => setFormData({...formData, goal: Number(e.target.value)})}
          >
            <option value={0}>Maintain Weight</option>
            <option value={1}>Lose Weight</option>
            <option value={2}>Gain Muscle</option>
          </select>
        </div>
        
        <div>
          <label className="label">AI Model</label>
          <select 
            className="input-field bg-primary-50/50" 
            value={formData.model_name} 
            onChange={e => setFormData({...formData, model_name: e.target.value})}
          >
            <option value="xgboost">XGBoost (Recommended)</option>
            <option value="random_forest">Random Forest</option>
            <option value="logistic_regression">Logistic Regression</option>
            <option value="knn">K-Nearest Neighbors</option>
          </select>
        </div>

        <button 
          onClick={handleSubmit}
          disabled={loading}
          className="btn-primary w-full mt-4 flex items-center justify-center gap-2 text-lg"
        >
          {loading ? (
            <span className="animate-spin text-xl">⏳</span>
          ) : (
            <>
              <Brain /> Analyze Health
            </>
          )}
        </button>
      </div>
    </div>
  );
}
