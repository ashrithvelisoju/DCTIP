import { useEffect, useState } from "react";
import { Rss, Database, RefreshCw } from "lucide-react";
import Table from "../components/Table";
import Badge from "../components/Badge";
import Card from "../components/Card";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { api } from "../api/client";

const FEED_COLUMNS = [
  { key: "name", label: "Feed Name" },
  { key: "feed_type", label: "Type" },
  { key: "url", label: "URL", render: (v) => <span className="font-mono text-xs">{v.length > 40 ? v.slice(0, 40) + "…" : v}</span> },
  { key: "enabled", label: "Status", render: (v) => <Badge label={v ? "active" : "dismissed"} /> },
  { key: "ioc_count", label: "IOCs" },
  { key: "last_synced", label: "Last Synced", render: (v) => v ? new Date(v).toLocaleString() : "Never" },
];

const IOC_COLUMNS = [
  { key: "ioc_type", label: "Type" },
  { key: "value", label: "Value", render: (v) => <span className="font-mono text-xs">{v.length > 40 ? v.slice(0, 40) + "…" : v}</span> },
  { key: "threat_type", label: "Threat", render: (v) => v || "—" },
  { key: "severity", label: "Severity", render: (v) => <Badge label={v} /> },
  { key: "source", label: "Source", render: (v) => v || "—" },
  { key: "active", label: "Active", render: (v) => <Badge label={v ? "active" : "dismissed"} /> },
  { key: "last_seen", label: "Last Seen", render: (v) => new Date(v).toLocaleString() },
];

export default function ThreatFeeds() {
  const [feeds, setFeeds] = useState([]);
  const [iocs, setIOCs] = useState([]);
  const [form, setForm] = useState({ name: "", url: "", feed_type: "stix" });
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const [f, i] = await Promise.all([api.listFeeds(), api.listIOCs()]);
      setFeeds(f); setIOCs(i);
    } catch {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.createFeed(form);
      setForm({ name: "", url: "", feed_type: "stix" });
      toast("Feed added", "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  const handleSync = async (feed) => {
    setSyncing(feed.id);
    try {
      await api.syncFeed(feed.id);
      toast(`Synced ${feed.name}`, "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
    setSyncing(null);
  };

  if (loading && feeds.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Threat Intelligence Feeds</h2>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card title="Active Feeds" value={feeds.filter((f) => f.enabled).length} icon={Rss} color="var(--color-primary)" />
        <Card title="Total IOCs" value={iocs.length} icon={Database} color="var(--color-warning)" />
        <Card title="Feed Sources" value={feeds.length} icon={Rss} color="#8b5cf6" />
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Add Threat Feed</h3>
        <form onSubmit={handleCreate} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Name</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-44" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">URL</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-64" value={form.url} onChange={(e) => setForm({ ...form, url: e.target.value })} placeholder="https://" required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Type</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={form.feed_type} onChange={(e) => setForm({ ...form, feed_type: e.target.value })}>
              {["stix", "taxii", "csv", "json", "misp"].map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90">Add Feed</button>
        </form>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Feeds</h3>
        <div className="overflow-x-auto rounded-xl border border-[var(--color-border)]">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-[var(--color-surface-alt)] border-b border-[var(--color-border)]">
                {FEED_COLUMNS.map((c) => <th key={c.key} className="text-left px-4 py-3 font-medium text-[var(--color-text-muted)]">{c.label}</th>)}
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {feeds.map((f) => (
                <tr key={f.id} className="border-b border-[var(--color-border)] hover:bg-white/5">
                  {FEED_COLUMNS.map((c) => <td key={c.key} className="px-4 py-3">{c.render ? c.render(f[c.key], f) : f[c.key]}</td>)}
                  <td className="px-4 py-3">
                    <button onClick={() => handleSync(f)} disabled={syncing === f.id} className="px-3 py-1 rounded-lg bg-[var(--color-success)] text-white text-xs hover:opacity-90 disabled:opacity-50 flex items-center gap-1">
                      <RefreshCw size={12} className={syncing === f.id ? "animate-spin" : ""} /> Sync
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-3">Indicators of Compromise (IOCs)</h3>
        <Table columns={IOC_COLUMNS} data={iocs} />
      </div>
    </div>
  );
}
