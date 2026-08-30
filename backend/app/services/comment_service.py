from sqlalchemy.orm import Session

from app.core.exceptions import not_found
from app.dao.comment_dao import create_comment, list_comments
from app.dao.issue_dao import get_issue_by_id
from app.models.comment import Comment
from app.models.user import User
from app.services.project_service import require_member


def add_comment(db: Session, issue_id: int, user: User, body: str) -> Comment:
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise not_found("Issue not found")

    require_member(db, issue.project_id, user)
    return create_comment(db, issue_id, user.id, body)


def get_issue_comments(db: Session, issue_id: int, user: User) -> list[Comment]:
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise not_found("Issue not found")

    require_member(db, issue.project_id, user)
    return list_comments(db, issue_id)
