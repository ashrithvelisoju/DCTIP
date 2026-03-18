import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Spinner from "../components/Spinner";
import { api } from "../api/client";

const COLUMNS = [
  { key: "title", label: "Title" },
  { key: "severity", label: "Severity", render: (v) => <Badge label={v} /> },
  { key: "status", label: "Status", render: (v) => <Badge label={v} /> },
  { key: "risk_score", label: "Risk", render: (v) => <span className="font-mono">{(v * 100).toFixed(0)}%</span> },
  { key: "response_action", label: "Response", render: (v) => v || "—" },
  { key: "ledger_tx_id", label: "Ledger TX", render: (v) => v ? <span className="font-mono text-xs">{v.slice(0, 12)}...</span> : "—" },
  { key: "created_at", label: "Created", render: (v) => new Date(v).toLocaleString() },
];

export default function Incidents() {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    api.listIncidents().then(setIncidents).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading && incidents.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Incidents</h2>
      <p className="text-sm text-[var(--color-text-muted)]">Click an incident to view its full timeline and response details.</p>
      <Table columns={COLUMNS} data={incidents} onRowClick={(row) => navigate(`/incidents/${row.id}`)} />
    </div>
  );
}
