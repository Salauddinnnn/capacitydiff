import { lazy, Suspense } from "react";

import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";

const Dashboard = lazy(
  () => import("./pages/Dashboard")
);

const NewAnalysis = lazy(
  () => import("./pages/NewAnalysis")
);

const AnalysisDetails = lazy(
  () => import("./pages/AnalysisDetails")
);

const AnalysisHistory = lazy(
  () => import("./pages/AnalysisHistory")
);

function PageLoader() {
  return (
    <div className="page-loader">
      <div className="loader-spinner" />
      <p>Loading workspace...</p>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          <Route element={<DashboardLayout />}>
            <Route index element={<Dashboard />} />

            <Route
              path="analysis/new"
              element={<NewAnalysis />}
            />

            <Route
              path="analysis/:jobId"
              element={<AnalysisDetails />}
            />

            <Route
              path="history"
              element={<AnalysisHistory />}
            />

            <Route
              path="*"
              element={<Navigate to="/" replace />}
            />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}