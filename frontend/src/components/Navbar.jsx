import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="brand">December3</Link>
      <div className="nav-links">
        {user ? (
          <>
            <Link to="/">Feed</Link>
            <Link to="/dms">DMs</Link>
            {user.is_moderator && <Link to="/moderation">Moderation</Link>}
            <span className="nav-user">@{user.username} (id {user.id})</span>
            <button onClick={handleLogout}>Log out</button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/signup">Sign up</Link>
          </>
        )}
      </div>
    </nav>
  );
}
