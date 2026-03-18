const COLORS = {
  critical: "bg-red-500/15 text-red-400 border-red-500/30",
  high: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  medium: "bg-yellow-500/15 text-yellow-400 border-yellow-500/30",
  low: "bg-blue-500/15 text-blue-400 border-blue-500/30",
  info: "bg-slate-500/15 text-slate-400 border-slate-500/30",
  open: "bg-yellow-500/15 text-yellow-400 border-yellow-500/30",
  responded: "bg-green-500/15 text-green-400 border-green-500/30",
  closed: "bg-slate-500/15 text-slate-400 border-slate-500/30",
  active: "bg-green-500/15 text-green-400 border-green-500/30",
  acknowledged: "bg-blue-500/15 text-blue-400 border-blue-500/30",
  dismissed: "bg-slate-500/15 text-slate-400 border-slate-500/30",
  completed: "bg-green-500/15 text-green-400 border-green-500/30",
  training: "bg-yellow-500/15 text-yellow-400 border-yellow-500/30",
  pending: "bg-slate-500/15 text-slate-400 border-slate-500/30",
  executed: "bg-green-500/15 text-green-400 border-green-500/30",
  dry_run: "bg-purple-500/15 text-purple-400 border-purple-500/30",
};

export default function Badge({ label }) {
  const classes = COLORS[label?.toLowerCase()] || COLORS.info;
  return (
    <span className={`inline-block px-2.5 py-0.5 text-xs font-medium rounded-full border ${classes}`}>
      {label}
    </span>
  );
}
