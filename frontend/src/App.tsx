import { Component, lazy, Suspense, useEffect, type ReactNode } from "react";
import { Routes, Route } from "react-router-dom";
import { AuthProvider, ProtectedRoute } from "./features/auth/context";
import { PublicLayout, PatientLayout, AdminLayout } from "./components/layout";
import { Skeleton, ToastProvider } from "./components/ui";
const pages = import.meta.glob<{ default: React.ComponentType }>(
  "./pages/*.tsx",
);
function route(path: string, name: string, title: string) {
  const Page = lazy(pages["./pages/" + name + ".tsx"]);
  function Screen() {
    useEffect(() => {
      document.title = title + " · MediAssist AI";
    }, []);
    return (
      <Suspense fallback={<Skeleton />}>
        {name !== "Home" && (
          <h1 className="text-3xl font-bold tracking-tight">{title}</h1>
        )}
        <Page />
      </Suspense>
    );
  }
  return <Route path={path} element={<Screen />} />;
}
class ErrorBoundary extends Component<{ children: ReactNode }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <a href="/">Something went wrong. Return home</a>
    ) : (
      this.props.children
    );
  }
}
export default function App() {
  return (
    <ErrorBoundary>
      <ToastProvider>
        <AuthProvider>
          <Routes>
            <Route element={<PublicLayout />}>
              {route("/", "Home", "Welcome")}
              {route("/login", "Auth", "Sign in")}
              {route("/register", "Auth", "Create account")}
              {route("/forbidden", "Back", "Access denied")}
              {route("*", "Back", "Page not found")}
            </Route>
            <Route element={<ProtectedRoute role="patient" />}>
              <Route element={<PatientLayout />}>
                {route("/app/settings", "Settings", "Settings")}
                {route("/app/chat", "Chat", "Assistant")}
                {route("/app/reports", "Reports", "Reports")}
                {route("/app/find-care", "Care", "Find Care")}
                {route("/app/appointments", "Visits", "Appointments")}
              </Route>
            </Route>
            <Route element={<ProtectedRoute role="admin" />}>
              <Route element={<AdminLayout />}>
                {route("/admin/settings", "Settings", "Settings")}
                {route("/admin", "Dashboard", "Dashboard")}
                {route("/admin/sources", "Sources", "Knowledge Sources")}
                {route("/admin/usage", "Usage", "Usage")}
              </Route>
            </Route>
          </Routes>
        </AuthProvider>
      </ToastProvider>
    </ErrorBoundary>
  );
}
