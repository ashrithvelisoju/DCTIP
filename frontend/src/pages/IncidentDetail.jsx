import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft, Clock, Shield, Link2 } from "lucide-react";
import Badge from "../components/Badge";
import Spinner from "../components/Spinner";
import { api } from "../api/client";

export default function IncidentDetail() {
  const { id } = useParams();
  const [incident, setIncident] = useState(null);
  const [threat, setThreat] = useState(null);
  const [actions, setActions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const inc = await api.getIncident(id);
        setIncident(inc);
        const t = await api.getThreat(inc.threat_event_id);
        setThreat(t);
        const all = await api.listActions();
        setActions(all.filter((a) => a.incident_id === id));
      } catch {}
      setLoading(false);
    })();
  }, [id]);

  if (loading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>;
  if (!incident) return <p className="text-[var(--color-text-muted)]">Incident not found.</p>;

  const timeline = [];
  if (threat) {
    timeline.push({ time: threat.detected_at, label: "Threat Detected", detail: `${threat.event_type} from ${threat.source_ip}`, type: "detect" });
  }
  timeline.push({ time: incident.created_at, label: "Incident Created", detail: incident.title, type: "create" });
  actions.forEach((a) => {
    timeline.push({ time: a.executed_at, label: `Action: ${a.action_type}`, detail: `Status: ${a.status}${a.tier_level ? ` (Tier ${a.tier_level})` : ""}`, type: a.dry_run ? "dry_run" : "action" });
  });
  if (incident.status === "responded") {
    timeline.push({ time: incident.updated_at, label: "Incident Responded", detail: `Response: ${incident.response_action || "N/A"}`, type: "respond" });
  }
  timeline.sort((a, b) => new Date(a.time) - new Date(b.time));

  return (
    <div className="space-y-6">
      <Link to="/incidents" className="flex items-center gap-2 text-sm text-[var(--color-text-muted)] hover:text-[var(--color-text)]">
        <ArrowLeft size={16} /> Back to Incidents
      </Link>

      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">{incident.title}</h2>
        <div className="flex items-center gap-3">
          <Badge label={incident.severity} />
          <Badge label={incident.status} />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <p className="text-xs text-[var(--color-text-muted)]">Risk Score</p>
          <p className="text-3xl font-bold mt-1" style={{ color: incident.risk_score >= 0.8 ? "var(--color-danger)" : incident.risk_score >= 0.5 ? "var(--color-warning)" : "var(--color-success)" }}>
            {(incident.risk_score * 100).toFixed(0)}%
          </p>
        </div>
        {threat && (
          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
            <p className="text-xs text-[var(--color-text-muted)]">MITRE ATT&CK</p>
            {threat.mitre_technique ? (
              <>
                <p className="text-sm font-mono text-[var(--color-primary)] mt-1">{threat.mitre_technique}</p>
                <p className="text-xs text-[var(--color-text-muted)]">{threat.mitre_tactic}</p>
              </>
            ) : <p className="text-sm mt-1 text-[var(--color-text-muted)]">Not mapped</p>}
          </div>
        )}
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <p className="text-xs text-[var(--color-text-muted)]">Ledger Transaction</p>
          {incident.ledger_tx_id ? (
            <p className="text-xs font-mono text-[var(--color-primary)] mt-1 break-all">{incident.ledger_tx_id}</p>
          ) : <p className="text-sm mt-1 text-[var(--color-text-muted)]">Not yet audited</p>}
        </div>
      </div>

      <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2"><Clock size={18} /> Response Timeline</h3>
        <div className="space-y-0">
          {timeline.map((entry, i) => (
            <div key={i} className="flex gap-4">
              <div className="flex flex-col items-center">
                <div className={`w-3 h-3 rounded-full flex-shrink-0 ${entry.type === "action" ? "bg-green-400" : entry.type === "dry_run" ? "bg-purple-400" : entry.type === "detect" ? "bg-red-400" : "bg-blue-400"}`} />
                {i < timeline.length - 1 && <div className="w-0.5 flex-1 bg-[var(--color-border)]" />}
              </div>
              <div className="pb-6">
                <p className="text-sm font-medium">{entry.label}</p>
                <p className="text-xs text-[var(--color-text-muted)]">{entry.detail}</p>
                <p className="text-[10px] text-[var(--color-text-muted)] mt-0.5">{new Date(entry.time).toLocaleString()}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {actions.length > 0 && (
        <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-surface-alt)] p-5">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2"><Shield size={18} /> Response Actions</h3>
          <div className="space-y-2">
            {actions.map((a) => (
              <div key={a.id} className="flex items-center justify-between p-3 rounded-lg bg-[var(--color-surface)] border border-[var(--color-border)]">
                <div>
                  <p className="text-sm font-medium">{a.action_type}</p>
                  <p className="text-xs text-[var(--color-text-muted)]">{a.tier_level ? `Tier ${a.tier_level}` : "Manual"} | Confidence: {a.confidence ? `${(a.confidence * 100).toFixed(0)}%` : "N/A"}</p>
                </div>
                <div className="flex items-center gap-3">
                  <Badge label={a.status} />
                  {a.ledger_tx_id && <span className="font-mono text-[10px] text-[var(--color-text-muted)]">{a.ledger_tx_id.slice(0, 10)}...</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
