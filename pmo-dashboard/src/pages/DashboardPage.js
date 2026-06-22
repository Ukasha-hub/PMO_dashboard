import React, { useState, useEffect } from 'react';
import { RefreshCw, CircleCheck, AlertCircle } from 'lucide-react';

const DashboardPage = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchMetrics = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('http://172.16.9.132:8087/api/v1/dashboard/metrics');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setMetrics(data);
    } catch (err) {
      console.error('Error fetching metrics:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  const formatCurrency = (amount) => {
    if (!amount) return '৳ 0.00 Cr';
    const inCrores = amount / 10000000;
    if (inCrores >= 1) {
      return `৳ ${inCrores.toFixed(2)} Cr`;
    }
    return `৳ ${amount.toLocaleString()}`;
  };

  const formatNumber = (num) => {
    if (!num) return '0';
    return num.toLocaleString();
  };

  const getStats = () => {
    if (!metrics) return [];
    
    return [
      { 
        label: 'ACTIVE PROJECTS', 
        value: formatNumber(metrics.active_projects), 
        sub: `${formatNumber(metrics.active_projects)} (${metrics.active_projects ? ((metrics.active_projects / metrics.total_projects) * 100).toFixed(1) : 0}%)`,
      },
      { 
        label: 'PLANNED BUDGET', 
        value: formatCurrency(metrics.planned_budget), 
        sub: 'C_Project - planned amount' 
      },
      { 
        label: 'COMMITTED', 
        value: formatCurrency(metrics.committed_amount), 
        sub: `${metrics.committed_pct || 0}% of plan` 
      },
      { 
        label: 'ACTUAL / INVOICED', 
        value: formatCurrency(metrics.actual_amount), 
        sub: `${metrics.actual_pct}% of plan spent` 
      },
      { 
        label: 'PORTFOLIO CPI', 
        value: metrics.portfolio_cpi ? metrics.portfolio_cpi.toFixed(2) : '0', 
        sub: 'cost performance index' 
      },
      { 
        label: 'Actual PCT', 
        value: metrics.actual_pct, 
        sub: 'SPI < 0.90' 
      },
    ];
  };

  const stats = getStats();

  const pipelineData = [
    { month: 'Jan', value: 12 },
    { month: 'Feb', value: 18 },
    { month: 'Mar', value: 14 },
    { month: 'Apr', value: 22 },
    { month: 'May', value: 16 },
    { month: 'Jun', value: 20 },
    { month: 'Jul', value: 24 },
    { month: 'Aug', value: 18 },
    { month: 'Sep', value: 15 },
    { month: 'Oct', value: 21 },
    { month: 'Nov', value: 19 },
    { month: 'Dec', value: 26 },
  ];

  const maxValue = Math.max(...pipelineData.map(d => d.value));

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[300px]">
        <div className="text-[#3d5ac8] text-base font-medium animate-pulse">Loading metrics...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-center p-10">
        <AlertCircle size={32} className="text-red-500 mb-3" />
        <h3 className="text-gray-900 text-lg mb-2">Failed to load dashboard data</h3>
        <p className="text-gray-500 text-sm mb-4">{error}</p>
        <button className="px-6 py-2 bg-[#3d5ac8] text-white rounded-lg font-medium hover:bg-[#2d4ab8] transition-colors" onClick={fetchMetrics}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="animate-slideUp">
      <div className="flex justify-between items-start mb-6">
        <div className="flex-1">
          <h2 className="text-2xl font-bold text-gray-900">Portfolio Overview</h2>
          <p className="text-sm text-gray-400 mt-1">Org-wide PMO report - All Organizations - source iDempiere - C_Project, GL_Budget, M_Requisition</p>
        </div>
        <button className="flex items-center gap-1.5 px-4 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors whitespace-nowrap mt-1 group" onClick={fetchMetrics}>
          <RefreshCw size={16} className="group-hover:rotate-180 transition-transform duration-500" />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 mb-7">
        {stats.map((stat, idx) => (
          <div key={idx} className="bg-white rounded-xl px-4 py-4 border border-gray-200 hover:-translate-y-0.5 hover:shadow-lg transition-all">
            <div className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider">{stat.label}</div>
            <div className="text-2xl font-bold text-gray-900 my-0.5">{stat.value}</div>
            <div className="text-[10px] text-gray-400 mt-0.5">{stat.sub}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-6">
        {/* Project Pipeline */}
        <div className="bg-white rounded-xl p-5 border border-gray-200">
          <div className="mb-4">
            <h3 className="text-[15px] font-semibold text-gray-900">Project Pipeline</h3>
            <p className="text-xs text-gray-400">C_Project count by status</p>
          </div>
          <div className="pt-2">
            <div className="flex justify-between items-end h-[160px] gap-1">
              {pipelineData.map((item, i) => (
                <div key={i} className="flex flex-col items-center flex-1">
                  <div 
                    className="w-full max-w-[28px] rounded-t-sm bg-blue-500 transition-all duration-500 min-h-[4px]" 
                    style={{ height: `${(item.value / maxValue) * 120}px` }} 
                  />
                  <span className="text-[9px] text-gray-400 mt-1.5 font-medium">{item.month}</span>
                </div>
              ))}
            </div>
            <div className="flex justify-between mt-3 pt-2 border-t border-gray-100">
              <span className="text-[10px] text-gray-400 font-medium uppercase tracking-wider">Concept</span>
              <span className="text-[10px] text-gray-400 font-medium uppercase tracking-wider">Initiation</span>
              <span className="text-[10px] text-gray-400 font-medium uppercase tracking-wider">Planning</span>
              <span className="text-[10px] text-gray-400 font-medium uppercase tracking-wider">Execution</span>
              <span className="text-[10px] text-gray-400 font-medium uppercase tracking-wider">Closed</span>
            </div>
          </div>
        </div>

        {/* Budget Burn */}
        <div className="bg-white rounded-xl p-5 border border-gray-200">
          <div className="mb-4">
            <h3 className="text-[15px] font-semibold text-gray-900">Budget Burn</h3>
            <p className="text-xs text-gray-400">Cumulative — Planned vs Committed vs Actual - BDT Cr</p>
          </div>
          <div className="pt-2 relative">
            <div className="flex flex-col h-[160px] relative">
              <div className="absolute inset-0 flex items-end opacity-10">
                <div className="absolute bottom-0 left-0 right-0 h-full bg-blue-100 rounded-sm" />
                <div className="absolute bottom-0 left-0 right-0 h-[70%] bg-blue-500 rounded-sm" />
                <div className="absolute bottom-0 left-0 right-0 h-[40%] bg-green-500 rounded-sm" />
              </div>
              <div className="flex items-end justify-between h-[160px] gap-0.5 relative z-10">
                {[180, 210, 195, 230, 200, 170, 190, 220, 205, 240, 215, 195].map((val, i) => (
                  <div key={i} className="flex flex-col items-center flex-1 gap-0.5">
                    <div className="w-full max-w-[16px] rounded-t-sm bg-blue-200 transition-all duration-500 min-h-[2px]" style={{ height: `${(val / 250) * 100}px` }} />
                    <div className="w-full max-w-[16px] rounded-t-sm bg-blue-500 transition-all duration-500 min-h-[2px]" style={{ height: `${(val / 250) * 70}px` }} />
                    <div className="w-full max-w-[16px] rounded-t-sm bg-green-500 transition-all duration-500 min-h-[2px]" style={{ height: `${(val / 250) * 40}px` }} />
                  </div>
                ))}
              </div>
            </div>
            <div className="flex justify-center gap-5 mt-3 text-xs text-gray-500">
              <span><span className="inline-block w-3 h-1 rounded-sm bg-blue-200 mr-1.5 align-middle"></span> Planned</span>
              <span><span className="inline-block w-3 h-1 rounded-sm bg-blue-500 mr-1.5 align-middle"></span> Committed</span>
              <span><span className="inline-block w-3 h-1 rounded-sm bg-green-500 mr-1.5 align-middle"></span> Actual</span>
            </div>
          </div>
        </div>
      </div>

      {metrics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6 p-4 bg-white rounded-xl border border-gray-200">
          <div className="flex flex-col">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Total Projects</span>
            <span className="text-lg font-semibold text-gray-900 mt-0.5">{formatNumber(metrics.total_projects)}</span>
          </div>
          <div className="flex flex-col">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Variance</span>
            <span className="text-lg font-semibold text-gray-900 mt-0.5">{formatCurrency(metrics.variance)}</span>
          </div>
          <div className="flex flex-col">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Variance %</span>
            <span className="text-lg font-semibold text-gray-900 mt-0.5">{metrics.variance_pct ? metrics.variance_pct.toFixed(2) : 0}%</span>
          </div>
          <div className="flex flex-col">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Actual %</span>
            <span className="text-lg font-semibold text-gray-900 mt-0.5">{metrics.actual_pct}%</span>
          </div>
        </div>
      )}

      <div className="flex flex-wrap justify-between items-center pt-4 border-t border-gray-200 text-xs text-gray-400">
        <span>iDempiere ERP</span>
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 text-[11px] font-medium"><CircleCheck size={12} /> Connected</span>
          <span className="px-2.5 py-0.5 rounded-full bg-gray-100 text-gray-600 text-[11px] font-medium">Ready</span>
          <span>{formatNumber(metrics?.total_projects || 0)} projects</span>
          <span>AD_Org: ALL</span>
          <span>Role: PMO Lead</span>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;