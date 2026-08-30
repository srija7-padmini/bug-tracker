from sqlalchemy.orm import Session

from app.core.exceptions import conflict, forbidden, not_found
from app.dao.project_dao import (
    add_member,
    create_project,
    get_membership,
    get_project_by_id,
    get_project_by_key,
    list_members,
    list_projects_for_user,
)
from app.dao.user_dao import get_user_by_email
from app.models.project import Project, ProjectMember, ProjectRole
from app.models.user import User


def create_new_project(db: Session, owner: User, name: str, key: str, description: str | None) -> Project:
    if get_project_by_key(db, key):
        raise conflict("A project with this key already exists")

    project = create_project(db, name=name, key=key, description=description)
    add_member(db, project.id, owner.id, ProjectRole.MAINTAINER)
    return project


def get_user_projects_with_role(db: Session, user: User) -> list[tuple[Project, ProjectRole | None]]:
    projects = list_projects_for_user(db, user.id)
    result = []
    for project in projects:
        membership = get_membership(db, project.id, user.id)
        result.append((project, membership.role if membership else None))
    return result


def require_member(db: Session, project_id: int, user: User) -> ProjectMember:
    project = get_project_by_id(db, project_id)
    if not project:
        raise not_found("Project not found")

    membership = get_membership(db, project_id, user.id)
    if not membership:
        raise forbidden("You are not a member of this project")

    return membership


def require_maintainer(db: Session, project_id: int, user: User) -> ProjectMember:
    membership = require_member(db, project_id, user)
    if membership.role != ProjectRole.MAINTAINER:
        raise forbidden("Only project maintainers can perform this action")

    return membership


def get_project_detail(db: Session, project_id: int, user: User) -> tuple[Project, ProjectMember]:
    membership = require_member(db, project_id, user)
    project = get_project_by_id(db, project_id)
    return project, membership


def add_project_member(
    db: Session, project_id: int, user: User, email: str, role: ProjectRole
) -> ProjectMember:
    require_maintainer(db, project_id, user)

    target_user = get_user_by_email(db, email)
    if not target_user:
        raise not_found("No user found with this email")

    if get_membership(db, project_id, target_user.id):
        raise conflict("User is already a member of this project")

    return add_member(db, project_id, target_user.id, role)


def get_project_members(db: Session, project_id: int, user: User) -> list[ProjectMember]:
    require_member(db, project_id, user)
    return list_members(db, project_id)
