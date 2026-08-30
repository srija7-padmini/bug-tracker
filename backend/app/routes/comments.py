from fastapi import APIRouter, status

from app.core.deps import CurrentUser, DbSession
from app.schemas.comment import CommentCreate, CommentOut
from app.services.comment_service import add_comment, get_issue_comments

router = APIRouter(prefix="/api/issues", tags=["comments"])


@router.get("/{issue_id}/comments", response_model=list[CommentOut])
def list_comments_route(issue_id: int, current_user: CurrentUser, db: DbSession):
    return get_issue_comments(db, issue_id, current_user)


@router.post("/{issue_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment_route(issue_id: int, payload: CommentCreate, current_user: CurrentUser, db: DbSession):
    return add_comment(db, issue_id, current_user, payload.body)
