import { useEffect, useState } from "react";
import { ThumbsUp, MessageSquare, Share2 } from "lucide-react";
import Badge from "../components/Badge";
import Spinner from "../components/Spinner";
import { toast } from "../components/Toast";
import { api } from "../api/client";

export default function Collaboration() {
  const [shares, setShares] = useState([]);
  const [selected, setSelected] = useState(null);
  const [discussions, setDiscussions] = useState([]);
  const [form, setForm] = useState({ title: "", threat_type: "malware", severity: "medium", shared_by: "", description: "", ioc_type: "", ioc_value: "" });
  const [discForm, setDiscForm] = useState({ author: "", content: "" });
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try { setShares(await api.listIntelShares()); } catch {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleShare = async (e) => {
    e.preventDefault();
    try {
      await api.createIntelShare(form);
      setForm({ title: "", threat_type: "malware", severity: "medium", shared_by: "", description: "", ioc_type: "", ioc_value: "" });
      toast("Intelligence shared", "success");
      await load();
    } catch (err) { toast(err.message, "error"); }
  };

  const handleSelect = async (share) => {
    setSelected(share);
    try { setDiscussions(await api.listDiscussions(share.id)); } catch {}
  };

  const handleUpvote = async (id) => {
    try { await api.upvoteShare(id); await load(); } catch {}
  };

  const handleAddDiscussion = async (e) => {
    e.preventDefault();
    if (!selected) return;
    try {
      await api.addDiscussion(selected.id, discForm);
      setDiscForm({ author: "", content: "" });
      setDiscussions(await api.listDiscussions(selected.id));
      toast("Comment added", "success");
    } catch (err) { toast(err.message, "error"); }
  };

  if (loading && shares.length === 0) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Collaboration Space</h2>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4">Share Threat Intelligence</h3>
        <form onSubmit={handleShare} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Title</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-48" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Threat Type</label>
            <select className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm" value={form.threat_type} onChange={(e) => setForm({ ...form, threat_type: e.target.value })}>
              {["malware", "ransomware", "phishing", "c2", "ddos", "anomaly"].map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">Shared By</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-32" value={form.shared_by} onChange={(e) => setForm({ ...form, shared_by: e.target.value })} required />
          </div>
          <div>
            <label className="block text-xs text-[var(--color-text-muted)] mb-1">IOC Value</label>
            <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-44" value={form.ioc_value} onChange={(e) => setForm({ ...form, ioc_value: e.target.value })} placeholder="optional" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90 flex items-center gap-2"><Share2 size={14} /> Share</button>
        </form>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="space-y-3">
          <h3 className="text-lg font-semibold">Shared Intelligence</h3>
          {shares.length === 0 && <p className="text-sm text-[var(--color-text-muted)]">No intelligence shared yet.</p>}
          {shares.map((s) => (
            <div
              key={s.id}
              onClick={() => handleSelect(s)}
              className={`p-4 rounded-xl border cursor-pointer transition-colors ${selected?.id === s.id ? "border-[var(--color-primary)] bg-[var(--color-primary)]/10" : "border-[var(--color-border)] bg-[var(--color-surface-alt)] hover:bg-white/5"}`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium text-sm">{s.title}</span>
                <Badge label={s.severity} />
              </div>
              <p className="text-xs text-[var(--color-text-muted)] mb-2">{s.description || s.threat_type}</p>
              <div className="flex items-center gap-4 text-xs text-[var(--color-text-muted)]">
                <span>By {s.shared_by}</span>
                {s.ioc_value && <span className="font-mono">{s.ioc_value}</span>}
                <button onClick={(e) => { e.stopPropagation(); handleUpvote(s.id); }} className="flex items-center gap-1 hover:text-[var(--color-primary)]"><ThumbsUp size={12} /> {s.upvotes}</button>
                {s.ledger_tx_id && <span className="font-mono text-[10px]">TX:{s.ledger_tx_id.slice(0,8)}</span>}
              </div>
            </div>
          ))}
        </div>

        <div className="space-y-3">
          <h3 className="text-lg font-semibold">Discussion {selected && `- ${selected.title}`}</h3>
          {!selected && <p className="text-sm text-[var(--color-text-muted)]">Select a shared item to view discussions.</p>}
          {selected && (
            <>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {discussions.length === 0 && <p className="text-sm text-[var(--color-text-muted)]">No comments yet.</p>}
                {discussions.map((d) => (
                  <div key={d.id} className="p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)]">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-medium">{d.author}</span>
                      <span className="text-[10px] text-[var(--color-text-muted)]">{new Date(d.created_at).toLocaleString()}</span>
                    </div>
                    <p className="text-sm">{d.content}</p>
                  </div>
                ))}
              </div>
              <form onSubmit={handleAddDiscussion} className="flex gap-2">
                <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm w-28" value={discForm.author} onChange={(e) => setDiscForm({ ...discForm, author: e.target.value })} placeholder="Your name" required />
                <input className="px-3 py-2 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)] text-sm flex-1" value={discForm.content} onChange={(e) => setDiscForm({ ...discForm, content: e.target.value })} placeholder="Add a comment..." required />
                <button type="submit" className="px-3 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:opacity-90"><MessageSquare size={16} /></button>
              </form>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
