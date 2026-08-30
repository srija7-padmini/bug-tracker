from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.project import ProjectRole


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    key: str = Field(min_length=1, max_length=20)
    description: str | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    key: str
    description: str | None
    created_at: datetime
    role: ProjectRole | None = None


class MemberAdd(BaseModel):
    email: EmailStr
    role: ProjectRole = ProjectRole.MEMBER


class MemberOut(BaseModel):
    user_id: int
    name: str
    email: EmailStr
    role: ProjectRole
