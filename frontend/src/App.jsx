
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import CardDetails from "./pages/CardDetails";
import "./App.css";
import { CONDITIONS, RANGES } from "./constants";
function App() {
  return (
    <BrowserRouter>
      <nav>
        <Link to="/">Pokémon Market Analytics</Link>
      </nav>

      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/cards/:cardId" element={<CardDetails />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
