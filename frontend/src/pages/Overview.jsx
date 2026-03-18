import { useEffect, useState } from "react";
import { ShieldAlert, Activity, Brain, Link2, Zap, Bell, Cpu, Rss } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import Card from "../components/Card";
import Badge from "../components/Badge";
import Spinner from "../components/Spinner";
import { api } from "../api/client";

export default function Overview() {
  const [stats, setStats] = useState(null);
  const [recentThreats, setRecentThreats] = useState([]);
  const [rounds, setRounds] = useState([]);
  const [heatmap, setHeatmap] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.listThreats("limit=5"),
      api.listIncidents(),
      api.listRounds(),
      api.listAlerts("status=active"),
      api.listActions(),
      api.listLedgerEvents(),
      api.listEdgeNodes().catch(() => []),
      api.listFeeds().catch(() => []),
      api.threatHeatmap().catch(() => []),
    ]).then(([threats, incidents, rounds, alerts, actions, ledger, edges, feeds, hm]) => {
      setHeatmap(hm);
      setStats({
        threats: threats.length,
        incidents: incidents.length,
        rounds: rounds.length,
        alerts: alerts.length,
        actions: actions.length,
        ledgerEvents: ledger.length,
        edgeNodes: edges.length,
        feeds: feeds.length,
      });
      setRecentThreats(threats);
      setRounds(rounds);
    }).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;
  if (!stats) return <p className="text-[var(--color-text-muted)]">Unable to load data.</p>;

  const chartData = [...rounds]
    .sort((a, b) => a.round_number - b.round_number)
    .map((r) => ({
      round: `R${r.round_number}`,
      accuracy: r.accuracy ? +(r.accuracy * 100).toFixed(1) : 0,
      loss: r.loss ? +r.loss.toFixed(3) : 0,
    }));

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Platform Overview</h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="Threats Detected" value={stats.threats} icon={ShieldAlert} color="var(--color-danger)" />
        <Card title="Open Incidents" value={stats.incidents} icon={Activity} color="var(--color-warning)" />
        <Card title="FL Rounds" value={stats.rounds} icon={Brain} color="var(--color-primary)" />
        <Card title="Active Alerts" value={stats.alerts} icon={Bell} color="#f59e0b" />
        <Card title="Response Actions" value={stats.actions} icon={Zap} color="var(--color-success)" />
        <Card title="Ledger Events" value={stats.ledgerEvents} icon={Link2} color="#8b5cf6" />
        <Card title="Edge Nodes" value={stats.edgeNodes} icon={Cpu} color="var(--color-primary)" />
        <Card title="Intel Feeds" value={stats.feeds} icon={Rss} color="var(--color-warning)" />
      </div>

      {chartData.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-lg font-semibold mb-4">Model Accuracy Across Rounds</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
              <XAxis dataKey="round" stroke="var(--color-text-muted)" fontSize={12} />
              <YAxis stroke="var(--color-text-muted)" fontSize={12} unit="%" />
              <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
              <Line type="monotone" dataKey="accuracy" stroke="var(--color-primary)" strokeWidth={2} dot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Recent Threats</h3>
        {recentThreats.length === 0 ? (
          <p className="text-[var(--color-text-muted)] text-sm">No threats detected yet. Ingest threat events via the API or Threats page.</p>
        ) : (
          <div className="space-y-2">
            {recentThreats.map((t) => (
              <div key={t.id} className="flex items-center justify-between p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)]">
                <div>
                  <p className="font-medium text-sm">{t.event_type} from {t.source_ip}</p>
                  <p className="text-xs text-[var(--color-text-muted)]">{new Date(t.detected_at).toLocaleString()}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm font-mono">{(t.risk_score * 100).toFixed(0)}%</span>
                  <Badge label={t.severity} />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {heatmap.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-lg font-semibold mb-4">Threat Heatmap</h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-2">
            {heatmap.map((h, i) => {
              const intensity = Math.min(h.count * 15, 100);
              const color = h.severity === "critical" ? `rgba(239,68,68,${intensity / 100})` :
                h.severity === "high" ? `rgba(249,115,22,${intensity / 100})` :
                h.severity === "medium" ? `rgba(234,179,8,${intensity / 100})` :
                `rgba(59,130,246,${intensity / 100})`;
              return (
                <div key={i} className="p-3 rounded-lg border border-[var(--color-border)] text-center" style={{ backgroundColor: color }}>
                  <p className="text-xs font-medium">{h.event_type}</p>
                  <p className="text-lg font-bold">{h.count}</p>
                  <p className="text-[10px] text-[var(--color-text-muted)]">{h.severity}</p>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
