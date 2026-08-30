from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project, ProjectMember, ProjectRole


def get_project_by_id(db: Session, project_id: int) -> Project | None:
    return db.get(Project, project_id)


def get_project_by_key(db: Session, key: str) -> Project | None:
    return db.execute(select(Project).where(Project.key == key)).scalar_one_or_none()


def create_project(db: Session, name: str, key: str, description: str | None) -> Project:
    project = Project(name=name, key=key, description=description)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects_for_user(db: Session, user_id: int) -> list[Project]:
    stmt = (
        select(Project)
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .where(ProjectMember.user_id == user_id)
        .order_by(Project.created_at.desc())
    )
    return list(db.execute(stmt).scalars().all())


def get_membership(db: Session, project_id: int, user_id: int) -> ProjectMember | None:
    stmt = select(ProjectMember).where(
        ProjectMember.project_id == project_id, ProjectMember.user_id == user_id
    )
    return db.execute(stmt).scalar_one_or_none()


def add_member(db: Session, project_id: int, user_id: int, role: ProjectRole) -> ProjectMember:
    member = ProjectMember(project_id=project_id, user_id=user_id, role=role)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_members(db: Session, project_id: int) -> list[ProjectMember]:
    stmt = select(ProjectMember).where(ProjectMember.project_id == project_id)
    return list(db.execute(stmt).scalars().all())
