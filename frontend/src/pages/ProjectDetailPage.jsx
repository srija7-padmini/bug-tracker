import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";

const STATUSES = ["open", "in_progress", "resolved", "closed"];
const PRIORITIES = ["low", "medium", "high", "critical"];

export function ProjectDetailPage() {
  const { projectId } = useParams();
  const [project, setProject] = useState(null);
  const [issues, setIssues] = useState([]);
  const [members, setMembers] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const [filters, setFilters] = useState({ q: "", status: "", priority: "", sort: "-created_at" });

  const [showIssueForm, setShowIssueForm] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState("medium");
  const [submitting, setSubmitting] = useState(false);

  const [showMemberForm, setShowMemberForm] = useState(false);
  const [memberEmail, setMemberEmail] = useState("");
  const [memberRole, setMemberRole] = useState("member");

  const loadIssues = useCallback(() => {
    api
      .listIssues(projectId, filters)
      .then(setIssues)
      .catch((err) => setError(err.message));
  }, [projectId, filters]);

  useEffect(() => {
    setLoading(true);
    Promise.all([api.getProject(projectId), api.listMembers(projectId), api.listIssues(projectId, filters)])
      .then(([projectData, membersData, issuesData]) => {
        setProject(projectData);
        setMembers(membersData);
        setIssues(issuesData);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  useEffect(() => {
    if (!loading) loadIssues();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters]);

  async function handleCreateIssue(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.createIssue(projectId, { title, description, priority });
      setTitle("");
      setDescription("");
      setPriority("medium");
      setShowIssueForm(false);
      loadIssues();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleAddMember(e) {
    e.preventDefault();
    setError("");
    try {
      const member = await api.addMember(projectId, { email: memberEmail, role: memberRole });
      setMembers((prev) => [...prev, member]);
      setMemberEmail("");
      setMemberRole("member");
      setShowMemberForm(false);
    } catch (err) {
      setError(err.message);
    }
  }

  if (loading) return <p className="page-loading">Loading project...</p>;
  if (!project) return <p className="form-error">{error || "Project not found"}</p>;

  const isMaintainer = project.role === "maintainer";

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <span className="project-key">{project.key}</span>
          <span className={`badge role-badge role-${project.role}`}>Your role: {project.role}</span>
          <h1>{project.name}</h1>
          <p>{project.description}</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowIssueForm((v) => !v)}>
          {showIssueForm ? "Cancel" : "New Issue"}
        </button>
      </div>

      {error && <p className="form-error">{error}</p>}

      {showIssueForm && (
        <form className="card form" onSubmit={handleCreateIssue}>
          <label>
            Title
            <input value={title} onChange={(e) => setTitle(e.target.value)} required />
          </label>
          <label>
            Description
            <textarea value={description} onChange={(e) => setDescription(e.target.value)} />
          </label>
          <label>
            Priority
            <select value={priority} onChange={(e) => setPriority(e.target.value)}>
              {PRIORITIES.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </label>
          <button className="btn btn-primary" type="submit" disabled={submitting}>
            {submitting ? "Creating..." : "Create issue"}
          </button>
        </form>
      )}

      <div className="filters">
        <input
          placeholder="Search issues..."
          value={filters.q}
          onChange={(e) => setFilters((f) => ({ ...f, q: e.target.value }))}
        />
        <select
          value={filters.status}
          onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}
        >
          <option value="">All statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <select
          value={filters.priority}
          onChange={(e) => setFilters((f) => ({ ...f, priority: e.target.value }))}
        >
          <option value="">All priorities</option>
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
        <select value={filters.sort} onChange={(e) => setFilters((f) => ({ ...f, sort: e.target.value }))}>
          <option value="-created_at">Newest first</option>
          <option value="created_at">Oldest first</option>
          <option value="-priority">Priority (high first)</option>
        </select>
      </div>

      {issues.length === 0 ? (
        <p className="empty-state">No issues match your filters.</p>
      ) : (
        <ul className="issue-list">
          {issues.map((issue) => (
            <li key={issue.id} className="card issue-row">
              <Link to={`/issues/${issue.id}`}>
                <div className="issue-row-main">
                  <span className={`badge status-${issue.status}`}>{issue.status}</span>
                  <span className={`badge priority-${issue.priority}`}>{issue.priority}</span>
                  <span className="issue-title">{issue.title}</span>
                </div>
                <div className="issue-row-meta">
                  <span>Reported by {issue.reporter.name}</span>
                  <span>Assignee: {issue.assignee ? issue.assignee.name : "Unassigned"}</span>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}

      <div className="card members-panel">
        <div className="page-header">
          <h2>Members</h2>
          {isMaintainer && (
            <button className="btn btn-ghost" onClick={() => setShowMemberForm((v) => !v)}>
              {showMemberForm ? "Cancel" : "Add member"}
            </button>
          )}
        </div>

        {showMemberForm && (
          <form className="form form-inline" onSubmit={handleAddMember}>
            <input
              type="email"
              placeholder="Email"
              value={memberEmail}
              onChange={(e) => setMemberEmail(e.target.value)}
              required
            />
            <select value={memberRole} onChange={(e) => setMemberRole(e.target.value)}>
              <option value="member">Member</option>
              <option value="maintainer">Maintainer</option>
            </select>
            <button className="btn btn-primary" type="submit">
              Add
            </button>
          </form>
        )}

        <ul className="member-list">
          {members.map((member) => (
            <li key={member.user_id}>
              {member.name} ({member.email}) — <span className="badge">{member.role}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
