const API_BASE = "/api/v1";
const API_KEY = "dctip-dev-key-2026";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": API_KEY,
      ...options.headers,
    },
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  health: () => fetch("/health").then((r) => r.json()),

  // Auth
  register: (data) => request("/auth/register", { method: "POST", body: JSON.stringify(data) }),
  login: (data) => request("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  listUsers: () => request("/auth/users"),

  // Threats
  ingestThreat: (data) => request("/threats/ingest", { method: "POST", body: JSON.stringify(data) }),
  listThreats: (params = "") => request(`/threats${params ? "?" + params : ""}`),
  getThreat: (id) => request(`/threats/${id}`),

  // Incidents
  listIncidents: (params = "") => request(`/incidents${params ? "?" + params : ""}`),
  getIncident: (id) => request(`/incidents/${id}`),
  updateIncident: (id, data) => request(`/incidents/${id}`, { method: "PATCH", body: JSON.stringify(data) }),

  // Federated Learning
  registerNode: (data) => request("/fl/nodes/register", { method: "POST", body: JSON.stringify(data) }),
  listNodes: () => request("/fl/nodes"),
  startRound: () => request("/fl/rounds/start", { method: "POST" }),
  listRounds: () => request("/fl/rounds"),
  getRound: (id) => request(`/fl/rounds/${id}`),
  listModels: () => request("/fl/models"),
  getPrivacySettings: () => request("/fl/privacy"),
  updatePrivacySettings: (data) => request("/fl/privacy", { method: "PATCH", body: JSON.stringify(data) }),

  // Response
  listPolicies: () => request("/responses/policies"),
  createPolicy: (data) => request("/responses/policies", { method: "POST", body: JSON.stringify(data) }),
  updatePolicy: (id, data) => request(`/responses/policies/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deletePolicy: (id) => request(`/responses/policies/${id}`, { method: "DELETE" }),
  listActions: () => request("/responses/actions"),

  // Ledger
  listLedgerEvents: (params = "") => request(`/ledger/events${params ? "?" + params : ""}`),
  verifyChain: () => request("/ledger/verify"),
  verifyEvent: (id) => request(`/ledger/verify/${id}`),

  // Alerts
  listAlerts: (params = "") => request(`/alerts${params ? "?" + params : ""}`),
  updateAlert: (id, data) => request(`/alerts/${id}`, { method: "PATCH", body: JSON.stringify(data) }),

  // Edge Computing
  createEdgeNode: (data) => request("/edge/nodes", { method: "POST", body: JSON.stringify(data) }),
  listEdgeNodes: () => request("/edge/nodes"),
  edgeHeartbeat: (id, data) => request(`/edge/nodes/${id}/heartbeat`, { method: "POST", body: JSON.stringify(data) }),
  createEdgeDetection: (data) => request("/edge/detections", { method: "POST", body: JSON.stringify(data) }),
  listEdgeDetections: (params = "") => request(`/edge/detections${params ? "?" + params : ""}`),

  // Collaboration
  createIntelShare: (data) => request("/collaboration/shares", { method: "POST", body: JSON.stringify(data) }),
  listIntelShares: (params = "") => request(`/collaboration/shares${params ? "?" + params : ""}`),
  getIntelShare: (id) => request(`/collaboration/shares/${id}`),
  upvoteShare: (id) => request(`/collaboration/shares/${id}/upvote`, { method: "POST" }),
  addDiscussion: (id, data) => request(`/collaboration/shares/${id}/discussions`, { method: "POST", body: JSON.stringify(data) }),
  listDiscussions: (id) => request(`/collaboration/shares/${id}/discussions`),

  // Threat Intel Feeds
  createFeed: (data) => request("/feeds", { method: "POST", body: JSON.stringify(data) }),
  listFeeds: () => request("/feeds"),
  syncFeed: (id) => request(`/feeds/${id}/sync`, { method: "POST" }),
  createIOC: (data) => request("/feeds/iocs", { method: "POST", body: JSON.stringify(data) }),
  listIOCs: (params = "") => request(`/feeds/iocs/list${params ? "?" + params : ""}`),

  // System Health
  systemHealth: () => request("/system/health"),

  // Response Tiers
  listTiers: () => request("/responses/tiers"),
  updateTier: (level, data) => request(`/responses/tiers/${level}`, { method: "PUT", body: JSON.stringify(data) }),

  // Playbooks
  listPlaybooks: () => request("/responses/playbooks"),
  createPlaybook: (data) => request("/responses/playbooks", { method: "POST", body: JSON.stringify(data) }),
  updatePlaybook: (id, data) => request(`/responses/playbooks/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deletePlaybook: (id) => request(`/responses/playbooks/${id}`, { method: "DELETE" }),
  executePlaybook: (id, incidentId) => request(`/responses/playbooks/${id}/execute${incidentId ? "?incident_id=" + incidentId : ""}`, { method: "POST" }),
  listExecutions: () => request("/responses/playbooks/executions"),

  // Notifications
  listNotificationChannels: () => request("/notifications/channels"),
  createNotificationChannel: (data) => request("/notifications/channels", { method: "POST", body: JSON.stringify(data) }),
  updateNotificationChannel: (id, data) => request(`/notifications/channels/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteNotificationChannel: (id) => request(`/notifications/channels/${id}`, { method: "DELETE" }),
  testNotificationChannel: (id) => request(`/notifications/test/${id}`, { method: "POST" }),
  listNotificationLogs: () => request("/notifications/logs"),

  // Compliance
  listCompliancePolicies: (fw) => request(`/compliance/policies${fw ? "?framework=" + fw : ""}`),
  createCompliancePolicy: (data) => request("/compliance/policies", { method: "POST", body: JSON.stringify(data) }),
  updateCompliancePolicy: (id, data) => request(`/compliance/policies/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  listComplianceEvents: (policyId) => request(`/compliance/events${policyId ? "?policy_id=" + policyId : ""}`),
  createComplianceEvent: (data) => request("/compliance/events", { method: "POST", body: JSON.stringify(data) }),
  complianceSummary: () => request("/compliance/summary"),

  // Heatmap & MITRE
  threatHeatmap: () => request("/threats/heatmap"),
  mitreSummary: () => request("/threats/mitre-summary"),
};
