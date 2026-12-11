import { useState } from "react";
import "./Published.css";

type Item = {
  id: string;
  title: string;
  active_version_id: string;
  description: string | null;
  version_number: number;
};

type Passage = {
  id: string;
  body: string;
  link: string;
  original: string;
  related: string[];
  location: {
    page?: number;
    heading?: string[];
    order: number;
    table?: number;
    row?: number;
    headers?: string[];
    cells?: string[];
  };
};

export default function Published() {
  const [items, setItems] = useState<Item[]>([]);
  const [current, setCurrent] = useState("");
  const [rows, setRows] = useState<Passage[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState(
    "Load the current reader catalog."
  );

  async function read(item?: Item) {
    setBusy(true);
    setCurrent("");
    setRows([]);
    setMessage("");

    if (!item) setItems([]);

    try {
      const url = item
        ? "/api/sources/" + item.id + "/" + item.active_version_id
        : "/api/policies";

      const response = await fetch(url, {
        cache: "no-store"
      });

      if (response.status === 410)
        throw new Error("Policy withdrawn. Refresh.");

      if (response.status === 409)
        throw new Error("Version replaced. Refresh.");

      if (!response.ok)
        throw new Error("Source unavailable. Refresh the list.");

      const data = await response.json();

      if (item) {
        setRows(data.passages);
        setCurrent(item.id);
      } else {
        setItems(data);
        setMessage(data.length + " published policies");
      }

    } catch (e) {
      setMessage(
        e instanceof Error
          ? e.message
          : "Unable to load policies."
      );

    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="intake published" aria-busy={busy}>
      <div className="library-heading">
        <h2>Published policies</h2>

        <button
          disabled={busy}
          onClick={() => void read()}
        >
          Refresh published
        </button>
      </div>

      <p role="status">{message}</p>

      {items.map(p => (
        <article key={p.id}>
          <strong>
            {p.title} / v{p.version_number}
          </strong>

          {p.description && <p>{p.description}</p>}

          <div>
            <button
              disabled={busy}
              onClick={() => void read(p)}
            >
              Read passages
            </button>
          </div>

          {p.id === current && rows.map(row => {
            const loc = row.location;

            return (
              <section
                id={row.id}
                className="clause"
                key={row.id}
              >
                <small>
                  {loc.heading?.join(" / ") || "Document"}
                  {loc.page && " / page " + loc.page}
                  {" / block " + loc.order}
                  {loc.row &&
                    " / table " + loc.table + ", row " + loc.row}
                </small>

                <p>{row.body}</p>

                {loc.headers?.map((name, index) => (
                  <p key={index}>
                    {name} = {loc.cells?.[index]}
                  </p>
                ))}

                <a
                  href={row.original}
                  target="_blank"
                  rel="noreferrer"
                >
                  Open original
                </a>

                <a
                  href={row.link}
                  target="_blank"
                  rel="noreferrer"
                >
                  Passage JSON
                </a>

                {row.related.map(id => {
                  const n = rows.findIndex(r => r.id === id);

                  return n < 0 ? null : (
                    <a key={id} href={"#" + id}>
                      Related {n + 1}
                    </a>
                  );
                })}
              </section>
            );
          })}
        </article>
      ))}
    </section>
  );
}