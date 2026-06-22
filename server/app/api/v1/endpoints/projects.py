# Purpose: Combined project API endpoints
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.db.session import get_db

router = APIRouter()

class ProjectSummary(BaseModel):
    c_project_id: int
    project_code: str
    project_name: str
    parent_project_id: Optional[int] = None
    is_summary: str
    phase_count: Optional[int] = 0
    subproject_count: Optional[int] = 0

@router.get("/projects")
async def get_all_projects(
    include_summary: bool = Query(False, description="Include summary/parent projects"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Get all projects with their phase and subproject counts.
    """
    try:
        query = text("""
            WITH project_info AS (
                SELECT 
                    p.c_project_id,
                    p.value as project_code,
                    p.name as project_name,
                    p.issummary,
                    p.t_parentproject_id as parent_project_id,
                    (SELECT COUNT(*) FROM c_projectphase WHERE c_project_id = p.c_project_id AND isactive = 'Y') as phase_count,
                    (SELECT COUNT(*) FROM c_project WHERE t_parentproject_id = p.c_project_id AND isactive = 'Y') as subproject_count
                FROM c_project p
                WHERE p.isactive = 'Y'
                AND (:include_summary = true OR p.issummary = 'N')
                ORDER BY p.value
                LIMIT :limit OFFSET :offset
            )
            SELECT * FROM project_info
        """)
        
        result = db.execute(
            query, 
            {
                "include_summary": include_summary,
                "limit": limit,
                "offset": offset
            }
        )
        rows = result.fetchall()
        
        return {
            "projects": [
                {
                    "c_project_id": row.c_project_id,
                    "project_code": row.project_code,
                    "project_name": row.project_name,
                    "issummary": row.issummary,
                    "parent_project_id": row.parent_project_id,
                    "phase_count": row.phase_count or 0,
                    "subproject_count": row.subproject_count or 0
                }
                for row in rows
            ],
            "count": len(rows),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching projects: {str(e)}"
        )

@router.get("/projects/{project_id}/dashboard")
async def get_project_dashboard(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get comprehensive dashboard data for a project including:
    - Project details
    - Gantt chart data
    - Sub-project summaries (if it's a parent)
    """
    try:
        # Get project details - removed non-existent columns
        project_query = text("""
            SELECT 
                p.c_project_id,
                p.value as project_code,
                p.name as project_name,
                p.issummary,
                p.datecontract,
                p.datefinish,
                p.created,
                p.plannedamt,
                p.t_parentproject_id as parent_project_id
            FROM c_project p
            WHERE p.c_project_id = :project_id
            AND p.isactive = 'Y'
        """)
        
        project_result = db.execute(project_query, {"project_id": project_id})
        project = project_result.first()
        
        if not project:
            raise HTTPException(
                status_code=404,
                detail=f"Project {project_id} not found"
            )
        
        # Get Gantt data if available
        gantt_query = text("""
            SELECT 
                phase_name,
                bar_start,
                bar_end,
                pct_complete,
                completed_thru
            FROM v_project_gantt
            WHERE c_project_id = :project_id
            ORDER BY seqno
        """)
        
        gantt_result = db.execute(gantt_query, {"project_id": project_id})
        gantt_phases = gantt_result.fetchall()
        
        # Get sub-projects if it's a summary project
        subprojects = []
        if project.issummary == 'Y':
            sub_query = text("""
                SELECT 
                    c_project_id,
                    project_code,
                    project_name,
                    pct_complete,
                    schedule_status
                FROM v_subprojects
                WHERE parentproject_id = :project_id
            """)
            
            sub_result = db.execute(sub_query, {"project_id": project_id})
            subprojects = sub_result.fetchall()
        
        # Calculate completion from phases if available
        avg_completion = 0
        if gantt_phases:
            total_completion = sum(float(phase.pct_complete) if phase.pct_complete else 0 for phase in gantt_phases)
            avg_completion = total_completion / len(gantt_phases) if gantt_phases else 0
        
        # Build response
        response = {
            "project": {
                "id": project.c_project_id,
                "code": project.project_code,
                "name": project.project_name,
                "is_summary": project.issummary == 'Y',
                "parent_project_id": project.parent_project_id,
                "start_date": project.datecontract,
                "finish_date": project.datefinish,
                "planned_amount": float(project.plannedamt) if project.plannedamt else 0.0,
                "percent_complete": round(avg_completion * 100, 2)  # Calculate from phases
            },
            "gantt_data": {
                "phases": [
                    {
                        "name": phase.phase_name,
                        "start": phase.bar_start,
                        "end": phase.bar_end,
                        "completed": phase.completed_thru,
                        "completion": float(phase.pct_complete) if phase.pct_complete else 0.0
                    }
                    for phase in gantt_phases
                ],
                "phase_count": len(gantt_phases)
            },
            "subprojects": [
                {
                    "id": sp.c_project_id,
                    "code": sp.project_code,
                    "name": sp.project_name,
                    "completion": float(sp.pct_complete) if sp.pct_complete else 0.0,
                    "status": sp.schedule_status or "Unspecified"
                }
                for sp in subprojects
            ] if project.issummary == 'Y' else None,
            "subproject_count": len(subprojects) if project.issummary == 'Y' else 0
        }
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project dashboard: {str(e)}"
        )