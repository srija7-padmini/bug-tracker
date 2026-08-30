from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.comment import Comment


def create_comment(db: Session, issue_id: int, author_id: int, body: str) -> Comment:
    comment = Comment(issue_id=issue_id, author_id=author_id, body=body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def list_comments(db: Session, issue_id: int) -> list[Comment]:
    stmt = select(Comment).where(Comment.issue_id == issue_id).order_by(Comment.created_at)
    return list(db.execute(stmt).scalars().all())
