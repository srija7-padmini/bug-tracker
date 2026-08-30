import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

const STATUSES = ["open", "in_progress", "resolved", "closed"];
const PRIORITIES = ["low", "medium", "high", "critical"];

export function IssueDetailPage() {
  const { issueId } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [issue, setIssue] = useState(null);
  const [project, setProject] = useState(null);
  const [members, setMembers] = useState([]);
  const [comments, setComments] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [assigneeId, setAssigneeId] = useState("");
  const [saving, setSaving] = useState(false);

  const [commentBody, setCommentBody] = useState("");
  const [postingComment, setPostingComment] = useState(false);

  const loadComments = useCallback(() => {
    api.listComments(issueId).then(setComments).catch((err) => setError(err.message));
  }, [issueId]);

  useEffect(() => {
    setLoading(true);
    api
      .getIssue(issueId)
      .then(async (issueData) => {
        setIssue(issueData);
        setTitle(issueData.title);
        setDescription(issueData.description || "");
        setStatus(issueData.status);
        setPriority(issueData.priority);
        setAssigneeId(issueData.assignee ? String(issueData.assignee.id) : "");

        const [projectData, membersData, commentsData] = await Promise.all([
          api.getProject(issueData.project_id),
          api.listMembers(issueData.project_id),
          api.listComments(issueId),
        ]);
        setProject(projectData);
        setMembers(membersData);
        setComments(commentsData);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [issueId]);

  const isMaintainer = project?.role === "maintainer";
  const isReporter = issue && user && issue.reporter.id === user.id;
  const canEdit = isMaintainer || isReporter;

  async function handleSave(e) {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const payload = { title, description };
      if (isMaintainer) {
        payload.status = status;
        payload.priority = priority;
        payload.assignee_id = assigneeId ? Number(assigneeId) : null;
      }
      const updated = await api.updateIssue(issueId, payload);
      setIssue(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!window.confirm("Delete this issue? This cannot be undone.")) return;
    try {
      await api.deleteIssue(issueId);
      navigate(`/projects/${issue.project_id}`);
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleAddComment(e) {
    e.preventDefault();
    setError("");
    setPostingComment(true);
    try {
      await api.addComment(issueId, { body: commentBody });
      setCommentBody("");
      loadComments();
    } catch (err) {
      setError(err.message);
    } finally {
      setPostingComment(false);
    }
  }

  if (loading) return <p className="page-loading">Loading issue...</p>;
  if (!issue) return <p className="form-error">{error || "Issue not found"}</p>;

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>{issue.title}</h1>
          {project && (
            <span className={`badge role-badge role-${project.role}`}>Your role: {project.role}</span>
          )}
        </div>
        {isMaintainer && (
          <button className="btn btn-danger" onClick={handleDelete}>
            Delete issue
          </button>
        )}
      </div>

      {error && <p className="form-error">{error}</p>}

      <form className="card form" onSubmit={handleSave}>
        <label>
          Title
          <input value={title} onChange={(e) => setTitle(e.target.value)} disabled={!canEdit} required />
        </label>
        <label>
          Description
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            disabled={!canEdit}
          />
        </label>
        <div className="form-row">
          <label>
            Status
            <select value={status} onChange={(e) => setStatus(e.target.value)} disabled={!isMaintainer}>
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </label>
          <label>
            Priority
            <select value={priority} onChange={(e) => setPriority(e.target.value)} disabled={!isMaintainer}>
              {PRIORITIES.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </label>
          <label>
            Assignee
            <select
              value={assigneeId}
              onChange={(e) => setAssigneeId(e.target.value)}
              disabled={!isMaintainer}
            >
              <option value="">Unassigned</option>
              {members.map((m) => (
                <option key={m.user_id} value={m.user_id}>
                  {m.name}
                </option>
              ))}
            </select>
          </label>
        </div>
        {canEdit && (
          <button className="btn btn-primary" type="submit" disabled={saving}>
            {saving ? "Saving..." : "Save changes"}
          </button>
        )}
        {!isMaintainer && !isReporter && (
          <p className="hint">Only the reporter or a project maintainer can edit this issue.</p>
        )}
      </form>

      <div className="card">
        <h2>Comments</h2>
        <ul className="comment-list">
          {comments.map((comment) => (
            <li key={comment.id} className="comment">
              <div className="comment-header">
                <strong>{comment.author.name}</strong>
                <span>{new Date(comment.created_at).toLocaleString()}</span>
              </div>
              <p>{comment.body}</p>
            </li>
          ))}
          {comments.length === 0 && <p className="empty-state">No comments yet.</p>}
        </ul>

        <form className="form" onSubmit={handleAddComment}>
          <textarea
            placeholder="Add a comment..."
            value={commentBody}
            onChange={(e) => setCommentBody(e.target.value)}
            required
          />
          <button className="btn btn-primary" type="submit" disabled={postingComment}>
            {postingComment ? "Posting..." : "Post comment"}
          </button>
        </form>
      </div>
    </div>
  );
}
