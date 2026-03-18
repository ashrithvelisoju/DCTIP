import { useEffect, useState } from "react";
import { Shield, Lock, Bell, Trash2, Send } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceDot } from "recharts";
import Spinner from "../components/Spinner";
import Badge from "../components/Badge";
import { toast } from "../components/Toast";
import { api } from "../api/client";

const PRIVACY_ACCURACY_DATA = [
  { epsilon: 0.1, accuracy: 72 }, { epsilon: 0.3, accuracy: 78 }, { epsilon: 0.5, accuracy: 83 },
  { epsilon: 0.8, accuracy: 87 }, { epsilon: 1.0, accuracy: 90 }, { epsilon: 1.5, accuracy: 93 },
  { epsilon: 2.0, accuracy: 95 }, { epsilon: 3.0, accuracy: 97 }, { epsilon: 5.0, accuracy: 98 },
];

export default function Settings() {
  const [privacy, setPrivacy] = useState(null);
  const [channels, setChannels] = useState([]);
  const [chForm, setChForm] = useState({ name: "", channel_type: "slack", config_json: "{}", severity_filter: "all" });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    Promise.all([
      api.getPrivacySettings().then(setPrivacy),
      api.listNotificationChannels().then(setChannels),
    ]).catch(() => {}).finally(() => setLoading(false));
  }, []);

  const handleSavePrivacy = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await api.updatePrivacySettings({
        epsilon: privacy.epsilon, delta: privacy.delta, noise_multiplier: privacy.noise_multiplier,
        max_grad_norm: privacy.max_grad_norm, secure_aggregation: privacy.secure_aggregation,
        min_participants: privacy.min_participants, share_model_updates: privacy.share_model_updates,
        share_performance_metrics: privacy.share_performance_metrics,
      });
      setPrivacy(updated);
      toast("Privacy settings saved", "success");
    } catch (err) { toast(err.message, "error"); }
    setSaving(false);
  };

  const handleCreateChannel = async (e) => {
    e.preventDefault();
    try {
      await api.createNotificationChannel(chForm);
      setChForm({ name: "", channel_type: "slack", config_json: "{}", severity_filter: "all" });
      setChannels(await api.listNotificationChannels());
      toast("Channel created", "success");
    } catch (err) { toast(err.message, "error"); }
  };

  const handleDeleteChannel = async (id) => {
    try {
      await api.deleteNotificationChannel(id);
      setChannels(await api.listNotificationChannels());
      toast("Channel removed", "success");
    } catch (err) { toast(err.message, "error"); }
  };

  const handleTestChannel = async (id) => {
    try {
      await api.testNotificationChannel(id);
      toast("Test notification sent", "success");
    } catch (err) { toast(err.message, "error"); }
  };

  if (loading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;
  if (!privacy) return <p className="text-[var(--color-text-muted)]">Unable to load settings.</p>;

  const set = (key, val) => setPrivacy({ ...privacy, [key]: val });
  const currentAccuracy = PRIVACY_ACCURACY_DATA.reduce((prev, curr) =>
    Math.abs(curr.epsilon - privacy.epsilon) < Math.abs(prev.epsilon - privacy.epsilon) ? curr : prev
  );

  return (
    <div className="space-y-6 max-w-3xl">
      <h2 className="text-2xl font-bold">Settings</h2>

      <form onSubmit={handleSavePrivacy} className="space-y-6">
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5 space-y-4">
          <div className="flex items-center gap-2 mb-2">
            <Shield size={20} className="text-[var(--color-primary)]" />
            <h3 className="text-lg font-semibold">Differential Privacy</h3>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-[var(--color-text-muted)] mb-1">Epsilon (privacy budget)</label>
              <input type="number" step="0.1" min="0.1" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-full" value={privacy.epsilon} onChange={(e) => set("epsilon", parseFloat(e.target.value))} />
            </div>
            <div>
              <label className="block text-xs text-[var(--color-text-muted)] mb-1">Delta</label>
              <input type="number" step="0.00001" min="0" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-full" value={privacy.delta} onChange={(e) => set("delta", parseFloat(e.target.value))} />
            </div>
            <div>
              <label className="block text-xs text-[var(--color-text-muted)] mb-1">Noise Multiplier</label>
              <input type="number" step="0.1" min="0" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-full" value={privacy.noise_multiplier} onChange={(e) => set("noise_multiplier", parseFloat(e.target.value))} />
            </div>
            <div>
              <label className="block text-xs text-[var(--color-text-muted)] mb-1">Max Gradient Norm</label>
              <input type="number" step="0.1" min="0.1" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-full" value={privacy.max_grad_norm} onChange={(e) => set("max_grad_norm", parseFloat(e.target.value))} />
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-base font-semibold mb-3">Privacy vs. Accuracy Trade-off</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={PRIVACY_ACCURACY_DATA}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
              <XAxis dataKey="epsilon" stroke="var(--color-text-muted)" fontSize={12} label={{ value: "Epsilon (lower = more privacy)", position: "bottom", offset: -5, fontSize: 10, fill: "var(--color-text-muted)" }} />
              <YAxis stroke="var(--color-text-muted)" fontSize={12} unit="%" domain={[70, 100]} />
              <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: 8, color: "var(--color-text)" }} />
              <Line type="monotone" dataKey="accuracy" stroke="var(--color-primary)" strokeWidth={2} dot={false} />
              <ReferenceDot x={currentAccuracy.epsilon} y={currentAccuracy.accuracy} r={6} fill="var(--color-danger)" stroke="white" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
          <p className="text-xs text-[var(--color-text-muted)] mt-2 text-center">
            Your setting: epsilon={privacy.epsilon} ~ {currentAccuracy.accuracy}% estimated accuracy
          </p>
        </div>

        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5 space-y-4">
          <div className="flex items-center gap-2 mb-2">
            <Lock size={20} className="text-[#8b5cf6]" />
            <h3 className="text-lg font-semibold">Federated Learning Privacy</h3>
          </div>
          <label className="flex items-center gap-3 cursor-pointer">
            <input type="checkbox" checked={privacy.secure_aggregation} onChange={(e) => set("secure_aggregation", e.target.checked)} className="rounded" />
            <span className="text-sm">Enable Secure Aggregation</span>
          </label>
          <label className="flex items-center gap-3 cursor-pointer">
            <input type="checkbox" checked={privacy.share_model_updates} onChange={(e) => set("share_model_updates", e.target.checked)} className="rounded" />
            <span className="text-sm">Share Model Updates with Network</span>
          </label>
          <label className="flex items-center gap-3 cursor-pointer">
            <input type="checkbox" checked={privacy.share_performance_metrics} onChange={(e) => set("share_performance_metrics", e.target.checked)} className="rounded" />
            <span className="text-sm">Share Performance Metrics</span>
          </label>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Minimum Participants per Round</label>
            <input type="number" min="2" className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-24" value={privacy.min_participants} onChange={(e) => set("min_participants", parseInt(e.target.value))} />
          </div>
        </div>

        <button type="submit" disabled={saving} className="px-6 py-2.5 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90 disabled:opacity-50">
          {saving ? "Saving..." : "Save Privacy Settings"}
        </button>
      </form>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5 space-y-4">
        <div className="flex items-center gap-2 mb-2">
          <Bell size={20} className="text-[var(--color-warning)]" />
          <h3 className="text-lg font-semibold">Notification Channels</h3>
        </div>
        <form onSubmit={handleCreateChannel} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Name</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-36" value={chForm.name} onChange={(e) => setChForm({ ...chForm, name: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Type</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={chForm.channel_type} onChange={(e) => setChForm({ ...chForm, channel_type: e.target.value })}>
              {["email", "slack", "pagerduty", "webhook"].map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Severity Filter</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={chForm.severity_filter} onChange={(e) => setChForm({ ...chForm, severity_filter: e.target.value })}>
              {["all", "critical", "high", "medium", "low"].map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90">Add Channel</button>
        </form>
        {channels.length > 0 && (
          <div className="space-y-2 mt-3">
            {channels.map((ch) => (
              <div key={ch.id} className="flex items-center justify-between p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)]">
                <div>
                  <p className="text-sm font-medium">{ch.name}</p>
                  <p className="text-xs text-[var(--color-text-muted)]">{ch.channel_type} | Filter: {ch.severity_filter}</p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge label={ch.enabled ? "active" : "dismissed"} />
                  <button onClick={() => handleTestChannel(ch.id)} className="p-1.5 rounded hover:bg-white/10" title="Test"><Send size={14} /></button>
                  <button onClick={() => handleDeleteChannel(ch.id)} className="p-1.5 rounded hover:bg-red-500/20 text-red-400" title="Delete"><Trash2 size={14} /></button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
