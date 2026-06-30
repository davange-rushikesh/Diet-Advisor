import { useState, useEffect } from 'react';
import { Link, Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Activity, User, LogOut, Sun, Moon } from 'lucide-react';
import Chatbot from './Chatbot';

export default function Layout() {
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem('theme') === 'dark' || 
           (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches);
  });
  const navigate = useNavigate();
  const location = useLocation();
  const username = localStorage.getItem('username');

  // Apply theme to document
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [darkMode]);

  const toggleTheme = () => {
    if (darkMode) {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    } else {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    }
    setDarkMode(!darkMode);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    navigate('/auth');
  };

  // If on auth page, don't show standard layout
  if (location.pathname === '/auth') {
    return <Outlet />;
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-dark-900 transition-colors duration-300 font-sans pb-20">
      <nav className="glass-card sticky top-0 z-50 rounded-none border-b border-x-0 border-t-0 flex justify-between items-center px-8 py-4">
        <Link to="/" className="flex items-center gap-2 text-2xl font-bold bg-clip-text text-transparent bg-healthcare-gradient">
          <Activity className="text-primary-500" />
          DietAI App
        </Link>
        
        <div className="flex items-center gap-6">
          <button onClick={toggleTheme} className="text-slate-600 dark:text-slate-300 hover:text-primary-500 transition-colors">
            {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </button>
          
          {username ? (
            <div className="flex items-center gap-4 group relative cursor-pointer">
              <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-primary-500 to-blue-500 text-white flex items-center justify-center font-bold shadow-lg">
                {username.charAt(0).toUpperCase()}
              </div>
              
              <div className="absolute right-0 top-12 w-48 glass-panel py-2 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200">
                <div className="px-4 py-2 border-b border-slate-200 dark:border-slate-700 font-semibold truncate dark:text-white">
                  {username}
                </div>
                <button className="w-full text-left px-4 py-2 hover:bg-slate-100 dark:hover:bg-slate-700 flex items-center gap-2 text-sm text-slate-700 dark:text-slate-300">
                  <User className="w-4 h-4" /> Profile
                </button>
                <button 
                  onClick={handleLogout}
                  className="w-full text-left px-4 py-2 hover:bg-red-50 dark:hover:bg-red-900/20 text-red-600 dark:text-red-400 flex items-center gap-2 text-sm"
                >
                  <LogOut className="w-4 h-4" /> Sign Out
                </button>
              </div>
            </div>
          ) : (
            <Link to="/auth" className="btn-primary py-2 px-4 text-sm">Sign In</Link>
          )}
        </div>
      </nav>

      <main>
        <Outlet />
      </main>

      <Chatbot />
    </div>
  );
}
