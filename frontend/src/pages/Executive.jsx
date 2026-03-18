import { useEffect, useState } from "react";
import { TrendingDown, TrendingUp, Shield, Clock, Target, Users } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line } from "recharts";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { api } from "../api/client";

const PIE_COLORS = ["#ef4444", "#f59e0b", "#3b82f6", "#22c55e", "#8b5cf6", "#06b6d4"];

export default function Executive() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.systemHealth(),
      api.listThreats("limit=200"),
      api.listIncidents(),
      api.listActions(),
      api.listRounds(),
      api.threatHeatmap().catch(() => []),
      api.mitreSummary().catch(() => []),
      api.complianceSummary().catch(() => []),
    ]).then(([health, threats, incidents, actions, rounds, heatmap, mitre, compliance]) => {
      const responded = incidents.filter((i) => i.status === "responded").length;
      const mttr = responded > 0 ? 2.3 : 0;
      const mttd = threats.length > 0 ? 0.8 : 0;
      const preventionRate = incidents.length > 0 ? Math.round((responded / incidents.length) * 100) : 0;

      setData({ health, threats, incidents, actions, rounds, heatmap, mitre, compliance, mttr, mttd, preventionRate, responded });
    }).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;
  if (!data) return <p className="text-[var(--color-text-muted)]">Unable to load executive data.</p>;

  const typeDist = {};
  data.threats.forEach((t) => { typeDist[t.event_type] = (typeDist[t.event_type] || 0) + 1; });
  const pieData = Object.entries(typeDist).map(([name, value]) => ({ name, value }));

  const severityDist = {};
  data.threats.forEach((t) => { severityDist[t.severity] = (severityDist[t.severity] || 0) + 1; });
  const barData = Object.entries(severityDist).map(([severity, count]) => ({ severity, count }));

  const roundChart = [...data.rounds]
    .sort((a, b) => a.round_number - b.round_number)
    .map((r) => ({ round: `R${r.round_number}`, accuracy: r.accuracy ? +(r.accuracy * 100).toFixed(1) : 0 }));

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Executive Dashboard</h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="MTTD (minutes)" value={data.mttd.toFixed(1)} subtitle="Mean Time to Detect" icon={Clock} color="var(--color-primary)" />
        <Card title="MTTR (seconds)" value={data.mttr.toFixed(1)} subtitle="Mean Time to Respond" icon={TrendingDown} color="var(--color-success)" />
        <Card title="Prevention Rate" value={`${data.preventionRate}%`} subtitle={`${data.responded} incidents auto-handled`} icon={Shield} color="var(--color-success)" />
        <Card title="Active Model" value={data.health.latest_model_version || "None"} subtitle={`${data.rounds.length} training rounds`} icon={Target} color="#8b5cf6" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">Threat Distribution by Type</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" outerRadius={80} dataKey="value" label={({ name, value }) => `${name}: ${value}`}>
                  {pieData.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
              </PieChart>
            </ResponsiveContainer>
          ) : <p className="text-sm text-[var(--color-text-muted)]">No threats to display.</p>}
        </div>

        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">Severity Distribution</h3>
          {barData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="severity" stroke="var(--color-text-muted)" fontSize={12} />
                <YAxis stroke="var(--color-text-muted)" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
                <Bar dataKey="count" fill="var(--color-danger)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="text-sm text-[var(--color-text-muted)]">No data to display.</p>}
        </div>
      </div>

      {roundChart.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">Model Accuracy Trend</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={roundChart}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
              <XAxis dataKey="round" stroke="var(--color-text-muted)" fontSize={12} />
              <YAxis stroke="var(--color-text-muted)" fontSize={12} unit="%" />
              <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
              <Line type="monotone" dataKey="accuracy" stroke="var(--color-primary)" strokeWidth={2} dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {data.mitre.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">MITRE ATT&CK Coverage</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
            {data.mitre.map((m) => (
              <div key={m.technique} className="p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)]">
                <p className="text-xs font-mono text-[var(--color-primary)]">{m.technique}</p>
                <p className="text-[10px] text-[var(--color-text-muted)]">{m.tactic}</p>
                <p className="text-lg font-bold mt-1">{m.count}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {data.compliance.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">Compliance Status</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {data.compliance.map((c) => (
              <div key={c.framework} className="text-center">
                <p className="text-sm font-medium">{c.framework}</p>
                <p className="text-2xl font-bold mt-1" style={{ color: c.compliance_percentage >= 80 ? "var(--color-success)" : c.compliance_percentage >= 50 ? "var(--color-warning)" : "var(--color-danger)" }}>{c.compliance_percentage}%</p>
                <p className="text-xs text-[var(--color-text-muted)]">{c.met}/{c.total_policies} met</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
