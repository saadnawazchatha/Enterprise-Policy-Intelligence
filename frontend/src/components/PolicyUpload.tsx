import { useState } from "react";
import type { FormEvent } from "react";

import "./PolicyUpload.css";


// Processing job returned by the backend.
interface ProcessingJob {
  id: string;
  policy_id: string;
  version_id: string;

  state: string;
  version_state: string;

  attempts: number;
  error_message: string | null;

  created_at: number;
  updated_at: number;
}


// Successful policy upload response.
interface UploadResponse {
  message: string;
  duplicate: boolean;
  job: ProcessingJob;
}


interface PolicyUploadProps {
  onSessionExpired: () => void;
}


// Extract an error message from the backend.
async function getErrorMessage(
  response: Response
): Promise<string> {
  try {
    const data = await response.json();

    if (typeof data.detail === "string") {
      return data.detail;
    }
  } catch {
    // Fall back to the HTTP status code.
  }

  return `Request failed (${response.status}).`;
}


function PolicyUpload({
  onSessionExpired,
}: PolicyUploadProps) {

  // Policy metadata and selected document.
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);

  // Upload and job-tracking state.
  const [busy, setBusy] = useState(false);
  const [job, setJob] = useState<ProcessingJob | null>(null);
  const [duplicate, setDuplicate] = useState(false);

  // User feedback.
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");


  // Submit a new policy document.
  async function handleUpload(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setError("");
    setMessage("");

    if (!title.trim()) {
      setError("Please enter a policy title.");
      return;
    }

    if (!file) {
      setError("Please select a policy document.");
      return;
    }

    setBusy(true);
    setJob(null);
    setDuplicate(false);

    try {
      // Build the multipart upload request.
      const formData = new FormData();

      formData.append("title", title.trim());
      formData.append("description", description.trim());
      formData.append("file", file);

      const response = await fetch(
        "/api/management/policies",
        {
          method: "POST",

          headers: {
            "X-Policy-Request": "1",
          },

          credentials: "same-origin",
          cache: "no-store",
          body: formData,
        }
      );

      if (response.status === 401) {
        onSessionExpired();
        return;
      }

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: UploadResponse = await response.json();

      setJob(data.job);
      setDuplicate(data.duplicate);
      setMessage(data.message);

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Policy upload failed."
      );

    } finally {
      setBusy(false);
    }
  }


  // Retrieve the current processing job status.
  async function refreshJobStatus() {
    if (!job) {
      return;
    }

    setBusy(true);
    setError("");

    try {
      const response = await fetch(
        `/api/management/policies/jobs/${job.id}`,
        {
          credentials: "same-origin",
          cache: "no-store",
        }
      );

      if (response.status === 401) {
        onSessionExpired();
        return;
      }

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: ProcessingJob = await response.json();

      setJob(data);

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to retrieve processing job."
      );

    } finally {
      setBusy(false);
    }
  }


  return (
    <section className="policy-upload">

      <div className="policy-upload-heading">
        <span className="policy-upload-label">
          DOCUMENT INTAKE
        </span>

        <h3>Upload Policy</h3>

        <p>
          Submit a policy document for processing.
        </p>
      </div>


      <form
        className="manager-form policy-upload-form"
        onSubmit={handleUpload}
      >

        <label htmlFor="policy-title">
          Policy Title
        </label>

        <input
          id="policy-title"
          type="text"
          placeholder="Employee Leave Policy"
          maxLength={255}
          value={title}
          onChange={(event) =>
            setTitle(event.target.value)
          }
          disabled={busy}
          required
        />


        <label htmlFor="policy-description">
          Description (optional)
        </label>

        <textarea
          id="policy-description"
          placeholder="Enter a brief policy description"
          rows={3}
          maxLength={5000}
          value={description}
          onChange={(event) =>
            setDescription(event.target.value)
          }
          disabled={busy}
        />


        <label htmlFor="policy-file">
          Policy Document
        </label>

        <input
          id="policy-file"
          type="file"
          accept=".pdf,.docx,.png,.jpg,.jpeg"
          onChange={(event) =>
            setFile(event.target.files?.[0] ?? null)
          }
          disabled={busy}
          required
        />

        <p className="policy-file-hint">
          Supported formats: PDF, DOCX, PNG and JPEG.
        </p>

        {file && (
          <div className="policy-selected-file">
            <strong>{file.name}</strong>

            <span>
              {(file.size / 1024).toFixed(2)} KB
            </span>
          </div>
        )}

        <button
          type="submit"
          className="manager-button"
          disabled={busy}
        >
          {busy ? "Please wait..." : "Upload Policy"}
        </button>

      </form>


      {error && (
        <div className="manager-error" role="alert">
          {error}
        </div>
      )}

      {message && (
        <div
          className={
            duplicate
              ? "policy-duplicate"
              : "manager-success"
          }
          role="status"
        >
          {message}
        </div>
      )}


      {job && (
        <div className="policy-job-card">

          <div className="policy-job-heading">
            <strong>Processing Job</strong>

            <span
              className={`policy-job-status ${job.state}`}
            >
              {job.state.toUpperCase()}
            </span>
          </div>

          <div className="policy-job-field">
            <span>Job ID</span>
            <code>{job.id}</code>
          </div>

          <div className="policy-job-field">
            <span>Policy ID</span>
            <code>{job.policy_id}</code>
          </div>

          <div className="policy-job-field">
            <span>Version ID</span>
            <code>{job.version_id}</code>
          </div>

          <div className="policy-job-field">
            <span>Document state</span>
            <strong>{job.version_state.toUpperCase()}</strong>
          </div>

          <div className="policy-job-field">
            <span>Processing attempts</span>
            <strong>{job.attempts}</strong>
          </div>

          {job.error_message && (
            <div className="manager-error">
              {job.error_message}
            </div>
          )}

          <button
            type="button"
            className="policy-refresh-button"
            onClick={refreshJobStatus}
            disabled={busy}
          >
            Refresh Job Status
          </button>

        </div>
      )}

    </section>
  );
}

export default PolicyUpload;