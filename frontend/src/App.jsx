

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Inbox, Search, RefreshCw, Mail, Clock, CheckCircle,
  AlertCircle, ChevronRight, Sparkles, Send, X,
  FileText, ShieldCheck, Activity, CircleDot, Menu, Trash2
} from "lucide-react";
import "./App.css";


const API = "http://127.0.0.1:8000";

const filters = [
  { id: "all", label: "All emails", icon: Inbox },
  { id: "unprocessed", label: "Unprocessed", icon: Mail },
  { id: "pending_review", label: "Pending approval", icon: Clock },
  { id: "approved", label: "Approved", icon: CheckCircle },
  { id: "rejected", label: "Rejected", icon: AlertCircle },
];

function statusLabel(status) {
  return (status || "unprocessed").replaceAll("_", " ");
}

function pretty(value) {
  if (!value) return "—";
  return value.replaceAll("_", " ");
}

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

async function responseData(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || data.message || "Something went wrong.");
  }
  return data;
}

function App() {
  const [emails, setEmails] = useState([]);
  const [selected, setSelected] = useState(null);
  const [activeFilter, setActiveFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [busyAction, setBusyAction] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [apiOnline, setApiOnline] = useState(false);

  const fetchEmails = useCallback(async (showLoader = true) => {
    try {
      if (showLoader) setLoading(true);
      setError("");

      const response = await fetch(`${API}/emails`);
      const data = await responseData(response);
      const list = Array.isArray(data) ? data : data.emails || [];

      setEmails(list);
      setSelected(current => {
        if (!current) return list[0] || null;
        return list.find(email => email.id === current.id) || list[0] || null;
      });
      setApiOnline(true);
    } catch (err) {
      setError(err.message);
      setApiOnline(false);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchEmails();
  }, [fetchEmails]);

  async function syncGmail() {
  try {
    setBusyAction("sync");
    setError("");
    setNotice("");

    const response = await fetch(`${API}/gmail/sync`, {
      method: "POST",
    });

    const data = await responseData(response);

    setNotice(
      `Gmail synced: ${data.imported} imported, ${data.skipped_duplicates} duplicates skipped.`
    );

    await fetchEmails(false);
  } catch (err) {
    setError(err.message);
  } finally {
    setBusyAction("");
  }
}

  const counts = useMemo(() => ({
    all: emails.length,
    unprocessed: emails.filter(e => e.status === "unprocessed").length,
    pending_review: emails.filter(e => e.status === "pending_review").length,
    approved: emails.filter(e => e.status === "approved").length,
    rejected: emails.filter(e => e.status === "rejected").length,
    processed: emails.filter(e => Boolean(e.category)).length,
  }), [emails]);

  const visibleEmails = useMemo(() => {
    const term = search.trim().toLowerCase();

    return emails.filter(email => {
      const matchesFilter =
        activeFilter === "all" ||
        (activeFilter === "unprocessed"
          ? !email.category && email.status !== "ignored"
          : email.status === activeFilter);

      const matchesSearch = !term || [
        email.sender,
        email.recipient,
        email.subject,
        email.body,
        email.category,
        email.status,
      ].some(value => String(value || "").toLowerCase().includes(term));

      return matchesFilter && matchesSearch;
    });
  }, [emails, activeFilter, search]);

  async function processEmail(id) {
    try {
      setBusyAction("process");
      setError("");
      setNotice("");

      const response = await fetch(`${API}/emails/${id}/process`, {
        method: "POST",
      });
      await responseData(response);

      setNotice("Email processed successfully.");
      await fetchEmails(false);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyAction("");
    }
  }

  async function deleteEmail(id) {
  if (!window.confirm("Permanently delete this email?")) return;

  try {
    setBusyAction("delete");
    setError("");
    setNotice("");

    const response = await fetch(`${API}/emails/${id}`, {
      method: "DELETE",
    });

    await responseData(response);

    setNotice("Email deleted successfully.");
    await fetchEmails(false);

    setSelected(current => current?.id === id ? null : current);
  } catch (err) {
    setError(err.message);
  } finally {
    setBusyAction("");
  }
}

  async function reviewEmail(decision) {
    if (!selected) return;

    try {
      setBusyAction(decision);
      setError("");
      setNotice("");

      const response = await fetch(`${API}/emails/${selected.id}/review`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision }),
      });

      await responseData(response);
      setNotice(`Email ${decision}d successfully.`);
      await fetchEmails(false);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyAction("");
    }
  }

  function selectFilter(filter) {
    setActiveFilter(filter);
    setNotice("");
    setError("");
  }

  const selectedIsVisible = selected && visibleEmails.some(e => e.id === selected.id);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Mail size={21} /></div>
          <div className="brand-copy">
            <h2>Relay</h2>
            <span>SUPPORT OPERATIONS</span>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>
        <nav className="navigation">
          {filters.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-item ${activeFilter === id ? "active" : ""}`}
              onClick={() => selectFilter(id)}
            >
              <Icon size={18} />
              <span>{label}</span>
              <span className="nav-count">{counts[id]}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <div className="sidebar-note-icon"><Sparkles size={16} /></div>
            <div>
              <strong>AI workflow</strong>
              <span>Human approval enabled</span>
            </div>
          </div>
          <div className="system-status">
            <span className={`status-dot ${apiOnline ? "" : "offline"}`} />
            <div>
              <span>Backend connection</span>
              <strong>{apiOnline ? "Connected" : "Disconnected"}</strong>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
  <div>
    <div className="breadcrumb">
      Workspace <ChevronRight size={13} /> Inbox
    </div>
    <h1>{filters.find(f => f.id === activeFilter)?.label || "Inbox"}</h1>
    <p>Review customer conversations and AI-generated responses.</p>
  </div>

  <div className="topbar-actions">
    <button
      className="refresh-btn"
      onClick={syncGmail}
      disabled={Boolean(busyAction) || loading}
    >
      <Mail size={16} />
      {busyAction === "sync" ? "Syncing Gmail..." : "Sync Gmail"}
    </button>

    <button
      className="refresh-btn"
      onClick={() => fetchEmails()}
      disabled={loading || Boolean(busyAction)}
    >
      <RefreshCw size={16} className={loading ? "spin" : ""} />
      Refresh inbox
    </button>
  </div>
</header>

        <section className="stats">
          <button className="stat-card" onClick={() => selectFilter("all")}>
            <div className="stat-top"><span>Total conversations</span><div className="stat-icon blue"><Inbox size={18} /></div></div>
            <strong>{counts.all}</strong>
            <small>All emails in your workspace</small>
          </button>
          <button className="stat-card" onClick={() => selectFilter("pending_review")}>
            <div className="stat-top"><span>Awaiting approval</span><div className="stat-icon amber"><Clock size={18} /></div></div>
            <strong>{counts.pending_review}</strong>
            <small>Require human review</small>
          </button>
          <button className="stat-card" onClick={() => selectFilter("approved")}>
            <div className="stat-top"><span>Approved</span><div className="stat-icon green"><ShieldCheck size={18} /></div></div>
            <strong>{counts.approved}</strong>
            <small>Approved responses</small>
          </button>
          <button className="stat-card" onClick={() => selectFilter("unprocessed")}>
            <div className="stat-top"><span>Not processed</span><div className="stat-icon violet"><Sparkles size={18} /></div></div>
            <strong>{counts.unprocessed}</strong>
            <small>Waiting for AI processing</small>
          </button>
        </section>

        {error && (
          <div className="alert error-alert">
            <AlertCircle size={17} />
            <span>{error}</span>
            <button onClick={() => setError("")} aria-label="Dismiss error"><X size={16} /></button>
          </div>
        )}
        {notice && (
          <div className="alert success-alert">
            <CheckCircle size={17} />
            <span>{notice}</span>
            <button onClick={() => setNotice("")} aria-label="Dismiss message"><X size={16} /></button>
          </div>
        )}

        <section className="content-grid">
          <div className="email-panel">
            <div className="panel-heading">
              <div>
                <h3>Conversations</h3>
                <span>{visibleEmails.length} results</span>
              </div>
              <span className="panel-live"><CircleDot size={11} /> Live inbox</span>
            </div>

            <div className="search-wrap">
              <Search size={17} />
              <input
                type="search"
                placeholder="Search sender, subject or message..."
                value={search}
                onChange={e => setSearch(e.target.value)}
              />
              {search && (
                <button className="clear-search" onClick={() => setSearch("")} aria-label="Clear search">
                  <X size={15} />
                </button>
              )}
            </div>

            <div className="email-list">
              {loading ? (
                <div className="list-empty"><RefreshCw className="spin" size={22} /><span>Loading conversations...</span></div>
              ) : visibleEmails.length === 0 ? (
                <div className="list-empty">
                  <Mail size={25} />
                  <strong>No conversations found</strong>
                  <span>Try another filter or search term.</span>
                  {(search || activeFilter !== "all") && (
                    <button className="text-button" onClick={() => { setSearch(""); selectFilter("all"); }}>
                      Clear filters
                    </button>
                  )}
                </div>
              ) : (
                visibleEmails.map(email => (
                  <button
                    key={email.id}
                    className={`email-row ${selected?.id === email.id ? "selected" : ""}`}
                    onClick={() => { setSelected(email); setError(""); setNotice(""); }}
                  >
                    <div className="email-avatar">
                      {(email.sender || "?").charAt(0).toUpperCase()}
                    </div>
                    <div className="email-summary">
                      <div className="email-row-top">
                        <strong>{email.sender || "Unknown sender"}</strong>
                        <time>{formatDate(email.received_at)}</time>
                      </div>
                      <span className="email-subject">{email.subject || "(No subject)"}</span>
                      <div className="email-row-bottom">
                        <span className="category-label">{pretty(email.category || "unprocessed")}</span>
                        <span className={`mini-status ${email.status || "unprocessed"}`}>{statusLabel(email.status)}</span>
                      </div>
                    </div>
                    <ChevronRight className="row-chevron" size={16} />
                  </button>
                ))
              )}
            </div>
            <div className="list-footer">
              Showing {visibleEmails.length} of {emails.length} conversations
            </div>
          </div>

          <div className="detail-panel">
            {!selectedIsVisible ? (
              <div className="empty-detail">
                <div className="empty-icon"><Mail size={27} /></div>
                <h3>Select a conversation</h3>
                <p>Choose an email from the inbox to inspect its content and AI analysis.</p>
              </div>
            ) : (
              <>
                <div className="detail-header">
                  <div className="detail-heading-main">
                    <span className="eyebrow">CONVERSATION DETAILS</span>
                    <h2>{selected.subject || "(No subject)"}</h2>
                    <div className="sender-line">
                      <div className="small-avatar">{(selected.sender || "?").charAt(0).toUpperCase()}</div>
                      <div>
                        <strong>{selected.sender}</strong>
                        <span>To {selected.recipient || "Support team"}</span>
                      </div>
                    </div>
                  </div>
                 <div className="detail-header-actions">
  <span className={`status-pill ${selected.status || "unprocessed"}`}>
    {statusLabel(selected.status)}
  </span>

  <button
    className="delete-btn"
    onClick={() => deleteEmail(selected.id)}
    disabled={Boolean(busyAction)}
    title="Delete email"
  >
    <Trash2 size={15} />
    {busyAction === "delete" ? "Deleting..." : "Delete"}
  </button>
</div>
                </div>

                <div className="detail-section">
                  <div className="section-heading"><Mail size={16} /><h4>Original message</h4></div>
                  <div className="original-message">{selected.body}</div>
                  <div className="message-meta">
                    <span><Clock size={13} /> {formatDate(selected.received_at) || "Date unavailable"}</span>
                  </div>
                </div>

                <div className="detail-section">
                  <div className="section-heading"><Activity size={16} /><h4>AI analysis</h4></div>
                  <div className="classification-grid">
                    <div className="analysis-tile">
                      <span>Category</span>
                      <strong>{pretty(selected.category) || "Not classified"}</strong>
                    </div>
                    <div className="analysis-tile">
                      <span>Priority</span>
                      <strong>{pretty(selected.priority)}</strong>
                    </div>
                    <div className="analysis-tile">
                      <span>Sentiment</span>
                      <strong>{pretty(selected.sentiment)}</strong>
                    </div>
                    <div className="analysis-tile">
                      <span>Proofreading attempts</span>
                      <strong>{selected.trials ?? 0}</strong>
                    </div>
                  </div>
                  {selected.sendable !== null && selected.sendable !== undefined && (
                    <div className={`proof-status ${selected.sendable ? "proof-good" : "proof-review"}`}>
                      {selected.sendable ? <CheckCircle size={15} /> : <AlertCircle size={15} />}
                      {selected.sendable ? "AI proofreader approved the draft" : "AI proofreader did not approve the draft"}
                    </div>
                  )}
                  {selected.proofreader_feedback && (
                    <div className="feedback-box">
                      <strong>Proofreader feedback</strong>
                      <p>{selected.proofreader_feedback}</p>
                    </div>
                  )}
                </div>

                {selected.retrieved_documents && (
                  <div className="detail-section">
                    <div className="section-heading"><FileText size={16} /><h4>Retrieved knowledge</h4></div>
                    <pre className="knowledge-content">{selected.retrieved_documents}</pre>
                  </div>
                )}

                {selected.generated_email && (
                  <div className="detail-section response-section">
                    <div className="response-heading">
                      <div className="section-heading"><Sparkles size={16} /><h4>AI-generated response</h4></div>
                      <span className="draft-tag">DRAFT</span>
                    </div>
                    <div className="draft-subject">
                      <span>Subject</span>
                      <strong>{selected.draft_subject || selected.subject}</strong>
                    </div>
                    <div className="generated-message">{selected.generated_email}</div>
                    <div className="human-review-note">
                      <ShieldCheck size={15} />
                      This response requires human approval before it can be sent.
                    </div>
                  </div>
                )}

                <div className="action-area">
                  {!selected.category && selected.status !== "ignored" && (
                    <button
                      className="primary-btn"
                      onClick={() => processEmail(selected.id)}
                      disabled={Boolean(busyAction)}
                    >
                      <Sparkles size={16} />
                      {busyAction === "process" ? "Processing..." : "Process with AI"}
                    </button>
                  )}

                  {selected.status === "pending_review" && (
                    <>
                      <button
                        className="approve-btn"
                        onClick={() => reviewEmail("approve")}
                        disabled={Boolean(busyAction)}
                      >
                        <CheckCircle size={16} />
                        {busyAction === "approve" ? "Approving..." : "Approve response"}
                      </button>
                      <button
                        className="reject-btn"
                        onClick={() => reviewEmail("reject")}
                        disabled={Boolean(busyAction)}
                      >
                        <AlertCircle size={16} />
                        {busyAction === "reject" ? "Rejecting..." : "Reject"}
                      </button>
                    </>
                  )}

                  {selected.status === "approved" && (
                    <div className="final-status approved-note"><CheckCircle size={17} /> Response approved</div>
                  )}
                  {selected.status === "rejected" && (
                    <div className="final-status rejected-note"><AlertCircle size={17} /> Response rejected</div>
                  )}
                  {selected.status === "ignored" && (
                    <div className="final-status"><AlertCircle size={17} /> Email marked as unrelated</div>
                  )}
                </div>
              </>
            )}
          </div>
        </section>

        <footer className="app-footer">
          <span><Activity size={13} /> Relay Support Orchestrator</span>
          <span>AI-assisted · Human-controlled</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
