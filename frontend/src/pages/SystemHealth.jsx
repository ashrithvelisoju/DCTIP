import { useEffect, useState, useRef } from "react";
import { Activity, Database, Shield, Cpu, Clock, CheckCircle } from "lucide-react";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { api } from "../api/client";

export default function SystemHealth() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const intervalRef = useRef(null);

  const load = async () => {
    try {
      setHealth(await api.systemHealth());
    } catch {}
    setLoading(false);
  };

  useEffect(() => {
    load();
    intervalRef.current = setInterval(load, 5000);
    return () => clearInterval(intervalRef.current);
  }, []);

  if (loading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;
  if (!health) return <p className="text-[var(--color-text-muted)]">Unable to load system health.</p>;

  const uptime = health.uptime_seconds;
  const hrs = Math.floor(uptime / 3600);
  const mins = Math.floor((uptime % 3600) / 60);
  const secs = Math.floor(uptime % 60);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">System Health</h2>
        <div className="flex items-center gap-2 text-sm text-[var(--color-text-muted)]">
          <div className={`w-2.5 h-2.5 rounded-full ${health.status === "healthy" ? "bg-green-400 animate-pulse" : "bg-red-400"}`} />
          {health.status === "healthy" ? "All systems operational" : "System issues detected"}
          <span className="text-xs">• Auto-refreshing every 5s</span>
        </div>
      </div>

      <div className={`rounded-xl border p-5 flex items-center gap-4 ${health.database_ok ? "border-green-500/30 bg-green-500/10" : "border-red-500/30 bg-red-500/10"}`}>
        <CheckCircle size={28} className={health.database_ok ? "text-green-400" : "text-red-400"} />
        <div>
          <p className="font-semibold">Database Status: {health.database_ok ? "Connected" : "Disconnected"}</p>
          <p className="text-sm text-[var(--color-text-muted)]">Primary data store connectivity</p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="Uptime" value={`${hrs}h ${mins}m ${secs}s`} icon={Clock} color="var(--color-primary)" />
        <Card title="Total Threats" value={health.total_threats} icon={Shield} color="var(--color-danger)" />
        <Card title="Total Incidents" value={health.total_incidents} icon={Activity} color="var(--color-warning)" />
        <Card title="FL Rounds" value={health.total_fl_rounds} icon={Database} color="var(--color-primary)" />
        <Card title="Ledger Events" value={health.total_ledger_events} icon={Database} color="#8b5cf6" />
        <Card title="Active Edge Nodes" value={health.active_edge_nodes} icon={Cpu} color="var(--color-success)" />
        <Card title="Active Alerts" value={health.active_alerts} icon={Activity} color="var(--color-warning)" />
        <Card title="Active Policies" value={health.active_policies} icon={Shield} color="var(--color-primary)" />
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-3">Platform Summary</h3>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div><span className="text-[var(--color-text-muted)]">Latest Model:</span> <span className="font-mono ml-2">{health.latest_model_version || "None"}</span></div>
          <div><span className="text-[var(--color-text-muted)]">Last Updated:</span> <span className="ml-2">{new Date(health.timestamp).toLocaleString()}</span></div>
        </div>
      </div>
    </div>
  );
}
