const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function getToken() {
  return localStorage.getItem("token");
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const message = data?.error?.message || "Something went wrong";
    throw new Error(message);
  }

  return data;
}

export const api = {
  signup: (payload) => request("/api/auth/signup", { method: "POST", body: payload, auth: false }),
  login: (payload) => request("/api/auth/login", { method: "POST", body: payload, auth: false }),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  me: () => request("/api/me"),

  listProjects: () => request("/api/projects"),
  createProject: (payload) => request("/api/projects", { method: "POST", body: payload }),
  getProject: (id) => request(`/api/projects/${id}`),
  listMembers: (id) => request(`/api/projects/${id}/members`),
  addMember: (id, payload) => request(`/api/projects/${id}/members`, { method: "POST", body: payload }),

  listIssues: (id, params = {}) => {
    const query = new URLSearchParams(
      Object.entries(params).filter(([, value]) => value !== undefined && value !== "")
    );
    const qs = query.toString();
    return request(`/api/projects/${id}/issues${qs ? `?${qs}` : ""}`);
  },
  createIssue: (id, payload) => request(`/api/projects/${id}/issues`, { method: "POST", body: payload }),
  getIssue: (id) => request(`/api/issues/${id}`),
  updateIssue: (id, payload) => request(`/api/issues/${id}`, { method: "PATCH", body: payload }),
  deleteIssue: (id) => request(`/api/issues/${id}`, { method: "DELETE" }),

  listComments: (id) => request(`/api/issues/${id}/comments`),
  addComment: (id, payload) => request(`/api/issues/${id}/comments`, { method: "POST", body: payload }),
};
