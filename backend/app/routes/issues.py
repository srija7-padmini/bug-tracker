from fastapi import APIRouter, Query, status

from app.core.deps import CurrentUser, DbSession
from app.models.issue import IssuePriority, IssueStatus
from app.schemas.issue import IssueCreate, IssueOut, IssueUpdate
from app.services.issue_service import (
    create_new_issue,
    get_issue,
    get_project_issues,
    remove_issue,
    update_issue,
)

router = APIRouter(prefix="/api", tags=["issues"])


@router.get("/projects/{project_id}/issues", response_model=list[IssueOut])
def list_issues_route(
    project_id: int,
    current_user: CurrentUser,
    db: DbSession,
    q: str | None = None,
    status_filter: IssueStatus | None = Query(default=None, alias="status"),
    priority: IssuePriority | None = None,
    assignee: int | None = Query(default=None),
    sort: str | None = None,
):
    return get_project_issues(db, project_id, current_user, q, status_filter, priority, assignee, sort)


@router.post(
    "/projects/{project_id}/issues", response_model=IssueOut, status_code=status.HTTP_201_CREATED
)
def create_issue_route(project_id: int, payload: IssueCreate, current_user: CurrentUser, db: DbSession):
    return create_new_issue(
        db, project_id, current_user, payload.title, payload.description, payload.priority, payload.assignee_id
    )


@router.get("/issues/{issue_id}", response_model=IssueOut)
def get_issue_route(issue_id: int, current_user: CurrentUser, db: DbSession):
    return get_issue(db, issue_id, current_user)


@router.patch("/issues/{issue_id}", response_model=IssueOut)
def update_issue_route(issue_id: int, payload: IssueUpdate, current_user: CurrentUser, db: DbSession):
    updates = payload.model_dump(exclude_unset=True)
    return update_issue(db, issue_id, current_user, updates)


@router.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue_route(issue_id: int, current_user: CurrentUser, db: DbSession):
    remove_issue(db, issue_id, current_user)
    return None
