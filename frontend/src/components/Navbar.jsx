import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className="navbar">
      <Link to="/projects" className="brand">
        IssueHub
      </Link>
      {user && (
        <div className="nav-actions">
          <span className="nav-user">{user.name}</span>
          <button className="btn btn-ghost" onClick={logout}>
            Logout
          </button>
        </div>
      )}
    </nav>
  );
}
