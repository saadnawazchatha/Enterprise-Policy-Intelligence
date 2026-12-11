import { useEffect, useState } from "react";

import ManagerPanel from "./components/ManagerPanel";
import Published from "./components/Published";

import "./App.css";

type Health = {
  status: string;
  version?: string;
};

export default function App() {
  const [health, setHealth] = useState<Health>({
    status: "checking"
  });

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;

    async function check() {
      try {
        const response = await fetch("/api/health", {
          cache: "no-store",
          signal: AbortSignal.timeout(3000),
        });

        if (!response.ok) throw new Error();

        const data = await response.json();

        if (data.status !== "healthy") throw new Error();

        if (active) setHealth(data);

      } catch {
        if (active) {
          setHealth({ status: "unavailable" });
        }

      } finally {
        if (active) {
          timer = setTimeout(check, 3000);
        }
      }
    }

    void check();

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, []);

  return (
    <main className="container">
      <span className="label">
        ENTERPRISE AI SYSTEM
      </span>

      <h1>Enterprise Policy Intelligence</h1>

      <p className="description">
        Read current policies and trace each clause to its source.
      </p>

      <div className="status-card" role="status">
        <span
          className={"status-indicator " + health.status}
        />

        <span>Backend</span>

        <strong className={health.status}>
          {health.status.toUpperCase()}
        </strong>

        {health.version && (
          <span>v{health.version}</span>
        )}
      </div>

      <Published />
      <ManagerPanel />
    </main>
  );
}