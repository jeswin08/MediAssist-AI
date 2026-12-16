import { Link, NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  Settings,
  Menu,
  MessagesSquare,
  CalendarDays,
  FileText,
  Compass,
  ChartColumn,
  Library,
  LayoutDashboard,
} from "lucide-react";
import { useState } from "react";
import { useAuth } from "../../features/auth/hooks";
import { Button } from "../ui";
export const DisclaimerBanner = () => (
  <p className="bg-teal-50 text-teal-950 text-sm text-center px-3 py-2">
    Informational only. Not medical advice. Consult a doctor.
  </p>
);
const patient = [
  ["Assistant", "/app/chat", MessagesSquare],
  ["Reports", "/app/reports", FileText],
  ["Find Care", "/app/find-care", Compass],
  ["Appointments", "/app/appointments", CalendarDays],
  ["Settings", "/app/settings", Settings],
] as const;
const admin = [
  ["Dashboard", "/admin", LayoutDashboard],
  ["Knowledge Sources", "/admin/sources", Library],
  ["Usage", "/admin/usage", ChartColumn],
  ["Settings", "/admin/settings", Settings],
] as const;
function Frame({ links }: { links?: typeof patient | typeof admin }) {
  const { user, setSession } = useAuth();
  const [open, set] = useState(false);
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-white border-b border-slate-200 flex items-center gap-3 px-3 md:px-8 py-4">
        {links && (
          <button
            className="md:hidden"
            aria-label="Menu"
            aria-expanded={open}
            onClick={() => set(!open)}
          >
            <Menu />
          </button>
        )}
        <Link
          to="/"
          className="flex items-center gap-2 font-bold text-lg tracking-tight mr-auto"
        >
          <Activity className="bg-teal-800 rounded-lg text-white p-1 size-8" />
          MediAssist AI
        </Link>
        {user ? (
          <>
            <span className="hidden md:block">{user.name}</span>
            <Button variant="secondary" onClick={() => setSession()}>
              Sign out
            </Button>
          </>
        ) : (
          <Link to="/login">Sign in</Link>
        )}
      </header>
      {links === patient && <DisclaimerBanner />}
      <div className="max-w-7xl mx-auto md:flex">
        {links && (
          <nav
            className={
              (open ? "block" : "hidden") + " md:block p-4 md:w-64 space-y-2"
            }
          >
            {links.map(([name, path, Icon]) => (
              <NavLink
                end
                onClick={() => set(false)}
                key={path}
                to={path}
                className={({ isActive }) =>
                  "flex gap-3 rounded-xl p-3 font-medium " +
                  (isActive ? "bg-teal-800 text-white" : "hover:bg-teal-100")
                }
              >
                <Icon />
                {name}
              </NavLink>
            ))}
          </nav>
        )}
        <main className="flex-1 min-w-0 p-4 md:p-8 space-y-5">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
export const PublicLayout = () => <Frame />;
export const PatientLayout = () => <Frame links={patient} />;
export const AdminLayout = () => <Frame links={admin} />;
