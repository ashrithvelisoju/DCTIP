import { useEffect, useState } from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from "recharts";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { Brain, Users, Cpu } from "lucide-react";
import { api } from "../api/client";

const ROUND_COLUMNS = [
  { key: "round_number", label: "Round" },
  { key: "status", label: "Status", render: (v) => <Badge label={v} /> },
  { key: "participants", label: "Participants" },
  { key: "accuracy", label: "Accuracy", render: (v) => v != null ? `${(v * 100).toFixed(1)}%` : "—" },
  { key: "loss", label: "Loss", render: (v) => v != null ? v.toFixed(4) : "—" },
  { key: "model_version", label: "Model", render: (v) => v || "—" },
  { key: "started_at", label: "Started", render: (v) => new Date(v).toLocaleString() },
];

const NODE_COLUMNS = [
  { key: "name", label: "Node Name" },
  { key: "organization", label: "Organization", render: (v) => v || "—" },
  { key: "status", label: "Status", render: (v) => <Badge label={v} /> },
  { key: "reputation_score", label: "Reputation", render: (v) => <span className="font-mono">{(v * 100).toFixed(0)}%</span> },
  { key: "contribution_points", label: "Points" },
  { key: "rounds_participated", label: "Rounds" },
  { key: "last_seen", label: "Last Seen", render: (v) => new Date(v).toLocaleString() },
];

export default function Federated() {
  const [nodes, setNodes] = useState([]);
  const [rounds, setRounds] = useState([]);
  const [models, setModels] = useState([]);
  const [regForm, setRegForm] = useState({ name: "", organization: "" });
  const [loading, setLoading] = useState(false);

  const load = () => Promise.all([
    api.listNodes().then(setNodes),
    api.listRounds().then(setRounds),
    api.listModels().then(setModels),
  ]).catch(() => {});

  useEffect(() => { load(); }, []);

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.registerNode(regForm);
      setRegForm({ name: "", organization: "" });
      await load();
    } finally {
      setLoading(false);
    }
  };

  const handleStartRound = async () => {
    setLoading(true);
    try {
      await api.startRound();
      await load();
    } finally {
      setLoading(false);
    }
  };

  const chartData = [...rounds]
    .sort((a, b) => a.round_number - b.round_number)
    .map((r) => ({
      round: `R${r.round_number}`,
      accuracy: r.accuracy ? +(r.accuracy * 100).toFixed(1) : 0,
      loss: r.loss ? +(r.loss * 100).toFixed(1) : 0,
    }));

  const activeModel = models.find((m) => m.is_active);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Federated Learning</h2>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card title="Registered Nodes" value={nodes.length} icon={Users} color="var(--color-primary)" />
        <Card title="Completed Rounds" value={rounds.filter((r) => r.status === "completed").length} icon={Brain} color="var(--color-success)" />
        <Card title="Active Model" value={activeModel?.version || "None"} icon={Cpu} color="#8b5cf6" />
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Register Node</h3>
        <form onSubmit={handleRegister} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Node Name</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-48" value={regForm.name} onChange={(e) => setRegForm({ ...regForm, name: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Organization</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-48" value={regForm.organization} onChange={(e) => setRegForm({ ...regForm, organization: e.target.value })} />
          </div>
          <button type="submit" disabled={loading} className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90 disabled:opacity-50">Register</button>
          <button type="button" onClick={handleStartRound} disabled={loading} className="px-4 py-2 rounded-lg bg-[var(--color-success)] text-white text-sm font-medium hover:opacity-90 disabled:opacity-50">Start Training Round</button>
        </form>
      </div>

      {chartData.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
            <h3 className="text-base font-semibold mb-3">Accuracy Trend</h3>
            <ResponsiveContainer width="100%" height={220}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="round" stroke="var(--color-text-muted)" fontSize={12} />
                <YAxis stroke="var(--color-text-muted)" fontSize={12} unit="%" />
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
                <Line type="monotone" dataKey="accuracy" stroke="var(--color-primary)" strokeWidth={2} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
            <h3 className="text-base font-semibold mb-3">Loss per Round</h3>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="round" stroke="var(--color-text-muted)" fontSize={12} />
                <YAxis stroke="var(--color-text-muted)" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
                <Bar dataKey="loss" fill="var(--color-warning)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      <div>
        <h3 className="text-lg font-semibold mb-3">Training Rounds</h3>
        <Table columns={ROUND_COLUMNS} data={rounds} />
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Registered Nodes</h3>
        <Table columns={NODE_COLUMNS} data={nodes} />
      </div>
    </div>
  );
}
