# Purpose: Sub-project API endpoints for project hierarchy
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.db.session import get_db

# Create router instance
router = APIRouter()

# Pydantic Models for SubProjects
class SubProject(BaseModel):
    code: str
    sub_project: str
    type: Optional[str] = None
    planned: float
    actual: Optional[float] = None
    progress_pct: float
    schedule_status: str

class SubProjectTask(BaseModel):
    code: str
    sub_project: str
    phase_name: str
    planned: float
    committed: float
    progress_pct: float
    schedule_status: str

class SubProjectListResponse(BaseModel):
    subprojects: List[SubProject]
    count: int
    parent_project_id: int

@router.get("/subprojects/parent/{parent_id}")
async def get_parent_subprojects(
    parent_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all sub-projects for a parent project.
    Uses the SubProjects.sql query.
    """
    try:
        query = text("""
            SELECT
                p.value AS code,
                p.name AS sub_project,
                p.projectcategory AS type,
                COALESCE(p.plannedamt, 0) AS planned,
                COALESCE(p.invoicedamt, 0) AS actual,
                COALESCE(p.progress, 0) AS progress_pct,
                CASE
                    WHEN p.processed = 'Y' THEN 'Closed'
                    WHEN p.actualfinishdate IS NOT NULL
                         AND p.actualfinishdate > p.datefinish THEN 'Delayed'
                    WHEN p.actualfinishdate IS NULL
                         AND CURRENT_DATE > p.datefinish THEN 'Overdue'
                    ELSE 'Active'
                END AS schedule_status
            FROM c_project p
            WHERE p.t_parentproject_id = :parent_id
            ORDER BY p.value
        """)
        
        result = db.execute(query, {"parent_id": parent_id})
        rows = result.fetchall()
        
        if not rows:
            return {
                "parent_project_id": parent_id,
                "subprojects": [],
                "count": 0,
                "message": f"No sub-projects found for parent ID {parent_id}"
            }
        
        subprojects = [
            SubProject(
                code=row.code,
                sub_project=row.sub_project,
                type=row.type,
                planned=float(row.planned) if row.planned else 0.0,
                actual=float(row.actual) if row.actual else 0.0,
                progress_pct=float(row.progress_pct) if row.progress_pct else 0.0,
                schedule_status=row.schedule_status or "Active"
            )
            for row in rows
        ]
        
        return {
            "parent_project_id": parent_id,
            "subprojects": subprojects,
            "count": len(subprojects)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching sub-projects: {str(e)}"
        )

@router.get("/subprojects/tasks/{project_id}")
async def get_project_tasks(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all tasks for a project with their phase information.
    Uses the SubProjects (By Task).sql query.
    """
    try:
        query = text("""
            SELECT
                CAST(t.c_projecttask_id AS VARCHAR) AS code,
                t.name AS sub_project,
                ph.name AS phase_name,
                COALESCE(t.plannedamt, 0) AS planned,
                COALESCE(t.committedamt, 0) AS committed,
                COALESCE(t.progress, 0) AS progress_pct,
                CASE
                    WHEN t.actualfinishdate IS NOT NULL THEN 'Closed'
                    WHEN CURRENT_DATE > t.enddate THEN 'Delayed'
                    ELSE 'Active'
                END AS schedule_status
            FROM c_projecttask t
            JOIN c_projectphase ph
                ON t.c_projectphase_id = ph.c_projectphase_id
            WHERE ph.c_project_id = :project_id
            ORDER BY ph.seqno, t.seqno
        """)
        
        result = db.execute(query, {"project_id": project_id})
        rows = result.fetchall()
        
        if not rows:
            return {
                "project_id": project_id,
                "tasks": [],
                "count": 0,
                "message": f"No tasks found for project ID {project_id}"
            }
        
        tasks = [
            SubProjectTask(
                code=row.code,
                sub_project=row.sub_project,
                phase_name=row.phase_name,
                planned=float(row.planned) if row.planned else 0.0,
                committed=float(row.committed) if row.committed else 0.0,
                progress_pct=float(row.progress_pct) if row.progress_pct else 0.0,
                schedule_status=row.schedule_status or "Active"
            )
            for row in rows
        ]
        
        return {
            "project_id": project_id,
            "tasks": tasks,
            "count": len(tasks)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project tasks: {str(e)}"
        )

@router.get("/subprojects/search")
async def search_subprojects(
    search_term: Optional[str] = Query(None, description="Search in project code or name"),
    status: Optional[str] = Query(None, description="Filter by status (Active/Closed/Delayed/Overdue)"),
    min_progress: Optional[float] = Query(None, ge=0, le=100, description="Minimum progress percentage"),
    max_progress: Optional[float] = Query(None, ge=0, le=100, description="Maximum progress percentage"),
    parent_id: Optional[int] = Query(None, description="Filter by parent project"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Search and filter sub-projects with multiple criteria.
    Uses the SubProjects.sql query with additional filters.
    """
    try:
        base_query = """
            SELECT
                p.value AS code,
                p.name AS sub_project,
                p.projectcategory AS type,
                COALESCE(p.plannedamt, 0) AS planned,
                COALESCE(p.invoicedamt, 0) AS actual,
                COALESCE(p.progress, 0) AS progress_pct,
                CASE
                    WHEN p.processed = 'Y' THEN 'Closed'
                    WHEN p.actualfinishdate IS NOT NULL
                         AND p.actualfinishdate > p.datefinish THEN 'Delayed'
                    WHEN p.actualfinishdate IS NULL
                         AND CURRENT_DATE > p.datefinish THEN 'Overdue'
                    ELSE 'Active'
                END AS schedule_status
            FROM c_project p
            WHERE 1=1
        """
        
        params = {}
        
        if parent_id:
            base_query += " AND p.t_parentproject_id = :parent_id"
            params['parent_id'] = parent_id
        else:
            # Only show sub-projects (those with a parent)
            base_query += " AND p.t_parentproject_id IS NOT NULL"
        
        if search_term:
            base_query += " AND (p.value ILIKE :search OR p.name ILIKE :search)"
            params['search'] = f"%{search_term}%"
        
        if status:
            # We need to use the same CASE logic in the WHERE clause
            if status.lower() == 'closed':
                base_query += " AND p.processed = 'Y'"
            elif status.lower() == 'delayed':
                base_query += " AND p.actualfinishdate IS NOT NULL AND p.actualfinishdate > p.datefinish"
            elif status.lower() == 'overdue':
                base_query += " AND p.actualfinishdate IS NULL AND CURRENT_DATE > p.datefinish"
            elif status.lower() == 'active':
                base_query += " AND p.processed != 'Y' AND (p.actualfinishdate IS NULL OR p.actualfinishdate <= p.datefinish)"
        
        if min_progress is not None:
            base_query += " AND COALESCE(p.progress, 0) >= :min_progress"
            params['min_progress'] = min_progress
        
        if max_progress is not None:
            base_query += " AND COALESCE(p.progress, 0) <= :max_progress"
            params['max_progress'] = max_progress
        
        base_query += """
            ORDER BY p.value
            LIMIT :limit OFFSET :offset
        """
        
        params['limit'] = limit
        params['offset'] = offset
        
        query = text(base_query)
        result = db.execute(query, params)
        rows = result.fetchall()
        
        subprojects = [
            SubProject(
                code=row.code,
                sub_project=row.sub_project,
                type=row.type,
                planned=float(row.planned) if row.planned else 0.0,
                actual=float(row.actual) if row.actual else 0.0,
                progress_pct=float(row.progress_pct) if row.progress_pct else 0.0,
                schedule_status=row.schedule_status or "Active"
            )
            for row in rows
        ]
        
        return {
            "subprojects": subprojects,
            "count": len(subprojects),
            "limit": limit,
            "offset": offset,
            "filters": {
                "search_term": search_term,
                "status": status,
                "min_progress": min_progress,
                "max_progress": max_progress,
                "parent_id": parent_id
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching sub-projects: {str(e)}"
        )

@router.get("/subprojects/stats/summary")
async def get_subproject_stats(
    parent_id: Optional[int] = Query(None, description="Filter by parent project"),
    db: Session = Depends(get_db)
):
    """
    Get overall summary statistics across all sub-projects.
    """
    try:
        base_query = """
            SELECT
                COUNT(*) as total_subprojects,
                COUNT(DISTINCT p.t_parentproject_id) as total_parents,
                SUM(COALESCE(p.plannedamt, 0)) as total_planned,
                SUM(COALESCE(p.invoicedamt, 0)) as total_actual,
                SUM(COALESCE(p.plannedamt, 0) - COALESCE(p.invoicedamt, 0)) as total_variance,
                AVG(COALESCE(p.progress, 0)) as avg_progress,
                COUNT(CASE WHEN p.processed = 'Y' THEN 1 END) as closed_count,
                COUNT(CASE WHEN p.actualfinishdate IS NOT NULL
                     AND p.actualfinishdate > p.datefinish THEN 1 END) as delayed_count,
                COUNT(CASE WHEN p.actualfinishdate IS NULL
                     AND CURRENT_DATE > p.datefinish THEN 1 END) as overdue_count
            FROM c_project p
            WHERE p.t_parentproject_id IS NOT NULL
        """
        
        params = {}
        if parent_id:
            base_query += " AND p.t_parentproject_id = :parent_id"
            params['parent_id'] = parent_id
        
        query = text(base_query)
        result = db.execute(query, params)
        row = result.first()
        
        return {
            "total_subprojects": row.total_subprojects or 0,
            "total_parents": row.total_parents or 0,
            "total_planned": float(row.total_planned) if row.total_planned else 0.0,
            "total_actual": float(row.total_actual) if row.total_actual else 0.0,
            "total_variance": float(row.total_variance) if row.total_variance else 0.0,
            "avg_progress": float(row.avg_progress) if row.avg_progress else 0.0,
            "status_counts": {
                "closed": row.closed_count or 0,
                "delayed": row.delayed_count or 0,
                "overdue": row.overdue_count or 0,
                "active": (row.total_subprojects or 0) - (row.closed_count or 0) - (row.delayed_count or 0) - (row.overdue_count or 0)
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching statistics: {str(e)}"
        )

@router.get("/subprojects/{project_id}")
async def get_subproject_detail(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information for a specific sub-project.
    """
    try:
        query = text("""
            SELECT
                p.value AS code,
                p.name AS sub_project,
                p.projectcategory AS type,
                COALESCE(p.plannedamt, 0) AS planned,
                COALESCE(p.invoicedamt, 0) AS actual,
                COALESCE(p.progress, 0) AS progress_pct,
                CASE
                    WHEN p.processed = 'Y' THEN 'Closed'
                    WHEN p.actualfinishdate IS NOT NULL
                         AND p.actualfinishdate > p.datefinish THEN 'Delayed'
                    WHEN p.actualfinishdate IS NULL
                         AND CURRENT_DATE > p.datefinish THEN 'Overdue'
                    ELSE 'Active'
                END AS schedule_status,
                p.datecontract AS start_date,
                p.datefinish AS end_date,
                p.actualfinishdate AS actual_finish_date,
                p.t_parentproject_id AS parent_id
            FROM c_project p
            WHERE p.c_project_id = :project_id
        """)
        
        result = db.execute(query, {"project_id": project_id})
        row = result.first()
        
        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Sub-project {project_id} not found"
            )
        
        return {
            "code": row.code,
            "sub_project": row.sub_project,
            "type": row.type,
            "planned": float(row.planned) if row.planned else 0.0,
            "actual": float(row.actual) if row.actual else 0.0,
            "progress_pct": float(row.progress_pct) if row.progress_pct else 0.0,
            "schedule_status": row.schedule_status or "Active",
            "start_date": row.start_date,
            "end_date": row.end_date,
            "actual_finish_date": row.actual_finish_date,
            "parent_id": row.parent_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching sub-project details: {str(e)}"
        )