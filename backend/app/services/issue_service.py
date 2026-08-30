from sqlalchemy.orm import Session

from app.core.exceptions import forbidden, not_found
from app.dao.issue_dao import create_issue, delete_issue, get_issue_by_id, list_issues, save_issue
from app.models.issue import Issue, IssuePriority, IssueStatus
from app.models.project import ProjectRole
from app.models.user import User
from app.services.project_service import require_maintainer, require_member

# Fields only a project maintainer may change on someone else's issue.
MAINTAINER_ONLY_FIELDS = {"status", "assignee_id"}


def create_new_issue(
    db: Session,
    project_id: int,
    user: User,
    title: str,
    description: str | None,
    priority: IssuePriority,
    assignee_id: int | None,
) -> Issue:
    require_member(db, project_id, user)
    return create_issue(db, project_id, title, description, priority, user.id, assignee_id)


def get_project_issues(
    db: Session,
    project_id: int,
    user: User,
    q: str | None,
    status: IssueStatus | None,
    priority: IssuePriority | None,
    assignee_id: int | None,
    sort: str | None,
) -> list[Issue]:
    require_member(db, project_id, user)
    return list_issues(db, project_id, q, status, priority, assignee_id, sort)


def get_issue(db: Session, issue_id: int, user: User) -> Issue:
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise not_found("Issue not found")

    require_member(db, issue.project_id, user)
    return issue


def update_issue(db: Session, issue_id: int, user: User, updates: dict) -> Issue:
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise not_found("Issue not found")

    membership = require_member(db, issue.project_id, user)
    is_maintainer = membership.role == ProjectRole.MAINTAINER
    is_reporter = issue.reporter_id == user.id

    if not (is_maintainer or is_reporter):
        raise forbidden("Only the reporter or a project maintainer can update this issue")

    if not is_maintainer and MAINTAINER_ONLY_FIELDS.intersection(updates.keys()):
        raise forbidden("Only a project maintainer can change status or assignee")

    for field, value in updates.items():
        if field == "assignee_id":
            issue.assignee_id = value
        elif value is not None:
            setattr(issue, field, value)

    return save_issue(db, issue)


def remove_issue(db: Session, issue_id: int, user: User) -> None:
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise not_found("Issue not found")

    require_maintainer(db, issue.project_id, user)
    delete_issue(db, issue)
