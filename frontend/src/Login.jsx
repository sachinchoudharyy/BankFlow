import "./Login.css";

export default function Login({
  customerId,
  setCustomerId,
  fullName,
  setFullName,
  handleLogin,
  loading,
  error,
}) {
  return (
    <main className="bf-landing">
      <nav className="bf-nav">
        <a className="bf-brand" href="#home" aria-label="BankFlow home">
          <span className="bf-brand-mark">B</span>
          <span>BankFlow</span>
        </a>
        <a className="bf-nav-link" href="#architecture">Explore architecture <span>↘</span></a>
      </nav>

      <section className="bf-hero" id="home">
        <div className="bf-intro">
          <div className="bf-kicker"><span className="bf-kicker-dot" /> AI-POWERED BANKING ASSISTANT</div>
          <h1>Banking made<br /><span>intelligent.</span></h1>
          <p className="bf-intro-copy">
            Meet BankFlow — a multi-agent banking assistant that understands
            your questions, finds verified banking information, and explains
            it through one simple conversation.
          </p>

          <div className="bf-feature-list">
            <div className="bf-feature">
              <span className="bf-feature-icon">✳</span>
              <div><strong>Specialized AI agents</strong><small>Accounts, transactions, services and policies.</small></div>
            </div>
            <div className="bf-feature">
              <span className="bf-feature-icon">⌘</span>
              <div><strong>Connected banking tools</strong><small>MCP servers retrieve customer-scoped records.</small></div>
            </div>
            <div className="bf-feature">
              <span className="bf-feature-icon">◈</span>
              <div><strong>Grounded responses</strong><small>Supabase records and retrieved policy context.</small></div>
            </div>
          </div>

          <a className="bf-explore-link" href="#architecture">Discover how BankFlow works <span>↓</span></a>
        </div>

        <div className="bf-login-wrap">
          <div className="bf-login-card">
            <div className="bf-card-topline"><span>WELCOME BACK</span><span className="bf-demo-pill">DEMO ACCESS</span></div>
            <h2>Sign in to BankFlow</h2>
            <p className="bf-login-subtitle">Enter your registered customer details to continue.</p>

            <form className="bf-login-form" onSubmit={handleLogin}>
              <label htmlFor="bf-customer-id">Customer ID</label>
              <input
                id="bf-customer-id"
                type="text"
                placeholder="e.g. CUST0001"
                value={customerId}
                onChange={(e) => setCustomerId(e.target.value)}
                autoComplete="username"
                required
              />

              <label htmlFor="bf-full-name">Full name</label>
              <input
                id="bf-full-name"
                type="text"
                placeholder="Enter your registered full name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                autoComplete="name"
                required
              />

              {error && <p className="bf-login-error" role="alert">{error}</p>}

              <button className="bf-login-submit" type="submit" disabled={loading}>
                {loading ? "Verifying details..." : "Continue to BankFlow"}
                {!loading && <span>→</span>}
              </button>
            </form>

            <div className="bf-login-foot">
              <span className="bf-lock">▣</span>
              Demo session · Customer ID + Full Name verification
            </div>
          </div>
          <div className="bf-login-note">A portfolio demonstration using synthetic banking data.</div>
        </div>
      </section>

      <div className="bf-hero-bottom">
        <span>BUILT WITH</span>
        <div><b>React</b><i /> <b>FastAPI</b><i /> <b>LangGraph</b><i /> <b>MCP</b><i /> <b>Supabase</b></div>
      </div>
    </main>
  );
}
