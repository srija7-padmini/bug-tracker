"""Populate the database with demo data: a couple of projects, members, issues, and comments.

Usage:
    python seed.py
"""

import random

from app.core.security import hash_password
from app.dao.project_dao import get_project_by_key
from app.dao.user_dao import get_user_by_email
from app.database import Base, SessionLocal, engine
from app.models.comment import Comment
from app.models.issue import Issue, IssuePriority, IssueStatus
from app.models.project import Project, ProjectMember, ProjectRole
from app.models.user import User

DEMO_USERS = [
    ("Ava Martinez", "ava@issuehub.dev"),
    ("Liam Chen", "liam@issuehub.dev"),
    ("Noah Patel", "noah@issuehub.dev"),
    ("Maya Rossi", "maya@issuehub.dev"),
]
DEMO_PASSWORD = "password123"

ISSUE_TITLES = [
    "Login button unresponsive on Safari",
    "Dashboard chart flickers on resize",
    "500 error when uploading large attachments",
    "Pagination skips the last page of results",
    "Dark mode colors have low contrast",
    "Email notifications sent twice",
    "Search does not handle special characters",
    "Session expires too early",
    "Export to CSV drops the last column",
    "Slow response time on projects list",
    "Broken link in password reset email",
    "Comment timestamps show wrong timezone",
    "Assignee dropdown missing recently added members",
    "Filter by priority resets on page reload",
    "Mobile layout overlaps the navbar",
    "Duplicate issue created on double submit",
    "Project key validation allows spaces",
    "Issue status badge color mismatch",
    "API returns stale data after update",
    "Signup form allows weak passwords",
]


def run() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        users = []
        for name, email in DEMO_USERS:
            user = get_user_by_email(db, email)
            if not user:
                user = User(name=name, email=email, password_hash=hash_password(DEMO_PASSWORD))
                db.add(user)
                db.commit()
                db.refresh(user)
            users.append(user)

        projects_spec = [
            ("Website Revamp", "WEB", "Marketing site redesign and performance work"),
            ("Mobile App", "MOB", "Native mobile client for IssueHub"),
        ]

        for name, key, description in projects_spec:
            if get_project_by_key(db, key):
                print(f"Skipping project '{key}': already exists.")
                continue

            project = Project(name=name, key=key, description=description)
            db.add(project)
            db.commit()
            db.refresh(project)

            db.add(ProjectMember(project_id=project.id, user_id=users[0].id, role=ProjectRole.MAINTAINER))
            for member in users[1:]:
                db.add(ProjectMember(project_id=project.id, user_id=member.id, role=ProjectRole.MEMBER))
            db.commit()

            issue_count = random.randint(10, 20)
            for i in range(issue_count):
                reporter = random.choice(users)
                assignee = random.choice(users + [None])
                issue = Issue(
                    project_id=project.id,
                    title=f"{ISSUE_TITLES[i % len(ISSUE_TITLES)]}",
                    description="Steps to reproduce, expected behavior, and actual behavior go here.",
                    status=random.choice(list(IssueStatus)),
                    priority=random.choice(list(IssuePriority)),
                    reporter_id=reporter.id,
                    assignee_id=assignee.id if assignee else None,
                )
                db.add(issue)
                db.commit()
                db.refresh(issue)

                for _ in range(random.randint(0, 3)):
                    author = random.choice(users)
                    db.add(Comment(issue_id=issue.id, author_id=author.id, body="Thanks for the report, looking into it."))
            db.commit()

        print(f"Seeded {len(users)} users and {len(projects_spec)} projects.")
        print(f"Demo login: {DEMO_USERS[0][1]} / {DEMO_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    run()
