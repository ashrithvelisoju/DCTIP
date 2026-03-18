import { useEffect, useState } from "react";
import { CheckCircle, XCircle, Shield } from "lucide-react";
import Table from "../components/Table";
import Card from "../components/Card";
import { api } from "../api/client";

const COLUMNS = [
  { key: "index", label: "#" },
  { key: "event_type", label: "Event Type" },
  { key: "payload_hash", label: "Payload Hash", render: (v) => <span className="font-mono text-xs">{v?.slice(0, 16)}…</span> },
  { key: "previous_hash", label: "Prev Hash", render: (v) => <span className="font-mono text-xs">{v?.slice(0, 16)}…</span> },
  { key: "block_hash", label: "Block Hash", render: (v) => <span className="font-mono text-xs">{v?.slice(0, 16)}…</span> },
  { key: "created_at", label: "Timestamp", render: (v) => new Date(v).toLocaleString() },
];

export default function Ledger() {
  const [events, setEvents] = useState([]);
  const [verification, setVerification] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.listLedgerEvents().then(setEvents).catch(() => {});
  }, []);

  const handleVerify = async () => {
    setLoading(true);
    try {
      const result = await api.verifyChain();
      setVerification(result);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Audit Ledger</h2>
        <button
          onClick={handleVerify}
          disabled={loading}
          className="px-4 py-2 rounded-lg bg-[#8b5cf6] text-white text-sm font-medium hover:opacity-90 disabled:opacity-50 flex items-center gap-2"
        >
          <Shield size={16} />
          {loading ? "Verifying…" : "Verify Chain Integrity"}
        </button>
      </div>

      {verification && (
        <div className={`rounded-xl border p-5 flex items-center gap-4 ${
          verification.valid
            ? "border-green-500/30 bg-green-500/10"
            : "border-red-500/30 bg-red-500/10"
        }`}>
          {verification.valid
            ? <CheckCircle size={28} className="text-green-400" />
            : <XCircle size={28} className="text-red-400" />
          }
          <div>
            <p className="font-semibold">{verification.valid ? "Chain Integrity Verified" : "Integrity Failure"}</p>
            <p className="text-sm text-[var(--color-text-muted)]">{verification.message} — {verification.checked_blocks} block(s) checked</p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Card title="Total Ledger Events" value={events.length} icon={Shield} color="#8b5cf6" />
        <Card
          title="Chain Status"
          value={verification ? (verification.valid ? "Valid" : "Invalid") : "Unverified"}
          icon={verification?.valid ? CheckCircle : XCircle}
          color={verification ? (verification.valid ? "var(--color-success)" : "var(--color-danger)") : "var(--color-text-muted)"}
        />
      </div>

      <Table columns={COLUMNS} data={events} />
    </div>
  );
}
