import { useEffect, useMemo, useRef, useState } from "react";

const API = import.meta.env.VITE_API_BASE || "";

const iconPaths = {
  shield: (
    <>
      <path d="M12 3l7 3v5c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6l7-3z" />
      <path d="M9.5 12l1.8 1.8 3.4-3.6" />
    </>
  ),
  upload: (
    <>
      <path d="M12 16V4" />
      <path d="M7 9l5-5 5 5" />
      <path d="M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3" />
    </>
  ),
  file: (
    <>
      <path d="M14 3H7a1 1 0 00-1 1v16a1 1 0 001 1h10a1 1 0 001-1V7l-4-4z" />
      <path d="M14 3v4h4" />
    </>
  ),
  check: <path d="M5 12.5l4.5 4.5L19 7" />,
  alert: (
    <>
      <path d="M12 4l9 16H3l9-16z" />
      <path d="M12 10v4" />
      <path d="M12 17h.01" />
    </>
  ),
  spark: (
    <>
      <path d="M12 3l1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3z" />
      <path d="M18 15l.8 2.2L21 18l-2.2.8L18 21l-.8-2.2L15 18l2.2-.8L18 15z" />
    </>
  ),
  copy: (
    <>
      <rect x="9" y="9" width="11" height="11" rx="2" />
      <path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1" />
    </>
  ),
  search: (
    <>
      <circle cx="11" cy="11" r="7" />
      <path d="M20 20l-3.5-3.5" />
    </>
  ),
  close: (
    <>
      <path d="M6 6l12 12" />
      <path d="M18 6L6 18" />
    </>
  ),
  page: (
    <>
      <path d="M14 3H7a1 1 0 00-1 1v16a1 1 0 001 1h10a1 1 0 001-1V7l-4-4z" />
      <path d="M14 3v4h4" />
      <path d="M9 13h6M9 17h4" />
    </>
  ),
  tag: (
    <>
      <path d="M20 13l-7 7-9-9V4h7l9 9z" />
      <path d="M7.5 7.5h.01" />
    </>
  ),
  layers: (
    <>
      <path d="M12 3l9 5-9 5-9-5 9-5z" />
      <path d="M3 13l9 5 9-5" />
      <path d="M3 17l9 5 9-5" />
    </>
  ),
  shieldCheck: (
    <>
      <path d="M12 3l7 3v5c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6l7-3z" />
      <path d="M9 12l2 2 4-4" />
    </>
  ),
  cpu: (
    <>
      <rect x="6" y="6" width="12" height="12" rx="2" />
      <rect x="9" y="9" width="6" height="6" rx="1" />
      <path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" />
    </>
  ),
  lock: (
    <>
      <rect x="4" y="10" width="16" height="11" rx="2" />
      <path d="M8 10V7a4 4 0 018 0v3" />
    </>
  ),
  list: (
    <>
      <path d="M8 6h13M8 12h13M8 18h13" />
      <path d="M3 6h.01M3 12h.01M3 18h.01" />
    </>
  ),
};

function Icon({ name, size = 18, className = "" }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      {iconPaths[name]}
    </svg>
  );
}

function Spinner() {
  return <span className="spinner" aria-hidden="true" />;
}

const IMPORTANT_FACT_PATTERN = /(?:₹\s*[\d,.]+(?:\s*(?:crore|lakh))?|Rs\.?\s*[\d,.]+(?:\s*(?:crore|lakh))?|\b\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}\b|\b\d[\d,]*(?:\.\d+)?\s*(?:%|percent|years?|months?|weeks?|days?|hours?|minutes?|kilomet(?:re|er)s?|metres?|meters?|km|kg|tonnes?|kilowatts?|kilowatt-hours?|hertz|terabytes?|gigabytes?|systems?|units?|vehicles?|batches|copies|operators?|accounts?|mission records|working days|prototypes|instructors|locations|states|sites|line items|interfaces|checks|hours of classroom instruction|hours of practical work|minutes)\b)/gi;

function emphasizeImportantFacts(text) {
  const parts = [];
  let lastIndex = 0;
  for (const match of text.matchAll(IMPORTANT_FACT_PATTERN)) {
    const start = match.index;
    if (start > lastIndex) parts.push(text.slice(lastIndex, start));
    parts.push(
      <strong className="summary-highlight" key={`${start}-${match[0]}`}>
        {match[0]}
      </strong>
    );
    lastIndex = start + match[0].length;
  }
  if (lastIndex < text.length) parts.push(text.slice(lastIndex));
  return parts;
}

function HealthBadge({ state, model }) {
  const labels = {
    checking: "Checking model",
    ready: "Model ready",
    missing: "Model not found",
    offline: "Backend offline",
  };
  return (
    <div className={`health health-${state}`} title={model?.path || "Local model status"}>
      <span className="health-dot" />
      <span className="health-label">{labels[state]}</span>
      {model ? (
        <span className="health-model">
          {model.quantization} · {model.parameters}
        </span>
      ) : null}
    </div>
  );
}

function SummaryContent({ text }) {
  const raw = String(text || "").trim();
  const points = raw
    .split(/\r?\n+|\s+(?=(?:[-*•]|\d+[.)])\s)/)
    .map((line) => line.replace(/^\s*(?:[-*•]|\d+[.)])\s*/, "").trim())
    .filter(Boolean);
  const isList = points.length > 1 || /^\s*(?:[-*•]|\d+[.)])\s/.test(raw);

  return (
    <div className="summary-text">
      {isList ? (
        <ul className="summary-points">
          {points.map((point, index) => <li key={`${index}-${point}`}>{emphasizeImportantFacts(point)}</li>)}
        </ul>
      ) : (
        <p className="summary-paragraph">{emphasizeImportantFacts(raw)}</p>
      )}
    </div>
  );
}

function formatBytes(bytes) {
  if (!bytes) return "0 KB";
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

const TABS = [
  { id: "text", label: "Extracted text", icon: "file" },
  { id: "acronyms", label: "Acronyms", icon: "tag" },
  { id: "summary", label: "Summary", icon: "spark" },
];

export default function App() {
  const [file, setFile] = useState(null);
  const [documentData, setDocumentData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [status, setStatus] = useState(null);
  const [stage, setStage] = useState(null);
  const [activeTab, setActiveTab] = useState("text");
  const [query, setQuery] = useState("");
  const [dragActive, setDragActive] = useState(false);
  const [copied, setCopied] = useState(false);
  const [health, setHealth] = useState(null);
  const [healthState, setHealthState] = useState("checking");
  const fileInputRef = useRef(null);

  useEffect(() => {
    let active = true;
    fetch(`${API}/api/health`)
      .then((response) => response.json())
      .then((payload) => {
        if (!active) return;
        setHealth(payload.model || null);
        setHealthState(payload.model?.weights_present ? "ready" : "missing");
      })
      .catch(() => {
        if (active) setHealthState("offline");
      });
    return () => {
      active = false;
    };
  }, []);

  const filteredAcronyms = useMemo(() => {
    if (!documentData) return [];
    const needle = query.trim().toLowerCase();
    if (!needle) return documentData.acronyms;
    return documentData.acronyms.filter((item) =>
      `${item.acronym} ${item.meaning} ${item.context}`.toLowerCase().includes(needle)
    );
  }, [documentData, query]);

  const resolvedCount = useMemo(
    () => (documentData ? documentData.acronyms.filter((item) => item.status !== "unknown").length : 0),
    [documentData]
  );

  const extraWarnings = useMemo(() => {
    if (!summary) return [];
    const existing = new Set(documentData?.warnings || []);
    return (summary.warnings || []).filter((warning) => !existing.has(warning));
  }, [summary, documentData]);

  function selectFile(next) {
    if (!next) return;
    if (!next.name.toLowerCase().endsWith(".pdf")) {
      setStatus({ tone: "error", message: "Only PDF files are supported." });
      return;
    }
    setFile(next);
    setStatus(null);
  }

  async function upload(event) {
    event.preventDefault();
    if (stage) return;
    if (!file) {
      setStatus({ tone: "error", message: "Choose a PDF first." });
      return;
    }
    setStage("upload");
    setStatus({ tone: "info", message: "Uploading and extracting text from your PDF…" });
    setSummary(null);
    const body = new FormData();
    body.append("file", file);
    try {
      const response = await fetch(`${API}/api/documents`, { method: "POST", body });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(payload.detail || "Upload failed.");
      }
      setDocumentData(payload);
      setActiveTab("text");
      setQuery("");
      setStatus({
        tone: "success",
        message: `Extracted ${payload.page_count} page${payload.page_count === 1 ? "" : "s"} from ${payload.filename}.`,
      });
    } catch (err) {
      setStatus({ tone: "error", message: err.message });
    } finally {
      setStage(null);
    }
  }

  async function summarise() {
    if (stage) return;
    if (!documentData) {
      setStatus({ tone: "error", message: "Upload a PDF first." });
      return;
    }
    setStage("summarise");
    setSummary(null);
    setStatus({
      tone: "info",
      message: "Summarising on this computer. The first run loads the model and can take a few minutes.",
    });
    try {
      const response = await fetch(`${API}/api/documents/${documentData.document_id}/summarize`, {
        method: "POST",
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(payload.detail || "Summarisation failed.");
      }
      setSummary(payload);
      setActiveTab("summary");
      setStatus({ tone: "success", message: "Summary ready and fact-checked against the source." });
    } catch (err) {
      setStatus({ tone: "error", message: err.message });
    } finally {
      setStage(null);
    }
  }

  async function copySummary() {
    if (!summary) return;
    try {
      await navigator.clipboard.writeText(summary.summary);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setStatus({ tone: "error", message: "Could not copy to the clipboard." });
    }
  }

  function onDragOver(event) {
    event.preventDefault();
    setDragActive(true);
  }

  function onDragLeave(event) {
    if (event.currentTarget.contains(event.relatedTarget)) return;
    setDragActive(false);
  }

  function onDrop(event) {
    event.preventDefault();
    setDragActive(false);
    selectFile(event.dataTransfer.files?.[0]);
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            <Icon name="shield" size={24} />
          </div>
          <div>
            <h1>Defence AI Assistant</h1>
            <p>Local document intelligence for defence procurement.</p>
          </div>
        </div>
        <HealthBadge state={healthState} model={health} />
      </header>

      <section className="panel upload-panel">
        <div className="panel-heading">
          <div>
            <h2>Analyse a document</h2>
            <p>Upload a text-based PDF. Acronyms are resolved locally and summaries use a local Qwen model.</p>
          </div>
          <span className="tag tag-outline">
            <Icon name="lock" size={13} /> On-device
          </span>
        </div>

        <form
          className={`dropzone${dragActive ? " is-dragging" : ""}${file ? " has-file" : ""}`}
          onSubmit={upload}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept="application/pdf,.pdf"
            onChange={(event) => selectFile(event.target.files?.[0])}
            hidden
          />

          {file ? (
            <div className="file-chip">
              <span className="file-icon">
                <Icon name="file" size={20} />
              </span>
              <span className="file-meta">
                <strong>{file.name}</strong>
                <small>{formatBytes(file.size)} · PDF document</small>
              </span>
              <button
                type="button"
                className="icon-btn"
                onClick={() => {
                  setFile(null);
                  if (fileInputRef.current) fileInputRef.current.value = "";
                }}
                aria-label="Remove selected file"
              >
                <Icon name="close" size={16} />
              </button>
            </div>
          ) : (
            <div className="dropzone-empty">
              <span className="dropzone-icon">
                <Icon name="upload" size={26} />
              </span>
              <div>
                <strong>Drop your PDF here</strong>
                <p>or browse files from your computer · PDF up to the server limit</p>
              </div>
              <button type="button" className="btn btn-ghost" onClick={() => fileInputRef.current?.click()}>
                Browse files
              </button>
            </div>
          )}

          <div className="dropzone-actions">
            {file ? (
              <button
                type="button"
                className="btn btn-ghost"
                onClick={() => fileInputRef.current?.click()}
              >
                <Icon name="upload" size={16} /> Change file
              </button>
            ) : null}
            <button type="submit" className="btn btn-primary" disabled={!file || Boolean(stage)}>
              {stage === "upload" ? <Spinner /> : <Icon name="page" size={16} />}
              {stage === "upload" ? "Extracting…" : "Extract text"}
            </button>
          </div>
        </form>

        {status ? (
          <div className={`alert alert-${status.tone}`} role="status">
            <span className="alert-icon">
              {status.tone === "info" ? <Spinner /> : <Icon name={status.tone === "success" ? "check" : "alert"} size={17} />}
            </span>
            <span>{status.message}</span>
          </div>
        ) : null}
      </section>

      {documentData ? (
        <>
          <div className="stats">
            <article className="stat">
              <span className="stat-icon"><Icon name="page" size={18} /></span>
              <span className="stat-value">{documentData.page_count}</span>
              <span className="stat-label">Pages</span>
            </article>
            <article className="stat">
              <span className="stat-icon"><Icon name="tag" size={18} /></span>
              <span className="stat-value">{documentData.acronyms.length}</span>
              <span className="stat-label">Acronyms found</span>
            </article>
            <article className="stat">
              <span className="stat-icon"><Icon name="shieldCheck" size={18} /></span>
              <span className="stat-value">{resolvedCount}</span>
              <span className="stat-label">Verified meanings</span>
            </article>
            <article className="stat">
              <span className="stat-icon"><Icon name="cpu" size={18} /></span>
              <span className="stat-value">{documentData.ocr_required ? "OCR" : "Text"}</span>
              <span className="stat-label">Source quality</span>
            </article>
          </div>

          <section className="panel results-panel">
            <div className="tabs" role="tablist" aria-label="Document results">
              {TABS.map((tab) => (
                <button
                  key={tab.id}
                  role="tab"
                  type="button"
                  aria-selected={activeTab === tab.id}
                  className={`tab${activeTab === tab.id ? " is-active" : ""}`}
                  onClick={() => setActiveTab(tab.id)}
                >
                  <Icon name={tab.icon} size={16} />
                  <span>{tab.label}</span>
                  {tab.id === "acronyms" ? (
                    <span className="tab-count">{documentData.acronyms.length}</span>
                  ) : null}
                  {tab.id === "summary" && summary ? (
                    <span className="tab-dot" aria-hidden="true" />
                  ) : null}
                </button>
              ))}
            </div>

            {activeTab === "text" ? (
              <div className="tab-panel">
                <div className="panel-heading compact">
                  <div>
                    <h3>Extracted text</h3>
                    <p>{documentData.full_text ? `${documentData.full_text.length.toLocaleString()} characters recovered` : "No text available."}</p>
                  </div>
                </div>
                <pre className="document-text">
                  {documentData.full_text || "No text extracted from this document."}
                </pre>
              </div>
            ) : null}

            {activeTab === "acronyms" ? (
              <div className="tab-panel">
                <div className="panel-heading compact">
                  <div>
                    <h3>Acronym resolution</h3>
                    <p>Meanings are grounded in the document or the fixed DAP 2020 lexicon. Unsupported terms stay marked as unverified.</p>
                  </div>
                  <span className="tag tag-outline">{resolvedCount} resolved</span>
                </div>

                {documentData.acronyms.length === 0 ? (
                  <div className="empty-state">
                    <span className="empty-icon"><Icon name="tag" size={22} /></span>
                    <strong>No lexicon acronyms found</strong>
                    <p>This document did not contain acronyms from the supported lexicon.</p>
                  </div>
                ) : (
                  <>
                    <div className="toolbar">
                      <label className="search">
                        <Icon name="search" size={16} />
                        <input
                          type="search"
                          placeholder="Filter by acronym, meaning, or context…"
                          value={query}
                          onChange={(event) => setQuery(event.target.value)}
                        />
                      </label>
                      <span className="result-count">
                        {filteredAcronyms.length} of {documentData.acronyms.length}
                      </span>
                    </div>
                    <div className="table-wrap">
                      <table>
                        <thead>
                          <tr>
                            <th>Acronym</th>
                            <th>Meaning</th>
                            <th>Page</th>
                            <th>Source</th>
                            <th>Context</th>
                          </tr>
                        </thead>
                        <tbody>
                          {filteredAcronyms.map((item, index) => {
                            const unverified = item.status === "unknown";
                            const isDocument = item.source === "Uploaded document";
                            return (
                              <tr key={`${item.key}-${item.page}-${index}`}>
                                <td><span className="acronym-pill">{item.acronym}</span></td>
                                <td className={unverified ? "meaning unverified" : "meaning"}>{item.meaning}</td>
                                <td>{item.page ? <span className="page-chip">p.{item.page}</span> : <span className="muted">—</span>}</td>
                                <td>
                                  <span className={`badge ${unverified ? "badge-warn" : isDocument ? "badge-doc" : "badge-ok"}`}>
                                    {unverified ? "Unverified" : item.source || "Lexicon"}
                                  </span>
                                </td>
                                <td className="context-cell">{item.context || item.reason}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                      {filteredAcronyms.length === 0 ? (
                        <div className="empty-state tight">
                          <strong>No matches</strong>
                          <p>Try a different search term.</p>
                        </div>
                      ) : null}
                    </div>
                  </>
                )}
              </div>
            ) : null}

            {activeTab === "summary" ? (
              <div className="tab-panel">
                <div className="panel-heading compact">
                  <div>
                    <h3>Factual summary</h3>
                    <p>Generated locally, then verified sentence by sentence against the source text.</p>
                  </div>
                  <div className="heading-actions">
                    {summary ? (
                      <button type="button" className="btn btn-ghost btn-sm" onClick={copySummary}>
                        <Icon name={copied ? "check" : "copy"} size={15} />
                        {copied ? "Copied" : "Copy"}
                      </button>
                    ) : null}
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={summarise}
                      disabled={Boolean(stage)}
                    >
                      {stage === "summarise" ? <Spinner /> : <Icon name="spark" size={16} />}
                      {stage === "summarise" ? "Summarising…" : summary ? "Regenerate" : "Generate summary"}
                    </button>
                  </div>
                </div>

                {stage === "summarise" ? (
                  <div className="summary-skeleton" aria-hidden="true">
                    <span /><span /><span /><span />
                  </div>
                ) : summary ? (
                  <>
                    <div className="verification-bar">
                      <span className="verify-chip verify-ok">
                        <Icon name="check" size={14} /> {summary.verification.supported_count} supported
                      </span>
                      <span className="verify-chip verify-warn">
                        <Icon name="alert" size={14} /> {summary.verification.unsupported_count} removed
                      </span>
                      <span className="verify-chip">
                        <Icon name="layers" size={14} /> {summary.chunk_count} chunk{summary.chunk_count === 1 ? "" : "s"}
                      </span>
                    </div>

                    <SummaryContent text={summary.summary} />

                    {summary.verification.unsupported.length > 0 ? (
                      <div className="callout callout-danger">
                        <div className="callout-title">
                          <Icon name="alert" size={17} /> Removed after the factual check
                        </div>
                        <ul>
                          {summary.verification.unsupported.map((item) => (
                            <li key={item.sentence}>
                              <span>{item.sentence}</span>
                              <small>{item.reason}</small>
                            </li>
                          ))}
                        </ul>
                      </div>
                    ) : null}

                    {extraWarnings.length > 0 ? (
                      <div className="callout callout-warning">
                        <div className="callout-title">
                          <Icon name="alert" size={17} /> Model notes
                        </div>
                        <ul>
                          {extraWarnings.map((warning) => (
                            <li key={warning}>{warning}</li>
                          ))}
                        </ul>
                      </div>
                    ) : null}
                  </>
                ) : (
                  <div className="empty-state">
                    <span className="empty-icon"><Icon name="spark" size={22} /></span>
                    <strong>No summary yet</strong>
                    <p>Generate a summary to see a verified, source-grounded overview of this document.</p>
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={summarise}
                      disabled={Boolean(stage)}
                    >
                      <Icon name="spark" size={16} /> Generate summary
                    </button>
                  </div>
                )}
              </div>
            ) : null}
          </section>
        </>
      ) : (
        <div className="feature-grid">
          <article className="feature">
            <span className="feature-icon"><Icon name="lock" size={20} /></span>
            <h3>Fully on-device</h3>
            <p>Extraction and inference stay on this machine. No cloud AI, no paid APIs.</p>
          </article>
          <article className="feature">
            <span className="feature-icon"><Icon name="tag" size={20} /></span>
            <h3>Grounded acronyms</h3>
            <p>Meanings come from the document or a fixed DAP 2020 lexicon — never guessed.</p>
          </article>
          <article className="feature">
            <span className="feature-icon"><Icon name="shieldCheck" size={20} /></span>
            <h3>Checked summaries</h3>
            <p>Every sentence is verified against the source; unsupported claims are removed.</p>
          </article>
        </div>
      )}

      <footer className="footer">
        <span>Local prototype · No document leaves your computer</span>
        <span className="footer-model">{health?.model_name ? `${health.model_name} · ${health.runtime}` : "Qwen2.5 · llama.cpp · CPU"}</span>
      </footer>
    </div>
  );
}
