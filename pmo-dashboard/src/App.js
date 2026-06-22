// App.js
import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import './index.css';
import { 
  LayoutDashboard, 
  FolderKanban, 
  Database, 
  MapPin, 
  Building2, 
  Users, 
  Handshake, 
  FileText,
  RefreshCw,
  CircleCheck,
  Menu,
  X,
  ChevronRight,
  Home,
  Settings,
  Bell,
  User,
  LogOut,
  ChevronLeft as ChevronLeftIcon,
  Filter
} from 'lucide-react';
import {
  DashboardPage,
  ProjectsPage,
  ProjectDetailsPage,
  SubprojectDetailsPage,
  PlaceholderPage
} from './pages';

// ============================================================
// SIDEBAR COMPONENT
// ============================================================
const Sidebar = ({ isOpen, toggleSidebar }) => {
  const location = useLocation();

  const navItems = [
    { path: '/', icon: <LayoutDashboard size={20} />, label: 'Dashboard' },
    { path: '/projects', icon: <FolderKanban size={20} />, label: 'Projects' },
    { path: '/data-entry', icon: <Database size={20} />, label: 'Data Entry' },
    { path: '/lands', icon: <MapPin size={20} />, label: 'Lands' },
    { path: '/organizations', icon: <Building2 size={20} />, label: 'Organizations' },
    { path: '/workforce', icon: <Users size={20} />, label: 'Workforce' },
    { path: '/business-partners', icon: <Handshake size={20} />, label: 'Business Partners' },
    { path: '/custom-reports', icon: <FileText size={20} />, label: 'Custom Reports' },
  ];

  const isActive = (path) => location.pathname === path || location.pathname.startsWith(path + '/');

  return (
    <>
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black/40 z-50 animate-fadeIn lg:hidden" 
          onClick={toggleSidebar} 
        />
      )}
      
      <aside className={`fixed top-0 left-0 w-[280px] h-full bg-white border-r border-gray-200 flex flex-col transition-all duration-300 z-[1000] shadow-lg ${
        isOpen ? 'left-0' : '-left-[280px]'
      } lg:left-0 lg:sticky lg:shadow-none`}>
        <div className="p-5 border-b border-gray-100 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="text-2xl bg-[#3d5ac8] w-11 h-11 rounded-xl flex items-center justify-center text-white">📊</div>
            <div>
              <div className="text-lg font-bold text-[#1a237e] tracking-wide">PMO</div>
              <div className="text-[10px] text-gray-400 font-medium tracking-wide">KAZI FARMS GROUP</div>
            </div>
          </div>
          <button className="lg:hidden text-gray-500 hover:text-gray-700" onClick={toggleSidebar}>
            <X size={24} />
          </button>
        </div>

        <nav className="flex-1 p-4 overflow-y-auto">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3.5 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 relative ${
                isActive(item.path) 
                  ? 'bg-blue-50 text-[#3d5ac8]' 
                  : 'text-gray-600 hover:bg-gray-50 hover:text-[#1a237e]'
              }`}
              onClick={() => {
                if (window.innerWidth <= 768) toggleSidebar();
              }}
            >
              <span className={`${isActive(item.path) ? 'text-[#3d5ac8]' : 'text-gray-400'}`}>{item.icon}</span>
              <span className="flex-1">{item.label}</span>
              {isActive(item.path) && <span className="w-1 h-6 bg-[#3d5ac8] rounded-full absolute right-0" />}
            </Link>
          ))}
        </nav>

        <div className="p-4 border-t border-gray-100 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-[#3d5ac8] text-white flex items-center justify-center text-xs font-semibold">JD</div>
            <div>
              <div className="text-sm font-semibold text-gray-900">John Doe</div>
              <div className="text-xs text-gray-400">PMO Lead</div>
            </div>
          </div>
          <div className="flex gap-1">
            <button className="p-1.5 rounded-lg text-gray-400 hover:bg-gray-50 hover:text-[#1a237e]"><Settings size={18} /></button>
            <button className="p-1.5 rounded-lg text-gray-400 hover:bg-gray-50 hover:text-[#1a237e]"><LogOut size={18} /></button>
          </div>
        </div>
      </aside>
    </>
  );
};

// ============================================================
// TOP BAR COMPONENT
// ============================================================
const TopBar = ({ toggleSidebar }) => {
  const location = useLocation();
  const pageName = location.pathname === '/' ? 'Dashboard' : 
    location.pathname.split('/').filter(Boolean).map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' / ');

  return (
    <header className="bg-white px-6 py-4 flex justify-between items-center border-b border-gray-200 sticky top-0 z-50 min-h-[72px]">
      <div className="flex items-center gap-4">
        <button className="lg:hidden text-[#1a237e] p-1" onClick={toggleSidebar}>
          <Menu size={24} />
        </button>
        <div className="flex items-center gap-1.5 text-sm text-gray-400">
          <Home size={16} />
          <ChevronRight size={14} />
          <span className="text-[#1a237e] font-medium">{pageName}</span>
        </div>
      </div>
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 bg-gray-50 px-3.5 py-1.5 rounded-full border border-gray-200 text-xs text-gray-600">
          <RefreshCw size={14} className="text-[#3d5ac8] animate-spin" />
          <span className="text-gray-500 hidden sm:inline">Live sync - last run 04 Jun, 09:12</span>
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 text-[11px] font-semibold">
            <CircleCheck size={12} /> Connected
          </span>
        </div>
        <button className="text-gray-500 hover:bg-gray-50 p-1.5 rounded-lg relative transition-colors">
          <Bell size={20} />
          <span className="w-2 h-2 bg-red-500 rounded-full absolute top-1.5 right-1.5 border-2 border-white" />
        </button>
        <div className="w-8 h-8 rounded-full bg-blue-50 text-[#3d5ac8] flex items-center justify-center text-xs font-semibold cursor-pointer border-2 border-gray-200">JD</div>
      </div>
    </header>
  );
};

// ============================================================
// MAIN APP
// ============================================================
const App = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => setLoading(false), 600);
    return () => clearTimeout(timer);
  }, []);

  const toggleSidebar = () => setSidebarOpen(prev => !prev);

  if (loading) {
    return (
      <div className="fixed inset-0 flex items-center justify-center bg-[#3d5ac8] z-[9999]">
        <div className="text-white text-lg font-medium tracking-wide animate-pulse">Unpacking...</div>
      </div>
    );
  }

  return (
    <Router>
      <div className="flex min-h-screen">
        <Sidebar isOpen={sidebarOpen} toggleSidebar={toggleSidebar} />
        <div className="flex-1 flex flex-col min-h-screen">
          <TopBar toggleSidebar={toggleSidebar} />
          <div className="flex-1 p-6 bg-gray-50">
            <Routes>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/projects" element={<ProjectsPage />} />
              <Route path="/projects/:id" element={<ProjectDetailsPage />} />
              <Route path="/projects/:projectId/subproject/:subprojectCode" element={<SubprojectDetailsPage />} />
              <Route path="/data-entry" element={<PlaceholderPage title="Data Entry" />} />
              <Route path="/lands" element={<PlaceholderPage title="Lands" />} />
              <Route path="/organizations" element={<PlaceholderPage title="Organizations" />} />
              <Route path="/workforce" element={<PlaceholderPage title="Workforce" />} />
              <Route path="/business-partners" element={<PlaceholderPage title="Business Partners" />} />
              <Route path="/custom-reports" element={<PlaceholderPage title="Custom Reports" />} />
            </Routes>
          </div>
        </div>
      </div>
    </Router>
  );
};

export default App;