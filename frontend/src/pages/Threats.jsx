import { useEffect, useState } from "react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import { api } from "../api/client";

const COLUMNS = [
  { key: "event_type", label: "Type" },
  { key: "source_ip", label: "Source IP" },
  { key: "dest_ip", label: "Dest IP", render: (v) => v || "—" },
  { key: "severity", label: "Severity", render: (v) => <Badge label={v} /> },
  { key: "risk_score", label: "Risk Score", render: (v) => <span className="font-mono">{(v * 100).toFixed(0)}%</span> },
  { key: "detected_at", label: "Detected", render: (v) => new Date(v).toLocaleString() },
];

export default function Threats() {
  const [threats, setThreats] = useState([]);
  const [form, setForm] = useState({ source_ip: "", event_type: "malware", severity: "high" });
  const [loading, setLoading] = useState(false);

  const load = () => api.listThreats().then(setThreats).catch(() => {});

  useEffect(() => { load(); }, []);

  const handleIngest = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.ingestThreat(form);
      setForm({ source_ip: "", event_type: "malware", severity: "high" });
      await load();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Threats</h2>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Ingest New Threat Event</h3>
        <form onSubmit={handleIngest} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Source IP</label>
            <input
              className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-44"
              value={form.source_ip}
              onChange={(e) => setForm({ ...form, source_ip: e.target.value })}
              placeholder="192.168.1.100"
              required
            />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Event Type</label>
            <select
              className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm"
              value={form.event_type}
              onChange={(e) => setForm({ ...form, event_type: e.target.value })}
            >
              {["malware", "ransomware", "phishing", "brute_force", "ddos", "anomaly", "port_scan"].map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Severity</label>
            <select
              className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm"
              value={form.severity}
              onChange={(e) => setForm({ ...form, severity: e.target.value })}
            >
              {["critical", "high", "medium", "low", "info"].map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {loading ? "Ingesting…" : "Ingest Threat"}
          </button>
        </form>
      </div>

      <Table columns={COLUMNS} data={threats} />
    </div>
  );
}
