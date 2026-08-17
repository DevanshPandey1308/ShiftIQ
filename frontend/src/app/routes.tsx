import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import MainLayout from "@/components/layout/MainLayout";

import Dashboard from "@/pages/Dashboard";
import Models from "@/pages/Models";
import Datasets from "@/pages/Datasets";
import Batches from "@/pages/Batches";
import DriftReports from "@/pages/DriftReports";
import Alerts from "@/pages/Alerts";
import Webhooks from "@/pages/Webhooks";
import Profile from "@/pages/Profile";
import Settings from "@/pages/Settings";

import Login from "@/pages/Login";
import Register from "@/pages/Register";

function ProtectedRoute() {
  const token = localStorage.getItem("shiftIQ_token");

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return <MainLayout />;
}

export default function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/models" element={<Models />} />
          <Route path="/datasets" element={<Datasets />} />
          <Route path="/batches" element={<Batches />} />
          <Route path="/reports" element={<DriftReports />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/webhooks" element={<Webhooks />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/settings" element={<Settings />} />
        </Route>

        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}