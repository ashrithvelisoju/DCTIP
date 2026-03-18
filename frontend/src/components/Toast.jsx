import { useEffect, useState } from "react";
import { CheckCircle, XCircle, Info } from "lucide-react";

const ICONS = { success: CheckCircle, error: XCircle, info: Info };
const COLORS = {
  success: "border-green-500/40 bg-green-500/15 text-green-300",
  error: "border-red-500/40 bg-red-500/15 text-red-300",
  info: "border-blue-500/40 bg-blue-500/15 text-blue-300",
};

let _setToasts;

export function toast(message, type = "info") {
  if (_setToasts) {
    const id = Date.now();
    _setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => _setToasts((prev) => prev.filter((t) => t.id !== id)), 3500);
  }
}

export default function ToastContainer() {
  const [toasts, setToasts] = useState([]);
  _setToasts = setToasts;

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2 max-w-sm">
      {toasts.map((t) => {
        const Icon = ICONS[t.type] || Info;
        return (
          <div
            key={t.id}
            className={`flex items-center gap-3 px-4 py-3 rounded-lg border text-sm shadow-lg animate-[fadeIn_0.2s] ${COLORS[t.type] || COLORS.info}`}
          >
            <Icon size={18} />
            <span>{t.message}</span>
          </div>
        );
      })}
    </div>
  );
}
