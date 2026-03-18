import { BrowserRouter, Routes, Route } from "react-router-dom";
import DashboardLayout from "./layouts/DashboardLayout";
import Overview from "./pages/Overview";
import Threats from "./pages/Threats";
import Incidents from "./pages/Incidents";
import IncidentDetail from "./pages/IncidentDetail";
import Federated from "./pages/Federated";
import Responses from "./pages/Responses";
import Ledger from "./pages/Ledger";
import Alerts from "./pages/Alerts";
import EdgeComputing from "./pages/EdgeComputing";
import Collaboration from "./pages/Collaboration";
import ThreatFeeds from "./pages/ThreatFeeds";
import SystemHealth from "./pages/SystemHealth";
import Settings from "./pages/Settings";
import Compliance from "./pages/Compliance";
import Executive from "./pages/Executive";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route index element={<Overview />} />
          <Route path="threats" element={<Threats />} />
          <Route path="incidents" element={<Incidents />} />
          <Route path="incidents/:id" element={<IncidentDetail />} />
          <Route path="federated" element={<Federated />} />
          <Route path="responses" element={<Responses />} />
          <Route path="ledger" element={<Ledger />} />
          <Route path="alerts" element={<Alerts />} />
          <Route path="edge" element={<EdgeComputing />} />
          <Route path="collaboration" element={<Collaboration />} />
          <Route path="feeds" element={<ThreatFeeds />} />
          <Route path="health" element={<SystemHealth />} />
          <Route path="settings" element={<Settings />} />
          <Route path="compliance" element={<Compliance />} />
          <Route path="executive" element={<Executive />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
