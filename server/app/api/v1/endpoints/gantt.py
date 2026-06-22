# Purpose: Gantt chart API endpoints for project phases
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from pydantic import BaseModel
from app.db.session import get_db

# Create router instance
router = APIRouter()

# Pydantic Models for Gantt
class GanttPhase(BaseModel):
    c_projectphase_id: int
    phase_name: str
    startdate: Optional[date] = None
    enddate: Optional[date] = None
    progress_pct: float
    completed_thru: Optional[date] = None
    
    class Config:
        from_attributes = True

class GanttProjectResponse(BaseModel):
    project_id: int
    phases: List[GanttPhase]
    total_phases: int

@router.get("/gantt/project/{project_id}")
async def get_project_gantt(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get Gantt chart data for a specific project.
    Returns all phases with their start/end dates and completion status.
    Uses the gantt.sql query directly.
    """
    try:
        query = text("""
            SELECT
                ph.c_projectphase_id,
                ph.name AS phase_name,
                ph.startdate,
                ph.enddate,
                COALESCE(ph.progress, 0) AS progress_pct,
                ph.startdate + (
                    (
                        ph.enddate::date - ph.startdate::date
                    ) * COALESCE(ph.progress, 0) / 100
                )::int AS completed_thru
            FROM c_projectphase ph
            WHERE ph.c_project_id = :project_id
              AND ph.isactive = 'Y'
            ORDER BY ph.seqno
        """)
        
        result = db.execute(query, {"project_id": project_id})
        rows = result.fetchall()
        
        if not rows:
            raise HTTPException(
                status_code=404,
                detail=f"No phases found for project ID {project_id}"
            )
        
        phases = [
            GanttPhase(
                c_projectphase_id=row.c_projectphase_id,
                phase_name=row.phase_name,
                startdate=row.startdate,
                enddate=row.enddate,
                progress_pct=float(row.progress_pct) if row.progress_pct else 0.0,
                completed_thru=row.completed_thru
            )
            for row in rows
        ]
        
        return GanttProjectResponse(
            project_id=project_id,
            phases=phases,
            total_phases=len(phases)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching Gantt data: {str(e)}"
        )

@router.get("/gantt/projects")
async def get_multiple_projects_gantt(
    project_ids: Optional[str] = Query(None, description="Comma-separated project IDs"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of projects"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db)
):
    """
    Get Gantt data for multiple projects.
    Returns summary statistics for each project.
    """
    try:
        base_query = """
            SELECT 
                ph.c_project_id,
                p.value AS project_code,
                p.name AS project_name,
                COUNT(*) as phase_count,
                MIN(ph.startdate) as earliest_start,
                MAX(ph.enddate) as latest_end,
                AVG(COALESCE(ph.progress, 0)) as avg_progress
            FROM c_projectphase ph
            JOIN c_project p ON p.c_project_id = ph.c_project_id
            WHERE ph.isactive = 'Y'
              AND p.isactive = 'Y'
        """
        
        params = {}
        
        if project_ids:
            ids = [int(id.strip()) for id in project_ids.split(',')]
            placeholders = ','.join([f':id_{i}' for i in range(len(ids))])
            base_query += f" AND ph.c_project_id IN ({placeholders})"
            for i, id_val in enumerate(ids):
                params[f'id_{i}'] = id_val
        
        base_query += """
            GROUP BY ph.c_project_id, p.value, p.name
            ORDER BY p.value
            LIMIT :limit OFFSET :offset
        """
        
        params['limit'] = limit
        params['offset'] = offset
        
        query = text(base_query)
        result = db.execute(query, params)
        rows = result.fetchall()
        
        projects = []
        for row in rows:
            projects.append({
                "project_id": row.c_project_id,
                "project_code": row.project_code,
                "project_name": row.project_name,
                "phase_count": row.phase_count,
                "earliest_start": row.earliest_start,
                "latest_end": row.latest_end,
                "avg_progress": float(row.avg_progress) if row.avg_progress else 0.0
            })
        
        return {
            "projects": projects,
            "count": len(projects),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching projects Gantt data: {str(e)}"
        )

@router.get("/gantt/phases/{phase_id}")
async def get_phase_details(
    phase_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information for a specific phase.
    """
    try:
        query = text("""
            SELECT
                ph.c_projectphase_id,
                ph.name AS phase_name,
                ph.c_project_id,
                ph.seqno,
                ph.startdate,
                ph.enddate,
                COALESCE(ph.progress, 0) AS progress_pct,
                ph.startdate + (
                    (
                        ph.enddate::date - ph.startdate::date
                    ) * COALESCE(ph.progress, 0) / 100
                )::int AS completed_thru,
                p.value AS project_code,
                p.name AS project_name
            FROM c_projectphase ph
            JOIN c_project p ON p.c_project_id = ph.c_project_id
            WHERE ph.c_projectphase_id = :phase_id
              AND ph.isactive = 'Y'
        """)
        
        result = db.execute(query, {"phase_id": phase_id})
        row = result.first()
        
        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Phase ID {phase_id} not found"
            )
        
        return {
            "c_projectphase_id": row.c_projectphase_id,
            "phase_name": row.phase_name,
            "c_project_id": row.c_project_id,
            "project_code": row.project_code,
            "project_name": row.project_name,
            "seqno": row.seqno,
            "startdate": row.startdate,
            "enddate": row.enddate,
            "progress_pct": float(row.progress_pct) if row.progress_pct else 0.0,
            "completed_thru": row.completed_thru
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching phase details: {str(e)}"
        )

@router.get("/gantt/project/{project_id}/timeline")
async def get_project_timeline(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get project timeline summary including overall start/end and completion.
    """
    try:
        query = text("""
            SELECT 
                ph.c_project_id,
                p.value AS project_code,
                p.name AS project_name,
                MIN(ph.startdate) as project_start,
                MAX(ph.enddate) as project_end,
                AVG(COALESCE(ph.progress, 0)) as avg_progress,
                COUNT(*) as total_phases,
                COUNT(CASE WHEN ph.progress >= 100 THEN 1 END) as completed_phases,
                COUNT(CASE WHEN ph.progress > 0 AND ph.progress < 100 THEN 1 END) as in_progress_phases,
                COUNT(CASE WHEN ph.progress = 0 OR ph.progress IS NULL THEN 1 END) as not_started_phases
            FROM c_projectphase ph
            JOIN c_project p ON p.c_project_id = ph.c_project_id
            WHERE ph.c_project_id = :project_id
              AND ph.isactive = 'Y'
            GROUP BY ph.c_project_id, p.value, p.name
        """)
        
        result = db.execute(query, {"project_id": project_id})
        row = result.first()
        
        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Project ID {project_id} not found or has no phases"
            )
        
        total_phases = row.total_phases or 0
        completed_phases = row.completed_phases or 0
        in_progress_phases = row.in_progress_phases or 0
        not_started_phases = row.not_started_phases or 0
        
        return {
            "project_id": row.c_project_id,
            "project_code": row.project_code,
            "project_name": row.project_name,
            "project_start": row.project_start,
            "project_end": row.project_end,
            "avg_progress": float(row.avg_progress) if row.avg_progress else 0.0,
            "total_phases": total_phases,
            "completed_phases": completed_phases,
            "in_progress_phases": in_progress_phases,
            "not_started_phases": not_started_phases,
            "progress_percentage": (completed_phases / total_phases * 100) if total_phases > 0 else 0,
            "status": "Completed" if completed_phases == total_phases and total_phases > 0 else
                     "On Track" if (row.avg_progress or 0) >= 50 else "Behind"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project timeline: {str(e)}"
        )

@router.get("/gantt/project/{project_id}/phases/summary")
async def get_phases_summary(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a summary of phases grouped by status for a project.
    """
    try:
        query = text("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN ph.progress >= 100 THEN 1 END) as completed,
                COUNT(CASE WHEN ph.progress > 0 AND ph.progress < 100 THEN 1 END) as in_progress,
                COUNT(CASE WHEN ph.progress = 0 OR ph.progress IS NULL THEN 1 END) as not_started,
                AVG(COALESCE(ph.progress, 0)) as avg_progress,
                MIN(ph.startdate) as earliest_start,
                MAX(ph.enddate) as latest_end
            FROM c_projectphase ph
            WHERE ph.c_project_id = :project_id
              AND ph.isactive = 'Y'
        """)
        
        result = db.execute(query, {"project_id": project_id})
        row = result.first()
        
        if not row or row.total == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No phases found for project ID {project_id}"
            )
        
        return {
            "project_id": project_id,
            "total_phases": row.total,
            "completed": row.completed or 0,
            "in_progress": row.in_progress or 0,
            "not_started": row.not_started or 0,
            "avg_progress": float(row.avg_progress) if row.avg_progress else 0.0,
            "earliest_start": row.earliest_start,
            "latest_end": row.latest_end
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching phases summary: {str(e)}"
        )

@router.get("/gantt/project/{project_id}/export")
async def export_project_gantt(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Export Gantt data for a project in a structured format.
    """
    try:
        query = text("""
            SELECT
                ph.c_projectphase_id,
                ph.name AS phase_name,
                ph.seqno,
                ph.startdate,
                ph.enddate,
                COALESCE(ph.progress, 0) AS progress_pct,
                ph.startdate + (
                    (
                        ph.enddate::date - ph.startdate::date
                    ) * COALESCE(ph.progress, 0) / 100
                )::int AS completed_thru,
                CASE 
                    WHEN ph.progress >= 100 THEN 'Completed'
                    WHEN ph.progress > 0 AND ph.progress < 100 THEN 'In Progress'
                    ELSE 'Not Started'
                END AS status,
                p.value AS project_code,
                p.name AS project_name
            FROM c_projectphase ph
            JOIN c_project p ON p.c_project_id = ph.c_project_id
            WHERE ph.c_project_id = :project_id
              AND ph.isactive = 'Y'
            ORDER BY ph.seqno
        """)
        
        result = db.execute(query, {"project_id": project_id})
        rows = result.fetchall()
        
        if not rows:
            raise HTTPException(
                status_code=404,
                detail=f"No phases found for project ID {project_id}"
            )
        
        phases = []
        for row in rows:
            phases.append({
                "id": row.c_projectphase_id,
                "name": row.phase_name,
                "sequence": row.seqno,
                "start_date": row.startdate.isoformat() if row.startdate else None,
                "end_date": row.enddate.isoformat() if row.enddate else None,
                "progress": float(row.progress_pct),
                "completed_through": row.completed_thru.isoformat() if row.completed_thru else None,
                "status": row.status
            })
        
        return {
            "project_id": project_id,
            "project_code": rows[0].project_code,
            "project_name": rows[0].project_name,
            "phases": phases,
            "total_phases": len(phases),
            "exported_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error exporting Gantt data: {str(e)}"
        )