import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import DescribeCaseFull from "./pages/DescribeCaseFull";
import VoiceQA from "./pages/VoiceQA";
import VisualInsights from "./pages/VisualInsights";
import Profile from "./pages/Profile";
import InteractiveInvestigator from "./pages/InteractiveInvestigator";

function App() {
  return (
    <Router>
      <Routes>
        {/* Default route - Login */}
        <Route path="/" element={<Login />} />

        {/* Dashboard parent route */}
        <Route path="/dashboard" element={<Dashboard />}>
          {/* Nested subpages (rendered inside <Outlet /> in Dashboard) */}
          <Route path="describe" element={<DescribeCaseFull />} />
          <Route path="qa" element={<VoiceQA />} />
          <Route path="visuals" element={<VisualInsights />} />
          <Route path="ineraction" element={<InteractiveInvestigator />} />
          <Route path="profile" element={<Profile />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
