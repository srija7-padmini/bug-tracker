from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.issue import Issue, IssuePriority, IssueStatus


def get_issue_by_id(db: Session, issue_id: int) -> Issue | None:
    return db.get(Issue, issue_id)


def create_issue(
    db: Session,
    project_id: int,
    title: str,
    description: str | None,
    priority: IssuePriority,
    reporter_id: int,
    assignee_id: int | None,
) -> Issue:
    issue = Issue(
        project_id=project_id,
        title=title,
        description=description,
        priority=priority,
        reporter_id=reporter_id,
        assignee_id=assignee_id,
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue


SORT_MAP = {
    "created_at": Issue.created_at,
    "-created_at": Issue.created_at.desc(),
    "updated_at": Issue.updated_at,
    "-updated_at": Issue.updated_at.desc(),
    "priority": Issue.priority,
    "-priority": Issue.priority.desc(),
}


def list_issues(
    db: Session,
    project_id: int,
    q: str | None = None,
    status: IssueStatus | None = None,
    priority: IssuePriority | None = None,
    assignee_id: int | None = None,
    sort: str | None = None,
) -> list[Issue]:
    stmt = select(Issue).where(Issue.project_id == project_id)

    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Issue.title.ilike(like), Issue.description.ilike(like)))
    if status:
        stmt = stmt.where(Issue.status == status)
    if priority:
        stmt = stmt.where(Issue.priority == priority)
    if assignee_id:
        stmt = stmt.where(Issue.assignee_id == assignee_id)

    stmt = stmt.order_by(SORT_MAP.get(sort, Issue.created_at.desc()))

    return list(db.execute(stmt).scalars().all())


def delete_issue(db: Session, issue: Issue) -> None:
    db.delete(issue)
    db.commit()


def save_issue(db: Session, issue: Issue) -> Issue:
    db.commit()
    db.refresh(issue)
    return issue
