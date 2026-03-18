import { useEffect, useState } from "react";
import { Trash2, Edit3 } from "lucide-react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { api } from "../api/client";

const ACTION_COLUMNS = [
  { key: "action_type", label: "Action" },
  { key: "target", label: "Target", render: (v) => <span className="font-mono text-xs">{v?.slice(0, 12)}...</span> },
  { key: "status", label: "Status", render: (v) => <Badge label={v} /> },
  { key: "dry_run", label: "Dry Run", render: (v) => v ? "Yes" : "No" },
  { key: "ledger_tx_id", label: "Ledger TX", render: (v) => v ? <span className="font-mono text-xs">{v.slice(0, 12)}...</span> : "—" },
  { key: "executed_at", label: "Executed", render: (v) => new Date(v).toLocaleString() },
];

export default function Responses() {
  const [policies, setPolicies] = useState([]);
  const [actions, setActions] = useState([]);
  const [form, setForm] = useState({ name: "", event_type_match: "*", min_risk_score: 0.7, action: "block_ip", dry_run: false });
  const [editId, setEditId] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [p, a] = await Promise.all([api.listPolicies(), api.listActions()]);
      setPolicies(p); setActions(a);
    } catch {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editId) {
        await api.updatePolicy(editId, { ...form, min_risk_score: parseFloat(form.min_risk_score) });
        toast("Policy updated", "success");
        setEditId(null);
      } else {
        await api.createPolicy({ ...form, min_risk_score: parseFloat(form.min_risk_score) });
        toast("Policy created", "success");
      }
      setForm({ name: "", event_type_match: "*", min_risk_score: 0.7, action: "block_ip", dry_run: false });
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  const handleEdit = (policy) => {
    setEditId(policy.id);
    setForm({
      name: policy.name,
      event_type_match: policy.event_type_match,
      min_risk_score: policy.min_risk_score,
      action: policy.action,
      dry_run: policy.dry_run,
    });
  };

  const handleDelete = async (id) => {
    try {
      await api.deletePolicy(id);
      toast("Policy deleted", "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  const handleCancel = () => {
    setEditId(null);
    setForm({ name: "", event_type_match: "*", min_risk_score: 0.7, action: "block_ip", dry_run: false });
  };

  if (loading && policies.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Autonomous Response Engine</h2>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">{editId ? "Edit Policy" : "Create Response Policy"}</h3>
        <form onSubmit={handleSubmit} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Policy Name</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-48" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Event Match</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-32" value={form.event_type_match} onChange={(e) => setForm({ ...form, event_type_match: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Min Risk Score</label>
            <input type="number" step="0.05" min="0" max="1" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-24" value={form.min_risk_score} onChange={(e) => setForm({ ...form, min_risk_score: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Action</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={form.action} onChange={(e) => setForm({ ...form, action: e.target.value })}>
              {["block_ip", "quarantine", "escalate", "notify", "rate_limit"].map((a) => <option key={a} value={a}>{a}</option>)}
            </select>
          </div>
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input type="checkbox" checked={form.dry_run} onChange={(e) => setForm({ ...form, dry_run: e.target.checked })} className="rounded" />
            Dry Run
          </label>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90">{editId ? "Update" : "Create"}</button>
          {editId && <button type="button" onClick={handleCancel} className="px-4 py-2 rounded-lg bg-[var(--color-border)] text-white text-sm hover:opacity-90">Cancel</button>}
        </form>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Policies</h3>
        <div className="overflow-x-auto rounded-xl border border-[var(--color-border)]">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-[var(--color-surface-alt)] border-b border-[var(--color-border)]">
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Name</th>
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Match</th>
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Min Score</th>
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Action</th>
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Status</th>
                <th className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">Dry Run</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {policies.map((p) => (
                <tr key={p.id} className="border-b border-[var(--color-border)] hover:bg-white/5">
                  <td className="px-4 py-3">{p.name}</td>
                  <td className="px-4 py-3">{p.event_type_match}</td>
                  <td className="px-4 py-3">{(p.min_risk_score * 100).toFixed(0)}%</td>
                  <td className="px-4 py-3">{p.action}</td>
                  <td className="px-4 py-3"><Badge label={p.enabled ? "active" : "dismissed"} /></td>
                  <td className="px-4 py-3">{p.dry_run ? "Yes" : "No"}</td>
                  <td className="px-4 py-3 flex gap-2">
                    <button onClick={() => handleEdit(p)} className="p-1.5 rounded hover:bg-white/10"><Edit3 size={14} /></button>
                    <button onClick={() => handleDelete(p.id)} className="p-1.5 rounded hover:bg-red-500/20 text-red-400"><Trash2 size={14} /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Executed Actions</h3>
        <Table columns={ACTION_COLUMNS} data={actions} />
      </div>
    </div>
  );
}
