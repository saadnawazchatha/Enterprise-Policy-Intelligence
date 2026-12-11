import { useState } from "react";
import type { FormEvent } from "react";
import "./PolicyUpload.css";

type Version = {
  id: string;
  version_number: number;
  state: string;
  original_filename: string;
};

type Policy = {
  id: string;
  title: string;
  description: string | null;
  active_version_id: string | null;
  versions: Version[];
};

type Reading = {
  version_id: string;
  job_id: string;
  state: string;
  blocks: number;
  issues: string[];
};

type Props = {
  onSessionExpired: () => void;
};

const base = "/api/management/";
const library = base + "library/";
const uploads = base + "policies";
const extracts = base + "extractions";

export default function PolicyUpload({ onSessionExpired }: Props) {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [readings, setReadings] = useState<Reading[]>([]);
  const [removed, setRemoved] = useState<string[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [preview, setPreview] = useState({
    id: "",
    text: ""
  });

  async function request(url: string, body?: FormData | string) {
    const headers = new Headers();

    if (body) headers.set("X-Policy-Request", "1");

    if (typeof body === "string") {
      headers.set("Content-Type", "application/json");
    }

    const res = await fetch(url, {
      method: body ? "POST" : "GET",
      body,
      headers,
      credentials: "same-origin",
      cache: "no-store",
    });

    if (res.status === 401) {
      onSessionExpired();
      throw new Error("Session expired.");
    }

    const data = await res.json();

    if (!res.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Check the fields. HTTP " + res.status
      );
    }

    return data;
  }

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setNotice("");
    setError("");

    try {
      await action();

    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Request failed."
      );

    } finally {
      setBusy(false);
    }
  }

  async function refresh() {
    const [items, jobs, gone] = await Promise.all([
      request(uploads),
      request(extracts),
      request(library + "withdrawing"),
    ]);

    setPolicies(items);
    setReadings(jobs);
    setRemoved(gone);
    setLoaded(true);
    setPreview({ id: "", text: "" });
  }

  function submit(
    event: FormEvent<HTMLFormElement>,
    url: string
  ) {
    event.preventDefault();

    const form = event.currentTarget;
    const fields = new FormData(form);
    const details = url.endsWith("/details");

    const body = details
      ? JSON.stringify(Object.fromEntries(fields))
      : fields;

    void run(async () => {
      const result = await request(url, body);

      setNotice(
        result.message +
        (result.job ? " Job " + result.job.id : "")
      );

      if (!details) form.reset();

      await refresh();
    });
  }

  function withdraw(p: Policy) {
    const warning =
      "Permanently withdraw " + p.title +
      " and every version? Type the policy ID to confirm.\n" +
      p.id;

    const confirm = window.prompt(warning);

    if (confirm === null) return;

    void run(async () => {
      if (confirm.trim() !== p.id) {
        throw new Error("Policy ID did not match.");
      }

      const body = JSON.stringify({
        confirm: p.id,
        expected: p.active_version_id
      });

      const result = await request(
        library + p.id + "/withdraw",
        body
      );

      setNotice(result.message);

      await refresh();
    });
  }

  function inspect(id: string) {
    void run(async () => {
      const data = await request(extracts + "/" + id);

      setPreview({
        id,
        text: JSON.stringify(data, null, 2)
      });
    });
  }

  return (
    <section className="intake" aria-busy={busy}>
      <h3>Upload a new policy</h3>

      <p>
        For a revised document, use Replace inside its existing policy.
      </p>

      <form
        className="manager-form"
        onSubmit={e => submit(e, uploads)}
      >
        <label>
          Policy title
          <input name="title" maxLength={255} required />
        </label>

        <label>
          Description
          <textarea name="description" maxLength={5000} />
        </label>

        <label>
          Document
          <input type="file" name="file" required />
        </label>

        <button
          className="manager-button"
          disabled={busy}
        >
          Upload policy
        </button>
      </form>

      {notice && <p role="status">{notice}</p>}

      {error && (
        <p role="alert" className="manager-error">
          {error}
        </p>
      )}

      <div className="library-heading">
        <h3>
          Manage policies {loaded && "(" + policies.length + ")"}
        </h3>

        <button
          disabled={busy}
          onClick={() => void run(refresh)}
        >
          Refresh library
        </button>
      </div>

      {!loaded && <p>Refresh to load policies and jobs.</p>}

      {policies.map(p => {
        const url = library + p.id;

        const active = p.versions.find(
          v => v.id === p.active_version_id
        );

        if (removed.includes(p.id)) {
          return (
            <p key={p.id}>
              {p.title} / withdrawn, cleanup pending
            </p>
          );
        }

        return (
          <article key={p.id}>
            <strong>{p.title}</strong>

            <p>
              {active
                ? "Active v" + active.version_number
                : "No active version"}
            </p>

            <p>
              Policy ID <code>{p.id}</code>
            </p>

            <details>
              <summary>Edit details</summary>

              <form
                className="manager-form"
                key={JSON.stringify([p.title, p.description])}
                onSubmit={e => submit(e, url + "/details")}
              >
                <label>
                  Title
                  <input
                    name="title"
                    defaultValue={p.title}
                    required
                    maxLength={255}
                  />
                </label>

                <label>
                  Description
                  <textarea
                    name="description"
                    defaultValue={p.description || ""}
                    maxLength={5000}
                  />
                </label>

                <button disabled={busy}>
                  Save details
                </button>
              </form>
            </details>

            {active && (
              <details>
                <summary>Replace document</summary>

                <form
                  className="manager-form"
                  onSubmit={e => submit(e, url + "/replace")}
                >
                  <input
                    type="hidden"
                    name="expected"
                    value={active.id}
                  />

                  <label>
                    Revised file
                    <input
                      name="file"
                      type="file"
                      required
                    />
                  </label>

                  <button disabled={busy}>
                    Queue replacement
                  </button>
                </form>
              </details>
            )}

            {p.versions.map(v => {
              const r = readings.find(
                item => item.version_id === v.id
              );

              return (
                <details key={v.id}>
                  <summary>
                    v{v.version_number} / {v.state} / {r?.state}
                  </summary>

                  <p>
                    {v.original_filename} / {r?.blocks ?? 0} blocks
                  </p>

                  <p>Version {v.id}</p>
                  <p>Job {r?.job_id}</p>

                  {r?.issues.map((issue, i) => (
                    <p key={i}>{issue}</p>
                  ))}

                  {r && ["extracted", "review"].includes(r.state) && (
                    <button
                      disabled={busy}
                      onClick={() => inspect(v.id)}
                    >
                      View extraction
                    </button>
                  )}

                  {preview.id === v.id && (
                    <pre tabIndex={0}>{preview.text}</pre>
                  )}
                </details>
              );
            })}

            <button
              className="withdraw"
              disabled={busy}
              onClick={() => withdraw(p)}
            >
              Withdraw policy
            </button>
          </article>
        );
      })}
    </section>
  );
}