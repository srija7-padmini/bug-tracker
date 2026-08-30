from fastapi import APIRouter, status

from app.core.deps import CurrentUser, DbSession
from app.models.project import ProjectRole
from app.schemas.project import MemberAdd, MemberOut, ProjectCreate, ProjectOut
from app.services.project_service import (
    add_project_member,
    create_new_project,
    get_project_detail,
    get_project_members,
    get_user_projects_with_role,
)

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _to_project_out(project, role: ProjectRole | None) -> ProjectOut:
    item = ProjectOut.model_validate(project)
    item.role = role
    return item


@router.get("", response_model=list[ProjectOut])
def list_projects_route(current_user: CurrentUser, db: DbSession):
    pairs = get_user_projects_with_role(db, current_user)
    return [_to_project_out(project, role) for project, role in pairs]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project_route(payload: ProjectCreate, current_user: CurrentUser, db: DbSession):
    project = create_new_project(db, current_user, payload.name, payload.key, payload.description)
    return _to_project_out(project, ProjectRole.MAINTAINER)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project_route(project_id: int, current_user: CurrentUser, db: DbSession):
    project, membership = get_project_detail(db, project_id, current_user)
    return _to_project_out(project, membership.role)


@router.get("/{project_id}/members", response_model=list[MemberOut])
def list_members_route(project_id: int, current_user: CurrentUser, db: DbSession):
    members = get_project_members(db, project_id, current_user)
    return [
        MemberOut(user_id=m.user.id, name=m.user.name, email=m.user.email, role=m.role) for m in members
    ]


@router.post("/{project_id}/members", response_model=MemberOut, status_code=status.HTTP_201_CREATED)
def add_member_route(project_id: int, payload: MemberAdd, current_user: CurrentUser, db: DbSession):
    member = add_project_member(db, project_id, current_user, payload.email, payload.role)
    return MemberOut(user_id=member.user.id, name=member.user.name, email=member.user.email, role=member.role)
