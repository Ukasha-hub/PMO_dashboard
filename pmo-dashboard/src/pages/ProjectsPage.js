import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  RefreshCw, CircleCheck, Search, Filter, User,
  ChevronLeft as ChevronLeftIcon, ChevronRight, AlertCircle
} from 'lucide-react';

const ProjectsPage = () => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(0);
  const [totalProjects, setTotalProjects] = useState(0);
  const [selectedOrg, setSelectedOrg] = useState('all');
  const [organizations, setOrganizations] = useState([]);
  const navigate = useNavigate();
  const limit = 20;

  const fetchProjects = async (page = 0, search = '', org = 'all') => {
    setLoading(true);
    setError(null);
    try {
      const offset = page * limit;
      let url = `http://172.16.9.132:8087/api/v1/projects?include_summary=false&limit=${limit}&offset=${offset}`;
      
      if (search) {
        url += `&search=${encodeURIComponent(search)}`;
      }
      
      if (org !== 'all') {
        url += `&org=${encodeURIComponent(org)}`;
      }
      
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setProjects(data.projects || []);
      setTotalProjects(data.total_count || data.projects?.length || 0);
      
      const orgs = data.projects?.map(p => p.organization || 'Unknown') || [];
      const uniqueOrgs = [...new Set(orgs)];
      setOrganizations(uniqueOrgs);
    } catch (err) {
      console.error('Error fetching projects:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProjects(currentPage, searchTerm, selectedOrg);
  }, [currentPage, searchTerm, selectedOrg]);

  const handleSearch = (e) => {
    e.preventDefault();
    setCurrentPage(0);
    fetchProjects(0, searchTerm, selectedOrg);
  };

  const handlePageChange = (newPage) => {
    if (newPage >= 0 && newPage < Math.ceil(totalProjects / limit)) {
      setCurrentPage(newPage);
    }
  };

  const handleOrgChange = (e) => {
    setSelectedOrg(e.target.value);
    setCurrentPage(0);
  };

  const handleProjectClick = (projectId) => {
    navigate(`/projects/${projectId}`);
  };

  const totalPages = Math.ceil(totalProjects / limit);

  if (loading && projects.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[300px]">
        <div className="text-[#3d5ac8] text-base font-medium animate-pulse">Loading projects...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-center p-10">
        <AlertCircle size={32} className="text-red-500 mb-3" />
        <h3 className="text-gray-900 text-lg mb-2">Failed to load projects</h3>
        <p className="text-gray-500 text-sm mb-4">{error}</p>
        <button className="px-6 py-2 bg-[#3d5ac8] text-white rounded-lg font-medium hover:bg-[#2d4ab8] transition-colors" onClick={() => fetchProjects(currentPage, searchTerm, selectedOrg)}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="animate-slideUp">
      <div className="flex justify-between items-start mb-6">
        <div className="flex-1">
          <h2 className="text-2xl font-bold text-gray-900">Projects</h2>
          <p className="text-sm text-gray-400 mt-1">C_Project register - all organizations</p>
        </div>
        <button className="flex items-center gap-1.5 px-4 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors whitespace-nowrap mt-1 group" onClick={() => fetchProjects(currentPage, searchTerm, selectedOrg)}>
          <RefreshCw size={16} className="group-hover:rotate-180 transition-transform duration-500" />
          Refresh
        </button>
      </div>

      <div className="flex flex-wrap items-center gap-3 mb-4 p-3 bg-white rounded-xl border border-gray-200">
        <form className="flex flex-1 min-w-[200px] gap-2" onSubmit={handleSearch}>
          <div className="flex-1 relative flex items-center">
            <Search size={18} className="absolute left-3 text-gray-400" />
            <input
              type="text"
              placeholder="Search projects..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-9 pr-3 py-2 border border-gray-200 rounded-lg text-sm outline-none focus:border-[#3d5ac8] focus:ring-2 focus:ring-[#3d5ac8]/10 bg-gray-50 focus:bg-white transition-colors"
            />
          </div>
          <button type="submit" className="px-5 py-2 bg-[#3d5ac8] text-white rounded-lg text-sm font-medium hover:bg-[#2d4ab8] transition-colors whitespace-nowrap">Search</button>
        </form>
        <div className="flex gap-2">
          <select className="px-3 py-2 border border-gray-200 rounded-lg text-sm bg-gray-50 text-gray-600 cursor-pointer outline-none focus:border-[#3d5ac8]" value={selectedOrg} onChange={handleOrgChange}>
            <option value="all">All Organizations</option>
            {organizations.map((org, idx) => (
              <option key={idx} value={org}>{org}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="text-sm text-gray-500 mb-4 px-1">
        <span>{totalProjects} project(s) found</span>
        {searchTerm && <span className="text-[#3d5ac8] font-medium"> - Search: "{searchTerm}"</span>}
      </div>

      <div className="flex flex-col gap-4 mb-6">
        {projects.length === 0 ? (
          <div className="flex items-center justify-center p-16 bg-white rounded-xl border-2 border-dashed border-gray-200 text-gray-400">
            <p className="text-base font-medium">No projects found</p>
          </div>
        ) : (
          projects.map((project) => (
            <div 
              key={project.c_project_id} 
              className="bg-white rounded-xl p-5 border border-gray-200 hover:shadow-lg hover:border-[#3d5ac8] cursor-pointer transition-all"
              onClick={() => handleProjectClick(project.c_project_id)}
            >
              <div className="flex justify-between items-start flex-wrap gap-2 mb-1.5">
                <div className="text-sm font-semibold text-[#3d5ac8] font-mono">#{project.project_code || project.c_project_id}</div>
                <div className="flex gap-1.5 flex-wrap">
                  {project.issummary === 'Y' && <span className="text-[10px] font-semibold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-600 uppercase tracking-wider">Summary</span>}
                  {project.phase_count > 0 && <span className="text-[10px] font-semibold px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-600 uppercase tracking-wider">{project.phase_count} Phases</span>}
                  {project.subproject_count > 0 && <span className="text-[10px] font-semibold px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 uppercase tracking-wider">{project.subproject_count} Subprojects</span>}
                </div>
              </div>
              <div className="text-lg font-semibold text-gray-900 mb-1">{project.project_name}</div>
              <div className="flex flex-wrap gap-4 text-sm text-gray-500 mb-3">
                <span className="font-medium text-gray-600">{project.organization || 'N/A'}</span>
                <span className="text-gray-400">ID: {project.c_project_id}</span>
                {project.parent_project_id && <span className="text-gray-400">Parent: #{project.parent_project_id}</span>}
              </div>
              <div className="mb-3">
                <div className="w-full h-1.5 bg-gray-100 rounded-full overflow-hidden">
                  <div 
                    className="h-full rounded-full transition-all duration-500"
                    style={{ 
                      width: `${Math.min(project.subproject_count * 10 || 0, 100)}%`,
                      background: project.subproject_count > 0 ? 'linear-gradient(90deg, #3d5ac8, #6366f1)' : '#e5e7eb'
                    }} 
                  />
                </div>
              </div>
              <div className="flex gap-6 pt-3 border-t border-gray-100">
                <div className="flex items-center gap-1.5">
                  <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Phases</span>
                  <span className="text-sm font-semibold text-gray-900">{project.phase_count || 0}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Subprojects</span>
                  <span className="text-sm font-semibold text-gray-900">{project.subproject_count || 0}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="text-[11px] text-gray-400 font-medium uppercase tracking-wider">Status</span>
                  <span className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full ${project.issummary === 'Y' ? 'bg-amber-100 text-amber-600' : 'bg-green-100 text-green-600'}`}>
                    {project.issummary === 'Y' ? 'Summary' : 'Active'}
                  </span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-4 my-5 p-3 bg-white rounded-xl border border-gray-200">
          <button 
            className="flex items-center gap-1 px-4 py-1.5 border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            onClick={() => handlePageChange(currentPage - 1)}
            disabled={currentPage === 0}
          >
            <ChevronLeftIcon size={16} /> Previous
          </button>
          <span className="text-sm text-gray-500 font-medium">
            Page {currentPage + 1} of {totalPages}
          </span>
          <button 
            className="flex items-center gap-1 px-4 py-1.5 border border-gray-200 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50 hover:border-blue-200 hover:text-[#3d5ac8] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            onClick={() => handlePageChange(currentPage + 1)}
            disabled={currentPage >= totalPages - 1}
          >
            Next <ChevronRight size={16} />
          </button>
        </div>
      )}

      <div className="flex flex-wrap justify-between items-center pt-4 border-t border-gray-200 text-xs text-gray-400">
        <div className="flex items-center gap-4">
          <span className="font-medium text-gray-600">iDempiere ERP</span>
          <span className="text-gray-400">Live sync - last run 04 Jun, 09:12</span>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-green-100 text-green-600 text-[11px] font-medium"><CircleCheck size={12} /> Connected</span>
          <span className="text-gray-500">{projects.length} project(s) displayed - org filter: {selectedOrg}</span>
          <div className="flex items-center gap-1.5">
            <button className="flex items-center gap-1 px-3.5 py-1.5 border border-gray-200 rounded-lg text-xs font-medium text-[#3d5ac8] hover:bg-gray-50 transition-colors"><Filter size={14} /> ORG</button>
            <button className="flex items-center gap-1 px-3.5 py-1.5 border border-gray-200 rounded-lg text-xs font-medium text-gray-600 hover:bg-gray-50 transition-colors"><User size={14} /> ROLE</button>
            <button className="px-2.5 py-1.5 border border-gray-200 rounded-lg text-gray-600 hover:bg-gray-50 transition-colors disabled:opacity-50" onClick={() => handlePageChange(currentPage - 1)} disabled={currentPage === 0}>
              <ChevronLeftIcon size={16} />
            </button>
            <button className="flex items-center gap-1 px-2.5 py-1.5 border border-gray-200 rounded-lg text-gray-600 hover:bg-gray-50 transition-colors disabled:opacity-50" onClick={() => handlePageChange(currentPage + 1)} disabled={currentPage >= totalPages - 1}>
              Next <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProjectsPage;