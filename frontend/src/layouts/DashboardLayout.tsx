import { Outlet } from "react-router-dom";
import { Activity } from "lucide-react";
import Sidebar from "../components/Sidebar";

export default function DashboardLayout() {
  return (
    <div className="dashboard-layout">
      <Sidebar />

      <div className="dashboard-main">
        <header className="dashboard-header">
          <div className="header-title">
            <Activity size={20} />
            <span>CapacityDiff Workspace</span>
          </div>

          <div className="header-environment">
            <span className="status-dot" />
            <span>Local Environment</span>
          </div>
        </header>

        <main className="dashboard-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}