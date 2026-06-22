import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, Calendar, Layers, AlertCircle, CheckCircle,
  AlertTriangle, Clock as ClockIcon, CircleCheck
} from 'lucide-react';

const ProjectDetailsPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [projectData, setProjectData] = useState(null);
  const [subprojects, setSubprojects] = useState([]);
  const [subprojectCount, setSubprojectCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [loadingSubprojects, setLoadingSubprojects] = useState(false);
  const [error, setError] = useState(null);
  const [subprojectError, setSubprojectError] = useState(null);

  const fetchProjectDetails = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`http://172.16.9.132:8087/api/v1/projects/${id}/dashboard`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setProjectData(data);
      fetchSubprojects(id);
    } catch (err) {
      console.error('Error fetching project details:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchSubprojects = async (projectId) => {
    setLoadingSubprojects(true);
    setSubprojectError(null);
    try {
      const response = await fetch(`http://172.16.9.132:8087/api/v1/subprojects/parent/${projectId}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setSubprojects(data.subprojects || []);
      setSubprojectCount(data.count || 0);
    } catch (err) {
      console.error('Error fetching subprojects:', err);
      setSubprojectError(err.message);
    } finally {
      setLoadingSubprojects(false);
    }
  };

  useEffect(() => {
    fetchProjectDetails();
  }, [id]);

  const formatCurrency = (amount) => {
    if (!amount) return '£ 0.00';
    if (amount >= 10000000) {
      return `£ ${(amount / 10000000).toFixed(2)} Cr`;
    }
    return `£ ${amount.toLocaleString()}`;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
  };

  const getStatusIcon = (status) => {
    if (status === 'Delayed') {
      return <AlertTriangle size={16} className="text-red-500" />;
    } else if (status === 'Active') {
      return <ClockIcon size={16} className="text-blue-500" />;
    } else if (status === 'Completed') {
      return <CheckCircle size={16} className="text-green-500" />;
    }
    return null;
  };

  const getStatusClasses = (status) => {
    if (status === 'Delayed') return 'bg-red-50 text-red-600';
    if (status === 'Active') return 'bg-blue-50 text-blue-600';
    if (status === 'Completed') return 'bg-green-50 text-green-600';
    return '';
  };

  const handleSubprojectClick = (code) => {
    navigate(`/projects/${id}/subproject/${code}`);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[300px]">
        <div className="text-[#3d5ac8] text-base font-medium animate-pulse">Loading project details...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-center p-10">
        <AlertCircle size={32} className="text-red-500 mb-3" />
        <h3 className="text-gray-900 text-lg mb-2">Failed to load project details</h3>
        <p className="text-gray-500 text-sm mb-4">{error}</p>
        <button className="px-6 py-2 bg-[#3d5ac8] text-white rounded-lg font-medium hover:bg-[#2d4ab8] transition-colors" onClick={fetchProjectDetails}>
          Retry
        </button>
      </div>
    );
  }

  if (!projectData) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-center p-10">
        <h3 className="text-gray-900 text-lg mb-2">Project not found</h3>
        <p className="text-gray-500 text-sm mb-4">The requested project could not be found.</p>
        <button className="px-6 py-2 bg-[#3d5ac8] text-white rounded-lg font-medium hover:bg-[#2d4ab8] transition-colors" onClick={() => navigate('/projects')}>
          Back to Projects
        </button>
      </div>
    );
  }

  const { project, gantt_data } = projectData;
  const planned = project.planned_amount || 28000000;
  const committed = planned * 0.55;
  const actual = planned * 0.17;
  const variance = planned - actual;

  const totalPlanned = subprojects.reduce((sum, sp) => sum + (sp.planned || 0), 0);
  const totalActual = subprojects.reduce((sum, sp) => sum + (sp.actual || 0), 0);
  const completedSubprojects = subprojects.filter(sp => sp.progress_pct === 100).length;
  const delayedSubprojects = subprojects.filter(sp => sp.schedule_status === 'Delayed').length;

  return (
    <div className="animate-slideUp">
      <button className="inline-flex items-center gap-1.5 px-4 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors mb-5" onClick={() => navigate('/projects')}>
        <ArrowLeft size={18} />
        Back to Projects
      </button>

      <div className="bg-white rounded-xl p-6 border border-gray-200 mb-6">
        <div className="mb-3">
          <h2 className="text-2xl font-bold text-gray-900">{project.name}</h2>
          <div className="flex flex-wrap gap-3 mt-3">
            <span className="inline-flex items-center gap-1.5 text-sm text-gray-500 bg-gray-50 px-3 py-1 rounded-lg border border-gray-100">
              <span className="font-semibold text-gray-600">ID:</span> {project.code || project.id}
            </span>
            <span className="inline-flex items-center gap-1.5 text-sm text-gray-500 bg-gray-50 px-3 py-1 rounded-lg border border-gray-100">
              <Calendar size={14} />
              {formatDate(project.start_date)} - {formatDate(project.finish_date)}
            </span>
            <span className="inline-flex items-center gap-1.5 text-sm text-gray-500 bg-gray-50 px-3 py-1 rounded-lg border border-gray-100">
              <Layers size={14} />
              {projectData.subproject_count || 0} Subprojects
            </span>
            <span className={`inline-flex items-center gap-1.5 text-sm font-semibold px-3 py-1 rounded-lg border ${
              project.percent_complete === 100 
                ? 'bg-green-50 text-green-600 border-green-200' 
                : 'bg-blue-50 text-blue-600 border-blue-200'
            }`}>
              {project.percent_complete === 100 ? 'Completed' : 'In Progress'}
            </span>
          </div>
        </div>
      </div>

     

      {/* Sub-Project Costing */}
      {subprojects.length > 0 && (
        <div className="bg-white rounded-xl p-6 border border-gray-200 mb-6">
          <h3 className="text-lg font-semibold text-gray-900">Sub-Project Costing</h3>
          <p className="text-sm text-gray-400 mb-4">Shed / Quarter / Office — planned vs actual</p>
          
          <div className="flex flex-wrap gap-4 mb-5 p-4 bg-gray-50 rounded-lg border border-gray-100">
            <div className="flex flex-col gap-0.5 pr-4 border-r border-gray-200">
              <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Total Subprojects</span>
              <span className="text-lg font-bold text-gray-900">{subprojects.length}</span>
            </div>
            <div className="flex flex-col gap-0.5 pr-4 border-r border-gray-200">
              <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Completed</span>
              <span className="text-lg font-bold text-green-600">{completedSubprojects}</span>
            </div>
            <div className="flex flex-col gap-0.5 pr-4 border-r border-gray-200">
              <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Delayed</span>
              <span className="text-lg font-bold text-red-500">{delayedSubprojects}</span>
            </div>
            <div className="flex flex-col gap-0.5 pr-4 border-r border-gray-200">
              <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Total Planned</span>
              <span className="text-lg font-bold text-gray-900">{formatCurrency(totalPlanned)}</span>
            </div>
            <div className="flex flex-col gap-0.5">
              <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Total Actual</span>
              <span className="text-lg font-bold text-gray-900">{formatCurrency(totalActual)}</span>
            </div>
          </div>

          <div className="mt-4 border border-gray-200 rounded-xl overflow-hidden">
            <div className="grid grid-cols-[100px_1fr_60px_100px_100px_120px_120px] gap-3 px-4 py-3 bg-gray-50 text-xs font-semibold text-gray-500 uppercase tracking-wider border-b border-gray-200">
              <span>Code</span>
              <span>Name</span>
              <span>Type</span>
              <span>Planned</span>
              <span>Actual</span>
              <span>Progress</span>
              <span>Status</span>
            </div>
            {subprojects.map((sp, idx) => (
              <div 
                key={idx} 
                className="grid grid-cols-[100px_1fr_60px_100px_100px_120px_120px] gap-3 px-4 py-3 text-sm text-gray-900 border-b border-gray-100 items-center hover:bg-blue-50 cursor-pointer transition-colors last:border-b-0"
                onClick={() => handleSubprojectClick(sp.code)}
              >
                <span className="font-semibold text-[#3d5ac8] font-mono text-xs">{sp.code}</span>
                <span className="font-medium">{sp.sub_project}</span>
                <span className="font-semibold text-gray-500 text-xs bg-gray-100 px-2 py-0.5 rounded text-center">{sp.type}</span>
                <span className="font-medium text-blue-600">{formatCurrency(sp.planned)}</span>
                <span className="font-medium text-green-600">{formatCurrency(sp.actual)}</span>
                <span className="flex items-center gap-2">
                  <div className="w-[60px] h-1.5 bg-gray-100 rounded-full overflow-hidden">
                    <div className="h-full bg-gradient-to-r from-[#3d5ac8] to-[#6366f1] rounded-full transition-all duration-500" style={{ width: `${sp.progress_pct || 0}%` }} />
                  </div>
                  <span className="text-xs font-semibold text-gray-600 min-w-[36px]">{sp.progress_pct || 0}%</span>
                </span>
                <span className={`flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded-full ${getStatusClasses(sp.schedule_status)}`}>
                  {getStatusIcon(sp.schedule_status)}
                  {sp.schedule_status || 'Unknown'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {loadingSubprojects && (
        <div className="flex items-center justify-center min-h-[100px]">
          <div className="text-[#3d5ac8] text-base font-medium animate-pulse">Loading subprojects...</div>
        </div>
      )}

      {subprojectError && (
        <div className="flex items-center gap-2 p-3 bg-red-50 rounded-lg text-red-600 text-sm mb-4">
          <AlertCircle size={20} className="text-red-500" />
          <span>Failed to load subprojects: {subprojectError}</span>
        </div>
      )}

      {/* Gantt Chart - Phases */}
      {gantt_data && gantt_data.phases && gantt_data.phases.length > 0 && (
        <div className="bg-white rounded-xl p-6 border border-gray-200 mb-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Project Phases</h3>
          <div className="flex flex-col gap-2.5">
            {gantt_data.phases.map((phase, idx) => (
              <div key={idx} className="flex items-center gap-4">
                <span className="min-w-[150px] text-sm font-medium text-gray-900">{phase.name}</span>
                <div className="flex-1 h-7 bg-gray-100 rounded-lg overflow-hidden relative">
                  <div 
                    className="h-full rounded-lg transition-all duration-500 flex items-center justify-end pr-2"
                    style={{ 
                      width: `${phase.completion * 100}%`,
                      background: phase.completion === 1 ? '#22c55e' : '#3b82f6'
                    }}
                  >
                    <span className="text-[11px] font-semibold text-white">{Math.round(phase.completion * 100)}%</span>
                  </div>
                </div>
                <span className="min-w-[160px] text-xs text-gray-400">
                  {formatDate(phase.start)} - {formatDate(phase.end)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="flex flex-wrap justify-between items-center pt-4 border-t border-gray-200 text-xs text-gray-400">
        <span>iDempiere ERP</span>
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 text-[11px] font-medium"><CircleCheck size={12} /> Connected</span>
          <span className="px-2.5 py-0.5 rounded-full bg-gray-100 text-gray-600 text-[11px] font-medium">Ready</span>
          <span>Project ID: {project.id}</span>
          <span>Role: PMO Lead</span>
        </div>
      </div>
    </div>
  );
};

export default ProjectDetailsPage;