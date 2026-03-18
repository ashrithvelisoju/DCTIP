import { useEffect, useState } from "react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import { api } from "../api/client";

const COLUMNS = [
  { key: "title", label: "Title" },
  { key: "severity", label: "Severity", render: (v) => <Badge label={v} /> },
  { key: "status", label: "Status", render: (v) => <Badge label={v} /> },
  { key: "message", label: "Message", render: (v) => <span className="text-xs">{v || "—"}</span> },
  { key: "created_at", label: "Created", render: (v) => new Date(v).toLocaleString() },
  { key: "acknowledged_at", label: "Acknowledged", render: (v) => v ? new Date(v).toLocaleString() : "—" },
];

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);

  const load = () => api.listAlerts().then(setAlerts).catch(() => {});

  useEffect(() => { load(); }, []);

  const handleAcknowledge = async (alert) => {
    if (alert.status !== "active") return;
    await api.updateAlert(alert.id, { status: "acknowledged" });
    await load();
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Alerts</h2>
      <p className="text-sm text-[var(--color-text-muted)]">Click an active alert row to acknowledge it.</p>
      <Table columns={COLUMNS} data={alerts} onRowClick={handleAcknowledge} />
    </div>
  );
}
