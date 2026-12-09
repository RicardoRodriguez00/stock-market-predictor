import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Home from "./pages/Home";
import Dashboard from "./pages/Dashboard";
import EducationalResources from "./pages/EducationalResources";
import StockDetail from "./pages/StockDetail";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Account from "./pages/Account";
import Watchlist from "./pages/Watchlist";

import Alerts from "./pages/Alerts";
import Notifications from "./pages/Notifications";

import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";

// BrowserRouter enables client-side navigation without full page reloads.
function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Main page */}
        <Route path="/" element={<Home />} />
        {/* Registered investor login */}
        <Route path="/login" element={<Login />} />
        {/* New investor registration */}
        <Route path="/register" element={<Register />} />
        {/*Password Recovery (SCRUM-30) */}
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        {/* Saved account information */}
        <Route path="/account" element={<Account />} />
        <Route path="/watchlist" element={<Watchlist />} />
        {/* Grid of all tracked defense stocks */}
        <Route path="/dashboard" element={<Dashboard />} />
        {/* US-43: Public investment education */}
        <Route path="/education" element={<EducationalResources />} />
        {/* Shows the data for an individual stock */}
        <Route path="/stocks/:ticker" element={<StockDetail />} />
       {/* US-39/40: Absolute-price alerts */}
        <Route path="/alerts" element={<Alerts />} />
        {/* US-41: Percentage-change alerts */}
        <Route path="/market-alerts" element={<Navigate to="/alerts" replace />} />
        {/* US-41: Notification history */}
        <Route path="/notifications" element={<Notifications />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
