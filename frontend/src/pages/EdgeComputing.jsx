import { useEffect, useState } from "react";
import { Cpu, Wifi, AlertTriangle } from "lucide-react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { api } from "../api/client";

const NODE_COLUMNS = [
  { key: "name", label: "Node Name" },
  { key: "node_type", label: "Type" },
  { key: "location", label: "Location", render: (v) => v || "—" },
  { key: "status", label: "Status", render: (v) => <Badge label={v === "online" ? "active" : v} /> },
  { key: "ip_address", label: "IP", render: (v) => v || "—" },
  { key: "cpu_usage", label: "CPU", render: (v) => `${(v * 100).toFixed(0)}%` },
  { key: "memory_usage", label: "Memory", render: (v) => `${(v * 100).toFixed(0)}%` },
  { key: "threats_detected", label: "Threats" },
  { key: "last_heartbeat", label: "Last Heartbeat", render: (v) => new Date(v).toLocaleString() },
];

const DETECTION_COLUMNS = [
  { key: "event_type", label: "Type" },
  { key: "severity", label: "Severity", render: (v) => <Badge label={v} /> },
  { key: "risk_score", label: "Risk", render: (v) => `${(v * 100).toFixed(0)}%` },
  { key: "source_ip", label: "Source IP", render: (v) => v || "—" },
  { key: "forwarded_to_central", label: "Forwarded", render: (v) => v ? "Yes" : "No" },
  { key: "detected_at", label: "Detected", render: (v) => new Date(v).toLocaleString() },
];

export default function EdgeComputing() {
  const [nodes, setNodes] = useState([]);
  const [detections, setDetections] = useState([]);
  const [form, setForm] = useState({ name: "", node_type: "iot_gateway", location: "", ip_address: "" });
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [n, d] = await Promise.all([api.listEdgeNodes(), api.listEdgeDetections()]);
      setNodes(n);
      setDetections(d);
    } catch { /* swallow */ }
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.createEdgeNode(form);
      setForm({ name: "", node_type: "iot_gateway", location: "", ip_address: "" });
      toast("Edge node registered", "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  if (loading && nodes.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Edge Computing</h2>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card title="Edge Nodes" value={nodes.length} icon={Cpu} color="var(--color-primary)" />
        <Card title="Online Nodes" value={nodes.filter((n) => n.status === "online").length} icon={Wifi} color="var(--color-success)" />
        <Card title="Edge Detections" value={detections.length} icon={AlertTriangle} color="var(--color-warning)" />
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Register Edge Node</h3>
        <form onSubmit={handleCreate} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Name</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-40" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Type</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={form.node_type} onChange={(e) => setForm({ ...form, node_type: e.target.value })}>
              {["iot_gateway", "firewall", "sensor", "router", "endpoint"].map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Location</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-36" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">IP Address</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-36" value={form.ip_address} onChange={(e) => setForm({ ...form, ip_address: e.target.value })} />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90">Register Node</button>
        </form>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Edge Nodes</h3>
        <Table columns={NODE_COLUMNS} data={nodes} />
      </div>
      <div>
        <h3 className="text-lg font-semibold mb-3">Edge Detections</h3>
        <Table columns={DETECTION_COLUMNS} data={detections} />
      </div>
    </div>
  );
}
