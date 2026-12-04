import {
  Activity,
  LayoutDashboard,
  FlaskConical,
  History,
  PanelLeft,
} from "lucide-react";

import { NavLink } from "react-router-dom";

const navigation = [
  {
    name: "Dashboard",
    path: "/",
    icon: LayoutDashboard,
  },
  {
    name: "New Analysis",
    path: "/analysis/new",
    icon: FlaskConical,
  },
  {
    name: "Analysis History",
    path: "/history",
    icon: History,
  },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <Activity size={30} />

        <div>
          <h2>CapacityDiff</h2>
          <span>Infrastructure Intelligence</span>
        </div>
      </div>

      <div className="sidebar-section">
        <PanelLeft size={15} />
        <span>WORKSPACE</span>
      </div>

      <nav className="sidebar-nav">
        {navigation.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === "/"}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            <item.icon size={19} />
            <span>{item.name}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="status-dot" />
        <span>Local Workspace</span>
        <small>v0.1.0</small>
      </div>
    </aside>
  );
}