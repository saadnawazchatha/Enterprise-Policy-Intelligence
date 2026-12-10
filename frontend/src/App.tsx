import { useEffect, useState } from "react";
import "./App.css";

// Load the backend URL from environment configuration.
const API_URL = import.meta.env.VITE_API_URL;

// Define the possible backend connection states.
type BackendStatus = "checking" | "healthy" | "unavailable";

function App() {
  const [status, setStatus] = useState<BackendStatus>("checking");

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;

    // Check whether the FastAPI backend is available.
    async function checkBackend() {
      try {
        const response = await fetch(`${API_URL}/api/health`, {
          signal: AbortSignal.timeout(3000),
        });

        if (!response.ok) {
          throw new Error("Backend unavailable");
        }

        const data = await response.json();

        if (active) {
          setStatus(
            data.status === "healthy" ? "healthy" : "unavailable"
          );
        }
      } catch {
        if (active) {
          setStatus("unavailable");
        }
      } finally {
        // Schedule the next health check.
        if (active) {
          timer = setTimeout(checkBackend, 3000);
        }
      }
    }

    checkBackend();

    // Clean up when the component is unmounted.
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, []);

  return (
    <main className="container">
      <span className="label">ENTERPRISE AI SYSTEM</span>

      <h1>Enterprise Policy Intelligence</h1>

      <p className="description">
        AI-powered policy management and retrieval-augmented generation.
      </p>

      <div className="status-card">
        <span className={`status-indicator ${status}`} />
        <span>Backend Status:</span>
        <strong className={status}>
          {status.toUpperCase()}
        </strong>
      </div>

      <p className="version">Development Version 0.1.0</p>
    </main>
  );
}

export default App;