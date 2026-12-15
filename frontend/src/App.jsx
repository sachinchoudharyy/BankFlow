import ReactMarkdown from "react-markdown";
import { useState } from "react";
import { createSession, sendMessage, logout } from "./api";
import "./App.css";

function App() {
  const [customerId, setCustomerId] = useState("");
  const [fullName, setFullName] = useState("");
  const [session, setSession] = useState(null);

  const [messages, setMessages] = useState([]);
  const [query, setQuery] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(e) {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const data = await createSession(customerId.trim(), fullName.trim());

      setSession(data);
      setMessages([
        {
          role: "assistant",
          content: `Welcome ${fullName}! I'm your BankFlow AI banking assistant. How can I help you today?`,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleSend(e) {
    e.preventDefault();

    const userQuery = query.trim();
    if (!userQuery || loading) return;

    setQuery("");
    setError("");

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuery },
    ]);

    setLoading(true);

    try {
      const data = await sendMessage(userQuery, session.access_token);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.response,
          intent: data.intent,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleLogout() {
    try {
      await logout(session.access_token);
    } catch (err) {
      console.error("Logout error:", err.message);
    }

    setSession(null);
    setMessages([]);
    setCustomerId("");
    setFullName("");
    setQuery("");
    setError("");
  }

  if (!session) {
    return (
      <main className="login-page">
        <section className="login-card">
          <div className="brand">
            <span className="brand-icon">B</span>
            <span>BankFlow</span>
          </div>

          <div className="login-heading">
            <p className="eyebrow">AI POWERED BANKING</p>
            <h1>Welcome back.</h1>
            <p>Sign in to access your intelligent banking assistant.</p>
          </div>

          <form onSubmit={handleLogin} className="login-form">
            <label>Customer ID</label>
            <input
              type="text"
              placeholder="Enter your customer ID"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              required
            />

            <label>Full Name</label>
            <input
              type="text"
              placeholder="Enter your registered full name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />

            {error && <p className="error-message">{error}</p>}

            <button type="submit" disabled={loading}>
              {loading ? "Verifying..." : "Continue to BankFlow"}
            </button>
          </form>

          <p className="login-footer">
            Secure demo access · BankFlow AI Assistant
          </p>
        </section>
      </main>
    );
  }

  return (
    <main className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">B</span>
          <span>BankFlow</span>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <div className="nav-item active">
          <span>✦</span> AI Assistant
        </div>

        <div className="sidebar-bottom">
          <div className="user-card">
            <div className="avatar">
              {fullName.charAt(0).toUpperCase()}
            </div>
            <div>
              <strong>{fullName}</strong>
              <small>{session.customer_id}</small>
            </div>
          </div>

          <button className="logout-button" onClick={handleLogout}>
            Log out
          </button>
        </div>
      </aside>

      <section className="chat-area">
        <header className="topbar">
          <div>
            <h2>AI Banking Assistant</h2>
            <p><span className="online-dot"></span> Online and ready to help</p>
          </div>
          <span className="session-badge">SECURE SESSION</span>
        </header>

        <div className="chat-content">
          <div className="welcome-section">
            <div className="welcome-icon">✦</div>
            <h1>How can I help you today?</h1>
            <p>
              Ask questions about your accounts, transactions,
              cards, loans and banking policies.
            </p>
          </div>

          <div className="messages">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`message-row ${message.role}`}
              >
                <div className="message-avatar">
                  {message.role === "assistant" ? "B" : "U"}
                </div>

                <div className="message-bubble">
                  <span className="message-author">
                    {message.role === "assistant" ? "BankFlow AI" : "You"}
                  </span>
                  {message.role === "assistant" ? (
                    <ReactMarkdown>{message.content}</ReactMarkdown>
                  ) : (
                    <p>{message.content}</p>
                  )}
                  {message.intent && (
                    <small className="intent-label">
                      Routed to: {message.intent}
                    </small>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="typing-indicator">
                BankFlow is thinking...
              </div>
            )}
          </div>

          {error && <p className="error-message chat-error">{error}</p>}

          <div className="suggestions">
            {[
              "Show me my accounts",
              "What is my account balance?",
              "Show recent transactions",
              "What is the daily transfer limit?",
            ].map((item) => (
              <button
                key={item}
                onClick={() => setQuery(item)}
                disabled={loading}
              >
                {item}
              </button>
            ))}
          </div>

          <form className="chat-input" onSubmit={handleSend}>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask anything about your banking..."
              maxLength={2000}
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !query.trim()}
            >
              Send ↑
            </button>
          </form>

          <p className="disclaimer">
            BankFlow AI can make mistakes. Verify important banking information.
          </p>
        </div>
      </section>
    </main>
  );
}

export default App;