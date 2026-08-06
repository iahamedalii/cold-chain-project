import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Monitoring from "./pages/Monitoring";
import Analytics from "./pages/Analytics";
import RoutingPage from "./pages/Routing";
import Alerts from "./pages/Alerts";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Monitoring />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/routing" element={<RoutingPage />} />
          <Route path="/alerts" element={<Alerts />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}