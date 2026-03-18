import { useEffect, useState } from "react";
import { Shield, CheckCircle, AlertTriangle, XCircle } from "lucide-react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { api } from "../api/client";

const FRAMEWORKS = ["GDPR", "HIPAA", "SOC2", "ISO27001", "CCPA"];

const POLICY_COLUMNS = [
  { key: "framework", label: "Framework", render: (v) => <Badge label={v} /> },
  { key: "requirement", label: "Requirement" },
  { key: "status", label: "Status", render: (v) => <Badge label={v === "met" ? "completed" : v === "partial" ? "medium" : "critical"} /> },
  { key: "score", label: "Score", render: (v) => `${(v * 100).toFixed(0)}%` },
  { key: "last_checked", label: "Last Checked", render: (v) => v ? new Date(v).toLocaleString() : "Never" },
];

const EVENT_COLUMNS = [
  { key: "event_type", label: "Type" },
  { key: "details", label: "Details", render: (v) => <span className="text-xs">{v || "—"}</span> },
  { key: "recorded_at", label: "Recorded", render: (v) => new Date(v).toLocaleString() },
];

export default function Compliance() {
  const [summary, setSummary] = useState([]);
  const [policies, setPolicies] = useState([]);
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState({ framework: "GDPR", requirement: "", status: "not_met", score: 0 });
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [s, p, e] = await Promise.all([api.complianceSummary(), api.listCompliancePolicies(), api.listComplianceEvents()]);
      setSummary(s); setPolicies(p); setEvents(e);
    } catch {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.createCompliancePolicy({ ...form, score: parseFloat(form.score) });
      setForm({ framework: "GDPR", requirement: "", status: "not_met", score: 0 });
      toast("Policy added", "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  const handleStatusUpdate = async (policy) => {
    const next = policy.status === "not_met" ? "partial" : policy.status === "partial" ? "met" : "not_met";
    const score = next === "met" ? 1.0 : next === "partial" ? 0.5 : 0.0;
    try {
      await api.updateCompliancePolicy(policy.id, { status: next, score });
      await load();
    } catch {}
  };

  if (loading && policies.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Compliance Dashboard</h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {summary.map((s) => (
          <div key={s.framework} className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
            <p className="text-sm text-[var(--color-text-muted)]">{s.framework}</p>
            <div className="flex items-center gap-3 mt-2">
              <div className="flex-1 h-2 rounded-full bg-[var(--color-surface)] overflow-hidden">
                <div className="h-full rounded-full transition-all" style={{ width: `${s.compliance_percentage}%`, backgroundColor: s.compliance_percentage >= 80 ? "var(--color-success)" : s.compliance_percentage >= 50 ? "var(--color-warning)" : "var(--color-danger)" }} />
              </div>
              <span className="text-lg font-bold">{s.compliance_percentage}%</span>
            </div>
            <p className="text-xs text-[var(--color-text-muted)] mt-1">{s.met}/{s.total_policies} met, {s.partial} partial</p>
          </div>
        ))}
        <Card title="Total Policies" value={policies.length} icon={Shield} color="var(--color-primary)" />
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Add Compliance Requirement</h3>
        <form onSubmit={handleCreate} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Framework</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={form.framework} onChange={(e) => setForm({ ...form, framework: e.target.value })}>
              {FRAMEWORKS.map((f) => <option key={f} value={f}>{f}</option>)}
            </select>
          </div>
          <div className="flex-1 min-w-48">
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Requirement</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-full" value={form.requirement} onChange={(e) => setForm({ ...form, requirement: e.target.value })} required />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90">Add Requirement</button>
        </form>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Compliance Policies</h3>
        <p className="text-xs text-[var(--color-text-muted)] mb-2">Click a row to cycle its status: not_met - partial - met</p>
        <Table columns={POLICY_COLUMNS} data={policies} onRowClick={handleStatusUpdate} />
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Compliance Events</h3>
        <Table columns={EVENT_COLUMNS} data={events} />
      </div>
    </div>
  );
}
