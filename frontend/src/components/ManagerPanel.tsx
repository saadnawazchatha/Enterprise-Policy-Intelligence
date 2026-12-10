import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import "./ManagerPanel.css";
import PolicyUpload from "./PolicyUpload";


// Authentication response structure.
interface SessionResponse {
  authenticated: boolean;
  username: string;
}

// Protected management response structure.
interface ManagementResponse {
  authorized: boolean;
  username: string;
  message: string;
}


// Extract a meaningful error from an API response.
async function getErrorMessage(response: Response): Promise<string> {
  try {
    const data = await response.json();

    if (typeof data.detail === "string") {
      return data.detail;
    }
  } catch {
    // Use the fallback message for non-JSON responses.
  }

  return `Request failed (${response.status}).`;
}


function ManagerPanel() {
  // Login form state.
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  // Authentication state.
  const [manager, setManager] = useState<string | null>(null);
  const [checking, setChecking] = useState(true);
  const [busy, setBusy] = useState(false);

  // User feedback.
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");


  // Restore an existing session when the page loads.
  useEffect(() => {
    const controller = new AbortController();

    async function checkSession() {
      try {
        const response = await fetch("/api/auth/session", {
          credentials: "same-origin",
          cache: "no-store",
          signal: controller.signal,
        });

        if (response.status === 401) {
          return;
        }

        if (!response.ok) {
          throw new Error(await getErrorMessage(response));
        }

        const data: SessionResponse = await response.json();

        if (!controller.signal.aborted && data.authenticated) {
          setManager(data.username);
        }
      } catch {
        if (!controller.signal.aborted) {
          setError("Unable to check the manager session.");
        }
      } finally {
        if (!controller.signal.aborted) {
          setChecking(false);
        }
      }
    }

    checkSession();

    return () => controller.abort();
  }, []);


  // Authenticate the manager.
  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setBusy(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",

        headers: {
          "Content-Type": "application/json",
          "X-Policy-Request": "1",
        },

        credentials: "same-origin",
        cache: "no-store",

        body: JSON.stringify({
          username,
          password,
        }),
      });

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: SessionResponse = await response.json();

      setManager(data.username);
      setUsername("");
      setMessage("Successfully signed in.");

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Login failed."
      );
    } finally {
      setPassword("");
      setBusy(false);
    }
  }


  // Invalidate the server-side session.
  async function handleLogout() {
    setBusy(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch("/api/auth/logout", {
        method: "POST",

        headers: {
          "X-Policy-Request": "1",
        },

        credentials: "same-origin",
        cache: "no-store",
      });

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      setManager(null);
      setMessage("Successfully signed out.");

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Logout failed."
      );
    } finally {
      setBusy(false);
    }
  }


  // Request access to a protected management endpoint.
  async function checkManagementAccess() {
    setBusy(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch("/api/management/status", {
        credentials: "same-origin",
        cache: "no-store",
      });

      if (response.status === 401) {
        setManager(null);
        throw new Error("Session expired. Please sign in again.");
      }

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: ManagementResponse = await response.json();

      if (data.authorized) {
        setMessage(data.message);
      } else {
        setError("Management access denied.");
      }

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to verify management access."
      );
    } finally {
      setBusy(false);
    }
  }


  return (
    <section className="manager-panel">

      <div className="manager-heading">
        <span className="manager-label">
          RESTRICTED ACCESS
        </span>

        <h2>Policy Management</h2>

        <p>
          Authorized manager access only.
        </p>
      </div>


      {checking ? (
        <p className="manager-info">
          Checking session...
        </p>

      ) : manager ? (
        <div className="manager-dashboard">

          <div className="manager-session">
            <span className="manager-online-dot" />

            <div>
              <strong>{manager}</strong>
              <p>Authenticated Policy Manager</p>
            </div>
          </div>

          <button
            type="button"
            className="manager-button"
            onClick={checkManagementAccess}
            disabled={busy}
          >
            Verify Management Access
          </button>

          <PolicyUpload
            onSessionExpired={() => {
              setManager(null);
              setMessage("");
              setError("Session expired. Please sign in again.");
            }}
          />

          <button
            type="button"
            className="manager-logout"
            onClick={handleLogout}
            disabled={busy}
          >
            Sign Out
          </button>

        </div>

      ) : (
        <form
          className="manager-form"
          onSubmit={handleLogin}
        >

          <label htmlFor="manager-username">
            Username
          </label>

          <input
            id="manager-username"
            type="text"
            placeholder="Enter username"
            autoComplete="username"
            maxLength={100}
            value={username}
            onChange={(event) =>
              setUsername(event.target.value)
            }
            disabled={busy}
            required
          />

          <label htmlFor="manager-password">
            Password
          </label>

          <input
            id="manager-password"
            type="password"
            placeholder="Enter password"
            autoComplete="current-password"
            maxLength={256}
            value={password}
            onChange={(event) =>
              setPassword(event.target.value)
            }
            disabled={busy}
            required
          />

          <button
            type="submit"
            className="manager-button"
            disabled={busy}
          >
            {busy ? "Signing In..." : "Sign In"}
          </button>

        </form>
      )}


      {error && (
        <div className="manager-error" role="alert">
          {error}
        </div>
      )}

      {message && (
        <div className="manager-success" role="status">
          {message}
        </div>
      )}

      <p className="manager-footer">
        Enterprise Policy Intelligence
      </p>

    </section>
  );
}

export default ManagerPanel;