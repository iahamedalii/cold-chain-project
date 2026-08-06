import { NavLink, Outlet } from "react-router-dom";
import "./Layout.css";

export default function Layout() {
  return (
    <div className="app-layout">
      <nav className="app-nav">
        <h1 className="app-title">Cold-Chain Digital Twin</h1>
        <div className="app-nav-links">
          <NavLink to="/" end className={({ isActive }) => isActive ? "active" : ""}>Monitoring</NavLink>
          <NavLink to="/analytics" className={({ isActive }) => isActive ? "active" : ""}>Analytics</NavLink>
          <NavLink to="/routing" className={({ isActive }) => isActive ? "active" : ""}>Routing</NavLink>
          <NavLink to="/alerts" className={({ isActive }) => isActive ? "active" : ""}>Alerts</NavLink>
        </div>
      </nav>
      <main className="app-content">
        <Outlet />
      </main>
    </div>
  );
}