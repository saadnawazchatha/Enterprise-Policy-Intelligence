import { useState } from "react";
import type { FormEvent } from "react";
import "./PolicyUpload.css";

const library = "/api/management/extractions";
const uploads = "/api/management/policies";

type Entry = {
  version_id: string;
  job_id: string;
  title: string;
  filename: string;
  state: string;
  blocks: number;
  issues: string[];
};

type Props = { onSessionExpired: () => void };

export default function PolicyUpload({ onSessionExpired }: Props) {
  const [items, setItems] = useState<Entry[]>([]);
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [preview, setPreview] = useState({ id: "", text: "" });

  async function request(url: string, options: RequestInit = {}) {
    const response = await fetch(url, {
      cache: "no-store",
      credentials: "same-origin",
      ...options,
    });

    if (response.status === 401) {
      onSessionExpired();
      throw new Error("Session expired.");
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Request failed.");
    }

    return data;
  }

  async function run(action: () => Promise<void>) {
    setError("");
    setNotice("");
    setBusy(true);

    try {
      await action();
    } catch (problem) {
      setError(
        problem instanceof Error ? problem.message : "Try again."
      );
    } finally {
      setBusy(false);
    }
  }

  async function refresh() {
    const rows: Entry[] = await request(library);

    setItems(rows);
    setLoaded(true);
    setPreview({ id: "", text: "" });
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const form = event.currentTarget;
    const body = new FormData(form);

    void run(async () => {
      const response = await request(uploads, {
        method: "POST",
        body,
        headers: { "X-Policy-Request": "1" },
      });

      setNotice(response.message + " Job " + response.job.id);
      form.reset();

      await refresh();
    });
  }

  function inspect(id: string) {
    void run(async () => {
      const data = await request(library + "/" + id);

      setPreview({
        id,
        text: JSON.stringify(data, null, 2),
      });
    });
  }

  return (
    <section className="intake" aria-busy={busy}>
      <h3>Upload a policy</h3>

      <form onSubmit={submit} className="manager-form">
        <label htmlFor="policy-title">Policy title</label>

        <input
          id="policy-title"
          name="title"
          maxLength={255}
          required
          disabled={busy}
        />

        <label htmlFor="policy-description">
          Description (optional)
        </label>

        <textarea
          id="policy-description"
          name="description"
          rows={2}
          maxLength={5000}
          disabled={busy}
        />

        <label htmlFor="policy-file">
          PDF, Word, PNG or JPEG
        </label>

        <input
          type="file"
          id="policy-file"
          name="file"
          required
          accept=".pdf,.docx,.jpg,.jpeg,.png"
          disabled={busy}
        />

        <button
          className="manager-button"
          type="submit"
          disabled={busy}
        >
          Upload policy
        </button>
      </form>

      {notice && (
        <p className="manager-success" role="status">
          {notice}
        </p>
      )}

      {error && (
        <p className="manager-error" role="alert">
          {error}
        </p>
      )}

      <div className="library-heading">
        <h3>Uploads {loaded && "(" + items.length + ")"}</h3>

        <button
          type="button"
          disabled={busy}
          onClick={() => void run(refresh)}
        >
          Refresh library
        </button>
      </div>

      {!loaded && <p>Refresh to load earlier uploads.</p>}

      {loaded && !items.length && <p>No uploads yet.</p>}

      {items.map(item => (
        <article key={item.version_id}>
          <strong>{item.title}</strong>

          <p>{item.filename}</p>

          <p>
            <b data-state={item.state}>{item.state}</b>
            {" / "}{item.blocks} blocks
          </p>

          <details>
            <summary>Identifiers</summary>

            <p>Version {item.version_id}</p>
            <p>Job {item.job_id}</p>
          </details>

          {item.issues.map((issue, index) => (
            <p key={index} className="manager-error">
              {issue}
            </p>
          ))}

          {["extracted", "review"].includes(item.state) && (
            <button
              type="button"
              disabled={busy}
              onClick={() => inspect(item.version_id)}
            >
              View evidence
            </button>
          )}

          {preview.id === item.version_id && (
            <pre tabIndex={0}>{preview.text}</pre>
          )}
        </article>
      ))}
    </section>
  );
}