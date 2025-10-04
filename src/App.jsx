import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import Explore from "./pages/Explore";
import SmartGuide from "./pages/SmartGuide";

const NavItem = ({ to, children }) => (
  <NavLink
    to={to}
    className={({ isActive }) =>
      [
        "px-3 py-2 rounded-xl text-sm font-medium transition",
        isActive ? "bg-white text-indigo-700 shadow-sm" : "text-white/90 hover:text-white"
      ].join(" ")
    }
  >
    {children}
  </NavLink>
);

export default function App() {
  return (
    <BrowserRouter>
      <header className="sticky top-0 z-40 bg-indigo-600">
        <div className="mx-auto max-w-7xl px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-2xl">🏯</span>
            <h1 className="text-white text-xl sm:text-2xl font-semibold">
              Monastery Tour Guide
            </h1>
          </div>
          <nav className="flex gap-2">
            <NavItem to="/">Explore</NavItem>
            <NavItem to="/guide">Smart Guide</NavItem>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Explore />} />
          <Route path="/guide" element={<SmartGuide />} />
        </Routes>
      </main>

      <footer className="border-t bg-white">
        <div className="mx-auto max-w-7xl px-4 py-4 text-xs text-gray-500">
          © {new Date().getFullYear()} Monastery Tour Guide
        </div>
      </footer>
    </BrowserRouter>
  );
}
