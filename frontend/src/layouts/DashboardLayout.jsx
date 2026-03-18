import { NavLink, Outlet } from "react-router-dom";
import {
  ShieldAlert,
  Activity,
  Brain,
  Link2,
  Zap,
  Bell,
  LayoutDashboard,
  Cpu,
  Share2,
  Rss,
  HeartPulse,
  Settings,
  ClipboardCheck,
  BarChart3,
} from "lucide-react";
import ToastContainer from "../components/Toast";

const NAV = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/executive", label: "Executive", icon: BarChart3 },
  { to: "/threats", label: "Threats", icon: ShieldAlert },
  { to: "/incidents", label: "Incidents", icon: Activity },
  { to: "/federated", label: "Federated Learning", icon: Brain },
  { to: "/responses", label: "Response Engine", icon: Zap },
  { to: "/ledger", label: "Audit Ledger", icon: Link2 },
  { to: "/alerts", label: "Alerts", icon: Bell },
  { to: "/edge", label: "Edge Computing", icon: Cpu },
  { to: "/collaboration", label: "Collaboration", icon: Share2 },
  { to: "/feeds", label: "Threat Feeds", icon: Rss },
  { to: "/compliance", label: "Compliance", icon: ClipboardCheck },
  { to: "/health", label: "System Health", icon: HeartPulse },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function DashboardLayout() {
  return (
    <div className="flex h-screen">
      <aside className="w-64 flex-shrink-0 bg-[var(--color-surface-alt)] border-r border-[var(--color-border)] flex flex-col">
        <div className="p-5 border-b border-[var(--color-border)]">
          <h1 className="text-xl font-bold tracking-tight text-[var(--color-primary)]">
            DCTIP
          </h1>
          <p className="text-xs text-[var(--color-text-muted)] mt-0.5">
            Threat Intelligence Platform
          </p>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-[var(--color-primary)]/15 text-[var(--color-primary)]"
                    : "text-[var(--color-text-muted)] hover:text-[var(--color-text)] hover:bg-white/5"
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-[var(--color-border)] text-xs text-[var(--color-text-muted)]">
          v0.3.0 — Full PRD
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto p-6">
        <Outlet />
      </main>

      <ToastContainer />
    </div>
  );
}
