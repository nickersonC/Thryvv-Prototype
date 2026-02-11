import { Navigate, Route, Routes } from "react-router-dom";
import Login from "./components/Login";
import DemoTimeSelectorNav from "./components/TimeSelectorNav/DemoTimeSelectorNav";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Login />} />
      <Route path="/time-selector-dev" element={<DemoTimeSelectorNav />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
