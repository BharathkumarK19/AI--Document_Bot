import { NavLink, Route, Routes, Navigate } from "react-router-dom";

import Home from "./pages/Home";
import Viewer from "./pages/Viewer";
import Vault from "./pages/Vault";
import WorkspacePage from "./pages/WorkspacePage";

function AppShell({ children }) {
  const navItems = [
    { to: "/", label: "Build Workspace" },
    { to: "/vault", label: "Knowledge Vault" }
  ];

  return (
    <div className="min-h-screen">
      <div className="mx-auto flex min-h-screen w-full max-w-[1480px] flex-col px-4 pb-14 pt-6 sm:px-6 lg:px-10">
        <header className="glass-panel sticky top-4 z-30 mb-8 rounded-[24px] px-5 py-4">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <div className="font-sans text-2xl font-bold text-slate-900">VectorVault 2.0</div>
              <div className="text-sm text-slate-600">Interactive AI Learning Platform</div>
            </div>

            <nav className="flex flex-wrap gap-2">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `rounded-2xl px-4 py-2 text-sm font-medium transition ${
                      isActive
                        ? "bg-sky-500 text-white shadow-sm"
                        : "text-slate-600 hover:bg-sky-50 hover:text-slate-900"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </div>
        </header>

        <main className="flex-1">{children}</main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/viewer" element={<Viewer />} />
        <Route path="/vault" element={<Vault />} />
        <Route path="/workspace/:workspaceId" element={<WorkspacePage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppShell>
  );
}
