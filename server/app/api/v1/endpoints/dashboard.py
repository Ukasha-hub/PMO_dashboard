# Purpose: Dashboard API endpoints for project portfolio metrics
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel
from app.db.session import get_db

# Create router instance
router = APIRouter()

# Pydantic Models for Dashboard
class PortfolioMetrics(BaseModel):
    active_projects: int
    planned_budget: float
    committed_amount: float
    actual_amount: float
    committed_pct: float
    actual_pct: float
    portfolio_cpi: float
    variance: float
    total_projects: Optional[int] = None

class ProjectStatusSummary(BaseModel):
    total_projects: int
    active_projects: int
    completed_projects: int
    delayed_projects: int
    overdue_projects: int
    on_hold_projects: int

class BudgetSummary(BaseModel):
    total_planned: float
    total_committed: float
    total_actual: float
    total_variance: float
    committed_percentage: float
    actual_percentage: float
    portfolio_cpi: float

@router.get("/dashboard/metrics")
async def get_dashboard_metrics(
    db: Session = Depends(get_db)
):
    """
    Get main portfolio dashboard metrics.
    Uses the Dashboard.sql query with additional calculations.
    """
    try:
        query = text("""
            SELECT
                COUNT(DISTINCT p.c_project_id) AS active_projects,
                SUM(COALESCE(p.plannedamt, 0)) AS planned_budget,
                SUM(COALESCE(p.committedamt, 0)) AS committed_amount,
                SUM(COALESCE(p.invoicedamt, 0)) AS actual_amount,
                ROUND(
                    SUM(COALESCE(p.committedamt, 0))
                    / NULLIF(SUM(COALESCE(p.plannedamt, 0)), 0)
                    * 100
                , 2) AS committed_pct,
                ROUND(
                    SUM(COALESCE(p.invoicedamt, 0))
                    / NULLIF(SUM(COALESCE(p.plannedamt, 0)), 0)
                    * 100
                , 2) AS actual_pct,
                ROUND(
                    SUM(COALESCE(p.plannedamt, 0))
                    / NULLIF(SUM(COALESCE(p.invoicedamt, 0)), 0)
                , 2) AS portfolio_cpi,
                COUNT(*) AS total_projects
            FROM c_project p
            WHERE p.isactive = 'Y'
              AND p.issummary = 'N'
        """)
        
        result = db.execute(query)
        row = result.first()
        
        if not row:
            return {
                "active_projects": 0,
                "planned_budget": 0.0,
                "committed_amount": 0.0,
                "actual_amount": 0.0,
                "committed_pct": 0.0,
                "actual_pct": 0.0,
                "portfolio_cpi": 0.0,
                "variance": 0.0,
                "total_projects": 0
            }
        
        planned = float(row.planned_budget) if row.planned_budget else 0.0
        actual = float(row.actual_amount) if row.actual_amount else 0.0
        
        return {
            "active_projects": row.active_projects or 0,
            "total_projects": row.total_projects or 0,
            "planned_budget": planned,
            "committed_amount": float(row.committed_amount) if row.committed_amount else 0.0,
            "actual_amount": actual,
            "committed_pct": float(row.committed_pct) if row.committed_pct else 0.0,
            "actual_pct": float(row.actual_pct) if row.actual_pct else 0.0,
            "portfolio_cpi": float(row.portfolio_cpi) if row.portfolio_cpi else 0.0,
            "variance": planned - actual,
            "variance_pct": ((planned - actual) / planned * 100) if planned > 0 else 0.0
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching dashboard metrics: {str(e)}"
        )

@router.get("/dashboard/project-status")
async def get_project_status_summary(
    db: Session = Depends(get_db)
):
    """
    Get project status summary with counts by status.
    """
    try:
        query = text("""
            SELECT
                COUNT(*) AS total_projects,
                COUNT(CASE WHEN p.issummary = 'N' AND p.isactive = 'Y' THEN 1 END) AS active_projects,
                COUNT(CASE WHEN p.processed = 'Y' THEN 1 END) AS completed_projects,
                COUNT(CASE WHEN p.actualfinishdate IS NOT NULL 
                     AND p.actualfinishdate > p.datefinish THEN 1 END) AS delayed_projects,
                COUNT(CASE WHEN p.actualfinishdate IS NULL 
                     AND CURRENT_DATE > p.datefinish THEN 1 END) AS overdue_projects,
                COUNT(CASE WHEN p.issummary = 'Y' THEN 1 END) AS summary_projects
            FROM c_project p
            WHERE p.isactive = 'Y'
        """)
        
        result = db.execute(query)
        row = result.first()
        
        total = row.total_projects or 0
        
        return {
            "total_projects": total,
            "active_projects": row.active_projects or 0,
            "completed_projects": row.completed_projects or 0,
            "delayed_projects": row.delayed_projects or 0,
            "overdue_projects": row.overdue_projects or 0,
            "summary_projects": row.summary_projects or 0,
            "active_percentage": round((row.active_projects or 0) / total * 100, 2) if total > 0 else 0,
            "completion_percentage": round((row.completed_projects or 0) / total * 100, 2) if total > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project status summary: {str(e)}"
        )

@router.get("/dashboard/budget-summary")
async def get_budget_summary(
    db: Session = Depends(get_db)
):
    """
    Get detailed budget summary across all projects.
    """
    try:
        query = text("""
            SELECT
                SUM(COALESCE(p.plannedamt, 0)) AS total_planned,
                SUM(COALESCE(p.committedamt, 0)) AS total_committed,
                SUM(COALESCE(p.invoicedamt, 0)) AS total_actual,
                ROUND(
                    SUM(COALESCE(p.committedamt, 0))
                    / NULLIF(SUM(COALESCE(p.plannedamt, 0)), 0)
                    * 100
                , 2) AS committed_pct,
                ROUND(
                    SUM(COALESCE(p.invoicedamt, 0))
                    / NULLIF(SUM(COALESCE(p.plannedamt, 0)), 0)
                    * 100
                , 2) AS actual_pct,
                ROUND(
                    SUM(COALESCE(p.plannedamt, 0))
                    / NULLIF(SUM(COALESCE(p.invoicedamt, 0)), 0)
                , 2) AS portfolio_cpi,
                COUNT(DISTINCT p.c_project_id) AS project_count,
                MIN(COALESCE(p.plannedamt, 0)) AS min_budget,
                MAX(COALESCE(p.plannedamt, 0)) AS max_budget,
                AVG(COALESCE(p.plannedamt, 0)) AS avg_budget
            FROM c_project p
            WHERE p.isactive = 'Y'
              AND p.issummary = 'N'
        """)
        
        result = db.execute(query)
        row = result.first()
        
        planned = float(row.total_planned) if row.total_planned else 0.0
        committed = float(row.total_committed) if row.total_committed else 0.0
        actual = float(row.total_actual) if row.total_actual else 0.0
        
        return {
            "total_planned": planned,
            "total_committed": committed,
            "total_actual": actual,
            "total_variance": planned - actual,
            "committed_percentage": float(row.committed_pct) if row.committed_pct else 0.0,
            "actual_percentage": float(row.actual_pct) if row.actual_pct else 0.0,
            "portfolio_cpi": float(row.portfolio_cpi) if row.portfolio_cpi else 0.0,
            "project_count": row.project_count or 0,
            "budget_range": {
                "min": float(row.min_budget) if row.min_budget else 0.0,
                "max": float(row.max_budget) if row.max_budget else 0.0,
                "avg": float(row.avg_budget) if row.avg_budget else 0.0
            },
            "health_score": self._calculate_health_score(planned, actual, committed)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching budget summary: {str(e)}"
        )

@router.get("/dashboard/project-trends")
async def get_project_trends(
    months: int = Query(6, ge=1, le=24, description="Number of months to look back"),
    db: Session = Depends(get_db)
):
    """
    Get project trends over time (monthly data).
    """
    try:
        query = text("""
            WITH monthly_data AS (
                SELECT 
                    DATE_TRUNC('month', p.created) AS month,
                    COUNT(DISTINCT p.c_project_id) AS new_projects,
                    SUM(COALESCE(p.plannedamt, 0)) AS planned_budget,
                    SUM(COALESCE(p.invoicedamt, 0)) AS actual_spent
                FROM c_project p
                WHERE p.isactive = 'Y'
                  AND p.created >= CURRENT_DATE - INTERVAL ':months months'
                GROUP BY DATE_TRUNC('month', p.created)
                ORDER BY month DESC
            )
            SELECT 
                TO_CHAR(month, 'YYYY-MM') AS month_label,
                new_projects,
                planned_budget,
                actual_spent,
                ROUND(
                    (planned_budget - actual_spent) / NULLIF(planned_budget, 0) * 100
                , 2) AS budget_variance_pct
            FROM monthly_data
            ORDER BY month ASC
        """)
        
        result = db.execute(query, {"months": months})
        rows = result.fetchall()
        
        return {
            "months": months,
            "data": [
                {
                    "month": row.month_label,
                    "new_projects": row.new_projects or 0,
                    "planned_budget": float(row.planned_budget) if row.planned_budget else 0.0,
                    "actual_spent": float(row.actual_spent) if row.actual_spent else 0.0,
                    "budget_variance_pct": float(row.budget_variance_pct) if row.budget_variance_pct else 0.0
                }
                for row in rows
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project trends: {str(e)}"
        )

@router.get("/dashboard/portfolio-health")
async def get_portfolio_health(
    db: Session = Depends(get_db)
):
    """
    Get portfolio health indicators.
    """
    try:
        # Get budget metrics
        budget_query = text("""
            SELECT
                SUM(COALESCE(p.plannedamt, 0)) AS total_planned,
                SUM(COALESCE(p.invoicedamt, 0)) AS total_actual,
                COUNT(CASE WHEN p.processed = 'Y' THEN 1 END) AS completed,
                COUNT(CASE WHEN p.actualfinishdate IS NULL 
                     AND CURRENT_DATE > p.datefinish THEN 1 END) AS overdue,
                COUNT(CASE WHEN p.progress < 50 AND p.processed != 'Y' THEN 1 END) AS at_risk
            FROM c_project p
            WHERE p.isactive = 'Y'
              AND p.issummary = 'N'
        """)
        
        budget_result = db.execute(budget_query)
        budget_row = budget_result.first()
        
        planned = float(budget_row.total_planned) if budget_row.total_planned else 0.0
        actual = float(budget_row.total_actual) if budget_row.total_actual else 0.0
        completed = budget_row.completed or 0
        overdue = budget_row.overdue or 0
        at_risk = budget_row.at_risk or 0
        total_projects = completed + overdue + at_risk
        
        # Calculate health score (0-100)
        on_track = total_projects - (overdue + at_risk)
        health_score = (on_track / total_projects * 100) if total_projects > 0 else 0
        
        return {
            "health_score": round(health_score, 1),
            "status": "Healthy" if health_score >= 70 else "Warning" if health_score >= 40 else "Critical",
            "metrics": {
                "total_projects": total_projects,
                "on_track": on_track,
                "completed": completed,
                "overdue": overdue,
                "at_risk": at_risk,
                "budget_used_percentage": round((actual / planned * 100), 2) if planned > 0 else 0,
                "budget_remaining": planned - actual
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching portfolio health: {str(e)}"
        )

@router.get("/dashboard/quick-stats")
async def get_quick_stats(
    db: Session = Depends(get_db)
):
    """
    Get quick statistics for the dashboard header.
    """
    try:
        query = text("""
            SELECT
                COUNT(DISTINCT p.c_project_id) AS total_projects,
                COUNT(DISTINCT CASE WHEN p.issummary = 'Y' THEN p.c_project_id END) AS parent_projects,
                COUNT(DISTINCT CASE WHEN p.issummary = 'N' AND p.isactive = 'Y' THEN p.c_project_id END) AS active_projects,
                SUM(COALESCE(p.plannedamt, 0)) AS total_budget,
                SUM(COALESCE(p.invoicedamt, 0)) AS total_spent,
                COUNT(DISTINCT ph.c_projectphase_id) AS total_phases,
                COUNT(DISTINCT t.c_projecttask_id) AS total_tasks
            FROM c_project p
            LEFT JOIN c_projectphase ph ON ph.c_project_id = p.c_project_id AND ph.isactive = 'Y'
            LEFT JOIN c_projecttask t ON t.c_projectphase_id = ph.c_projectphase_id AND t.isactive = 'Y'
            WHERE p.isactive = 'Y'
        """)
        
        result = db.execute(query)
        row = result.first()
        
        total_budget = float(row.total_budget) if row.total_budget else 0.0
        total_spent = float(row.total_spent) if row.total_spent else 0.0
        
        return {
            "total_projects": row.total_projects or 0,
            "parent_projects": row.parent_projects or 0,
            "active_projects": row.active_projects or 0,
            "total_budget": total_budget,
            "total_spent": total_spent,
            "budget_remaining": total_budget - total_spent,
            "total_phases": row.total_phases or 0,
            "total_tasks": row.total_tasks or 0,
            "budget_used_pct": round((total_spent / total_budget * 100), 2) if total_budget > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching quick stats: {str(e)}"
        )

# Helper method
def _calculate_health_score(planned: float, actual: float, committed: float) -> str:
    """Calculate health score category"""
    if planned == 0:
        return "No Data"
    
    cost_ratio = actual / planned if planned > 0 else 0
    committed_ratio = committed / planned if planned > 0 else 0
    
    if cost_ratio <= 0.8 and committed_ratio <= 0.9:
        return "Excellent"
    elif cost_ratio <= 1.0 and committed_ratio <= 1.0:
        return "Good"
    elif cost_ratio <= 1.1 and committed_ratio <= 1.1:
        return "Warning"
    else:
        return "Critical"