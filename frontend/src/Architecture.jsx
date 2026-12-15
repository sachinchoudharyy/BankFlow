import { useEffect, useState } from "react";
import "./Architecture.css";

const nodes = [
  { id:"ui", title:"User Interface", subtitle:"React chat", status:"Implemented", description:"The React + Vite customer interface.", role:"Displays the BankFlow login experience and chat workspace. Customers submit banking questions and see the assistant's responses.", why:"It is the single entry point for the demo customer.", connects:"Calls the FastAPI backend through the frontend API helper. It does not call MCP servers or privileged Supabase directly." },
  { id:"edge", title:"Edge Layer", subtitle:"Rate limiting · API boundary", status:"Partially implemented", description:"The reference diagram groups WAF, DDoS protection, rate limits and API gateway at the edge.", role:"BankFlow currently implements a per-session in-memory chat rate limiter and exposes FastAPI routes. A separate WAF, DDoS protection service and API gateway are not part of this demo.", why:"The edge layer is where production deployments commonly apply traffic controls before requests reach application logic.", connects:"React sends requests to FastAPI. The rate limiter runs as a FastAPI chat dependency." },
  { id:"auth", title:"Authentication", subtitle:"Demo customer verification", status:"Demo implementation", description:"The authentication/session step for BankFlow.", role:"The demo verifies Customer ID and Full Name, then issues a bearer session token with expiry and revocation support.", why:"The backend needs a customer identity and session context before processing banking requests.", connects:"FastAPI validates the bearer token and resolves the customer identity. This is not a bank identity provider or production-grade MFA." },
  { id:"api", title:"API", subtitle:"FastAPI routes", status:"Implemented", description:"The FastAPI application API layer.", role:"Accepts login/session and chat requests, validates the session, loads conversation history, invokes the graph and saves messages.", why:"It centralizes request handling and backend access.", connects:"Receives React requests and invokes the LangGraph workflow." },
  { id:"authorization", title:"Authorization", subtitle:"Customer-scoped access", status:"Implemented in demo", description:"Customer-level access checks in the backend.", role:"Backend repositories and services scope banking data queries to the authenticated customer identity.", why:"A customer must not be able to retrieve another customer's accounts, transactions or service records.", connects:"Session identity is passed into customer-scoped agent/service calls and database queries." },
  { id:"coordinator", title:"Coordinator Agent", subtitle:"LangGraph routing", status:"Implemented", description:"The coordinator interprets the user's request and selects the appropriate workflow route.", role:"Classifies intent and routes to Accounts, Transactions, Services, Policy, General or Error handling. Cheque-book YES/NO confirmations use deterministic routing after the confirmation prompt.", why:"It separates intent routing from specialized banking operations.", connects:"Runs inside LangGraph and dispatches to the selected agent node." },
  { id:"accounts-agent", title:"Accounts Agent", subtitle:"Account queries", status:"Implemented", description:"Specialized agent for account information.", role:"Answers account listing, account detail and balance questions using customer-scoped verified records.", why:"Account reasoning stays separate from transaction and service operations.", connects:"Calls the Accounts MCP server, which delegates to account services and repositories." },
  { id:"transactions-agent", title:"Transaction Agent", subtitle:"History · details · statements", status:"Implemented", description:"Specialized agent for transaction-related questions.", role:"Retrieves customer transaction history and details and supports statement generation from retrieved transactions.", why:"Transaction-specific operations have their own agent and tool boundary.", connects:"Calls the Transactions MCP server and transaction/statement services." },
  { id:"services-agent", title:"Service Agent", subtitle:"Cards · loans · requests", status:"Implemented", description:"Specialized agent for banking service records and requests.", role:"Handles cards, loans and service requests. The cheque-book flow checks account ownership and active status, asks for explicit confirmation, and only then inserts a Pending request.", why:"Service requests require record resolution and explicit confirmation for the state-changing cheque-book operation.", connects:"Calls the Services MCP server and customer-scoped service functions." },
  { id:"policy-agent", title:"Policy Agent", subtitle:"Bank policy RAG", status:"Implemented", description:"Agent for questions about banking policies.", role:"Retrieves relevant policy chunks and generates an answer grounded in the retrieved content.", why:"Policy responses should be grounded in the bank policy dataset rather than model guesses.", connects:"Queries the Pinecone bank-policies namespace and uses the LLM to explain retrieved passages." },
  { id:"observability", title:"Observability", subtitle:"Prompts · agent calls · tool calls", status:"Not implemented as a dashboard", description:"Operational monitoring area shown in the reference architecture.", role:"A production observability layer could collect prompt traces, agent/tool calls, errors, latency and resource usage. BankFlow does not currently include a dedicated observability dashboard.", why:"It helps developers debug agent routing and monitor runtime behaviour.", connects:"Would receive instrumentation from FastAPI, LangGraph, MCP servers and model calls." },
  { id:"resource-monitor", title:"Runtime Metrics", subtitle:"CPU · memory · disk", status:"Not implemented", description:"Infrastructure resource monitoring shown in the reference diagram.", role:"Would track CPU, memory and disk utilization for deployed services. These metrics are not currently collected by BankFlow.", why:"Useful for diagnosing capacity and performance problems in a deployed system.", connects:"Would integrate with the hosting platform or a metrics collector." },
  { id:"pii", title:"PII Redaction", subtitle:"Mask sensitive text", status:"Implemented with scoped coverage", description:"A masking utility in the Groq provider path.", role:"Masks supported PII patterns before covered Groq provider calls. Unit tests verify masking of email and phone examples and that original input messages are not mutated.", why:"Reduces unnecessary exposure of personal information to the external LLM provider.", connects:"Runs in tested Groq provider methods. It is not a complete system-wide privacy gateway." },
  { id:"evaluation", title:"Agent Evaluation Suite", subtitle:"Quality & regression tests", status:"Partially implemented", description:"Evaluation and regression area shown in the reference architecture.", role:"BankFlow has pytest unit, integration, security and MCP tests. It does not currently have a separate automated LLM quality evaluation platform.", why:"Tests catch regressions in routing, ownership, tool behaviour and response handling.", connects:"The existing test suite exercises backend agents, API routes, MCP servers and security helpers." },
  { id:"llm-self", title:"Self-hosted LLM", subtitle:"Optional model runtime", status:"Not implemented", description:"An optional self-hosted model option from the reference architecture.", role:"A self-hosted model could run within infrastructure controlled by the bank. BankFlow currently uses a third-party Groq API instead.", why:"Self-hosting can offer greater deployment control, subject to infrastructure and model operations.", connects:"Would be connected through the LLM provider abstraction if implemented." },
  { id:"llm-third", title:"Third-party LLM", subtitle:"Groq API", status:"Implemented", description:"External language model provider used by BankFlow.", role:"Supports intent classification and natural-language responses from verified database or retrieved policy context.", why:"Provides language reasoning while the database and retrieved policy documents remain the source of truth.", connects:"Called through the Groq provider used by coordinator and agent code." },
  { id:"session", title:"Session Store", subtitle:"Conversation history", status:"Implemented", description:"Supabase-backed session and conversation persistence.", role:"Stores session metadata and chat messages so follow-up turns can use conversation context.", why:"Allows references such as 'the second one' or 'that request' to be resolved using previous turns.", connects:"FastAPI validates sessions and loads/saves conversation messages around each graph invocation." },
  { id:"cost", title:"Cost Tracker", subtitle:"Model & infrastructure spend", status:"Not implemented", description:"Cost tracking box shown in the reference architecture.", role:"A future cost tracker could estimate model token usage, API spend and infrastructure cost. BankFlow does not currently calculate or store these metrics.", why:"Helps understand and control operating costs.", connects:"Would consume model usage metadata and hosting/billing data." },
  { id:"mcp-accounts", title:"Accounts MCP Server", subtitle:"Account tools", status:"Implemented", description:"MCP server exposing account operations.", role:"Exposes tools to list customer accounts and retrieve account details or balances.", why:"Provides a structured tool interface between the Accounts Agent and backend account services.", connects:"Called by the Accounts Agent and delegates to account services/repositories." },
  { id:"mcp-transactions", title:"Transactions MCP Server", subtitle:"Transaction tools", status:"Implemented", description:"MCP server exposing transaction operations.", role:"Exposes transaction history, transaction detail and statement-generation tools.", why:"Makes transaction operations available through explicit MCP tools.", connects:"Called by the Transaction Agent and delegates to transaction/statement services." },
  { id:"mcp-services", title:"Services MCP Server", subtitle:"Cards · loans · service tools", status:"Implemented", description:"MCP server exposing banking service operations.", role:"Exposes card, loan and service-request retrieval tools plus the cheque-book request tool.", why:"Keeps service capabilities behind structured tool interfaces.", connects:"Called by the Service Agent and delegates to customer-scoped service functions." },
  { id:"accounts-tools", title:"Account Operations", subtitle:"Balance enquiry · account details", status:"Implemented", description:"Account capabilities exposed through the Accounts MCP server.", role:"Supports balance enquiry, account listing and account detail retrieval.", why:"These are the core read operations customers use to understand their accounts.", connects:"Accounts Agent → Accounts MCP → account service/repository → Supabase." },
  { id:"transaction-tools", title:"Transaction Operations", subtitle:"Transaction details · statement request", status:"Implemented", description:"Transaction capabilities exposed through the Transactions MCP server.", role:"Supports recent transaction retrieval, transaction detail lookup and statement generation from the available transaction records.", why:"Lets customers inspect transaction activity and request a statement.", connects:"Transaction Agent → Transactions MCP → transaction/statement services → Supabase." },
  { id:"service-tools", title:"Banking Service Operations", subtitle:"Cheque book · cards · loans", status:"Partially implemented", description:"Service capabilities shown below the Services MCP server.", role:"Card and loan information and service-request retrieval are implemented. Cheque-book submission is implemented with account validation and explicit YES confirmation. Address change and KYC update writes are not implemented.", why:"Separates read-only service information from a controlled state-changing request.", connects:"Service Agent → Services MCP → banking service → service_requests table in Supabase." },
  { id:"supabase", title:"Supabase PostgreSQL", subtitle:"Banking records · sessions · messages", status:"Implemented", description:"Hosted PostgreSQL database and source of truth for the demo data.", role:"Stores customers, accounts, transactions, cards, loans, service requests, sessions and conversation messages.", why:"Agents must use verified stored records rather than invent balances, ownership or request statuses.", connects:"Accessed by backend services and repositories using the configured Supabase client." },
  { id:"pinecone", title:"Pinecone Vector Store", subtitle:"Bank policy chunks", status:"Implemented", description:"Vector retrieval store for the policy RAG workflow.", role:"Stores the eight policy chunks and retrieves relevant passages for policy questions.", why:"Gives the Policy Agent relevant source material before generating an answer.", connects:"Policy Agent → Pinecone bank-policies namespace; the integrated embedding model is configured on the index." },
];

const findNode = (id) => nodes.find((node) => node.id === id);

function Box({ id, className = "", onSelect }) {
  const node = findNode(id);
  return <button type="button" className={`diagram-box ${className}`} onClick={() => onSelect(node)} aria-label={`Open ${node.title} details`}>
    <strong>{node.title}</strong>
    {node.subtitle && <small>{node.subtitle}</small>}
  </button>;
}

function Arrow({ label, className = "" }) {
  return <div className={`diagram-arrow ${className}`}><span>{label}</span></div>;
}

export default function Architecture() {
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    if (!selected) return undefined;
    const closeOnEscape = (event) => { if (event.key === "Escape") setSelected(null); };
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [selected]);

  return (
    <section className="arch-section" id="architecture">
      <header className="arch-title">
        <span>INSIDE THE SYSTEM</span>
        <h2>BankFlow <b>Architecture</b></h2>
        <p>Follow the request flow from the customer interface through the coordinator, specialized agents, MCP tools and banking data. Select any box for details.</p>
      </header>

      <div className="architecture-board">
        <div className="diagram-heading">REQUEST ENTRY & EDGE CONTROLS</div>
        <div className="diagram-row diagram-center"><Box id="ui" className="box-blue box-user" onSelect={setSelected} /></div>
        <Arrow label="Customer request" />
        <div className="diagram-edge-layout">
          <div className="diagram-edge-main"><Box id="edge" className="box-blue box-edge" onSelect={setSelected} /></div>
          <div className="diagram-edge-side"><Box id="auth" className="box-blue" onSelect={setSelected} /></div>
          <span className="edge-auth-label">Identity validation</span>
        </div>
        <Arrow label="Authenticated API request" />
        <div className="diagram-row diagram-center"><Box id="api" className="box-blue box-api" onSelect={setSelected} /></div>

        <div className="diagram-core-layout">
          <aside className="diagram-left-rail">
            <div className="rail-connector rail-auth"><span>Authorization checks</span><i /></div>
            <Box id="authorization" className="box-blue" onSelect={setSelected} />
            <div className="diagram-observe">
              <Box id="observability" className="box-green" onSelect={setSelected} />
              <Box id="resource-monitor" className="box-blue" onSelect={setSelected} />
            </div>
            <Box id="cost" className="box-green" onSelect={setSelected} />
          </aside>

          <div className="diagram-core">
            <div className="diagram-core-label">LANGGRAPH MULTI-AGENT WORKFLOW</div>
            <Arrow label="Workflow invocation" className="arrow-internal" />
            <Box id="coordinator" className="box-green box-coordinator" onSelect={setSelected} />
            <div className="diagram-fork" aria-hidden="true">
              <span /><span /><span /><span />
            </div>
            <div className="diagram-agents">
              <Box id="accounts-agent" className="box-green" onSelect={setSelected} />
              <Box id="transactions-agent" className="box-green" onSelect={setSelected} />
              <Box id="services-agent" className="box-green" onSelect={setSelected} />
              <Box id="policy-agent" className="box-green" onSelect={setSelected} />
            </div>
          </div>

          <aside className="diagram-right-rail">
            <div className="rail-connector rail-pii"><i /><span>LLM input masking</span></div>
            <Box id="pii" className="box-blue" onSelect={setSelected} />
            <Box id="evaluation" className="box-green" onSelect={setSelected} />
            <div className="diagram-llm-group">
              <div className="diagram-llm-heading">LANGUAGE MODEL LAYER</div>
              <Box id="llm-self" className="box-amber" onSelect={setSelected} />
              <Box id="llm-third" className="box-amber" onSelect={setSelected} />
            </div>
            <div className="rail-connector rail-session"><i /><span>Conversation context</span></div>
            <Box id="session" className="box-blue" onSelect={setSelected} />
          </aside>
        </div>

        <Arrow label="Agent tool calls" />
        <div className="diagram-heading">MODEL CONTEXT PROTOCOL (MCP) TOOL SERVERS</div>
        <div className="diagram-mcp-row">
          <div className="mcp-with-arrow"><i /><Box id="mcp-accounts" className="box-green" onSelect={setSelected} /></div>
          <div className="mcp-with-arrow"><i /><Box id="mcp-transactions" className="box-green" onSelect={setSelected} /></div>
          <div className="mcp-with-arrow"><i /><Box id="mcp-services" className="box-green" onSelect={setSelected} /></div>
        </div>

        <div className="diagram-output-lines"><i /><i /><i /></div>
        <div className="diagram-capabilities">
          <div className="diagram-capability">
            <Box id="accounts-tools" className="box-neutral" onSelect={setSelected} />
            <div className="diagram-mini-list"><span>Balance enquiry</span><span>Account details</span></div>
          </div>
          <div className="diagram-capability">
            <Box id="transaction-tools" className="box-neutral" onSelect={setSelected} />
            <div className="diagram-mini-list"><span>Transaction details</span><span>Statement request</span></div>
          </div>
          <div className="diagram-capability">
            <Box id="service-tools" className="box-neutral" onSelect={setSelected} />
            <div className="diagram-mini-list"><span>Card & loan information</span><span>Cheque-book request</span><span>Address / KYC updates — not implemented</span></div>
          </div>
        </div>

        <Arrow label="Database reads & confirmed service writes" />
        <Box id="supabase" className="box-blue box-database" onSelect={setSelected} />
        <div className="diagram-rag-link">
          <div className="rag-line"><i /><span>Policy Agent retrieval</span><i /></div>
          <Box id="pinecone" className="box-amber rag-box" onSelect={setSelected} />
        </div>
        <div className="diagram-legend">
          <span><i className="legend-blue" /> API, identity & data</span>
          <span><i className="legend-green" /> Agents & MCP</span>
          <span><i className="legend-amber" /> LLM / retrieval</span>
          <span>Click a box to inspect it</span>
        </div>
      </div>

      {selected && (
        <div className="arch-modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelected(null); }}>
          <section className="arch-modal" role="dialog" aria-modal="true" aria-labelledby="arch-modal-title">
            <button type="button" className="arch-modal-close" onClick={() => setSelected(null)} aria-label="Close details">×</button>
            <span className="arch-modal-kicker">BANKFLOW COMPONENT</span>
            <h3 id="arch-modal-title">{selected.title}</h3>
            <span className={`arch-status ${selected.status.startsWith("Not") ? "status-muted" : selected.status.startsWith("Part") ? "status-partial" : "status-live"}`}>{selected.status}</span>
            <p className="arch-modal-description">{selected.description}</p>
            <div className="arch-detail-block"><strong>What does it do?</strong><p>{selected.role}</p></div>
            <div className="arch-detail-block"><strong>Why is it used?</strong><p>{selected.why}</p></div>
            <div className="arch-detail-block"><strong>How does it connect?</strong><p>{selected.connects}</p></div>
            <button type="button" className="arch-modal-done" onClick={() => setSelected(null)}>Got it</button>
          </section>
        </div>
      )}
    </section>
  );
}
