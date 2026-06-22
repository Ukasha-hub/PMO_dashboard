import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, AlertCircle, CheckCircle,
  AlertTriangle, Clock as ClockIcon, CircleCheck
} from 'lucide-react';

const SubprojectDetailsPage = () => {
  const { projectId, subprojectCode } = useParams();
  const navigate = useNavigate();
  const [subproject, setSubproject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchSubprojectDetails = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`http://172.16.9.132:8087/api/v1/subprojects/parent/${projectId}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      const found = data.subprojects?.find(sp => sp.code === subprojectCode);
      if (found) {
        setSubproject(found);
      } else {
        setError('Subproject not found');
      }
    } catch (err) {
      console.error('Error fetching subproject details:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSubprojectDetails();
  }, [projectId, subprojectCode]);

  const formatCurrency = (amount) => {
    if (!amount) return '£ 0.00';
    if (amount >= 10000000) {
      return `£ ${(amount / 10000000).toFixed(2)} Cr`;
    }
    return `£ ${amount.toLocaleString()}`;
  };

  const getStatusClasses = (status) => {
    if (status === 'Delayed') return 'bg-red-50 text-red-600';
    if (status === 'Active') return 'bg-blue-50 text-blue-600';
    if (status === 'Completed') return 'bg-green-50 text-green-600';
    return '';
  };

  const getStatusIcon = (status) => {
    if (status === 'Delayed') {
      return <AlertTriangle size={20} className="text-red-500" />;
    } else if (status === 'Active') {
      return <ClockIcon size={20} className="text-blue-500" />;
    } else if (status === 'Completed') {
      return <CheckCircle size={20} className="text-green-500" />;
    }
    return null;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[300px]">
        <div className="text-[#3d5ac8] text-base font-medium animate-pulse">Loading subproject details...</div>
      </div>
    );
  }

  if (error || !subproject) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-center p-10">
        <AlertCircle size={32} className="text-red-500 mb-3" />
        <h3 className="text-gray-900 text-lg mb-2">Failed to load subproject details</h3>
        <p className="text-gray-500 text-sm mb-4">{error || 'Subproject not found'}</p>
        <button className="px-6 py-2 bg-[#3d5ac8] text-white rounded-lg font-medium hover:bg-[#2d4ab8] transition-colors" onClick={() => navigate(`/projects/${projectId}`)}>
          Back to Project
        </button>
      </div>
    );
  }

  return (
    <div className="animate-slideUp">
      <button className="inline-flex items-center gap-1.5 px-4 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors mb-5" onClick={() => navigate(`/projects/${projectId}`)}>
        <ArrowLeft size={18} />
        Back to Project
      </button>

      <div className="bg-white rounded-xl p-6 border border-gray-200 mb-6">
        <div className="flex justify-between items-start flex-wrap gap-3 pb-4 border-b border-gray-100 mb-5">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">{subproject.sub_project}</h2>
            <div className="text-sm text-gray-400 mt-1">Code: {subproject.code}</div>
          </div>
          <div className={`flex items-center gap-1.5 px-4 py-1.5 rounded-full text-sm font-semibold ${getStatusClasses(subproject.schedule_status)}`}>
            {getStatusIcon(subproject.schedule_status)}
            {subproject.schedule_status || 'Unknown'}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Type</span>
            <span className="text-base font-semibold text-gray-900">{subproject.type || 'N/A'}</span>
          </div>
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Planned Amount</span>
            <span className="text-base font-semibold text-blue-600">{formatCurrency(subproject.planned)}</span>
          </div>
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Actual Amount</span>
            <span className="text-base font-semibold text-green-600">{formatCurrency(subproject.actual)}</span>
          </div>
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Progress</span>
            <span className="flex items-center gap-2.5">
              <div className="w-16 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-[#3d5ac8] to-[#6366f1] rounded-full transition-all duration-500" style={{ width: `${subproject.progress_pct || 0}%` }} />
              </div>
              <span className="text-sm font-semibold text-gray-700">{subproject.progress_pct || 0}%</span>
            </span>
          </div>
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Variance</span>
            <span className="text-base font-semibold text-amber-600">{formatCurrency((subproject.planned || 0) - (subproject.actual || 0))}</span>
          </div>
          <div className="flex flex-col gap-1 p-3 bg-gray-50 rounded-lg border border-gray-100">
            <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Parent Project</span>
            <span className="text-base font-semibold text-gray-900">#{subproject.parent_project_id || 'N/A'}</span>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap justify-between items-center pt-4 border-t border-gray-200 text-xs text-gray-400">
        <span>iDempiere ERP</span>
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 text-[11px] font-medium"><CircleCheck size={12} /> Connected</span>
          <span className="px-2.5 py-0.5 rounded-full bg-gray-100 text-gray-600 text-[11px] font-medium">Ready</span>
          <span>Subproject: {subproject.code}</span>
          <span>Role: PMO Lead</span>
        </div>
      </div>
    </div>
  );
};

export default SubprojectDetailsPage;