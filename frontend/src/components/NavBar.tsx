import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export function NavBar() {
  const { user, logout } = useAuth()

  return (
    <header className="navbar">
      <div>
        <strong>Warehouse Knowledge Assistant</strong>
      </div>
      <nav className="nav-links">
        <Link to="/dashboard">Dashboard</Link>
        <Link to="/documents">SOP Library</Link>
        <Link to="/chat">Chat</Link>
        {user && <span className="tag">{user.role}</span>}
        <button className="button secondary" onClick={logout}>
          Logout
        </button>
      </nav>
    </header>
  )
}
