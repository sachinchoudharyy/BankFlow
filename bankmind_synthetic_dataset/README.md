# BankMind Synthetic Banking Dataset

All records are artificially generated for a portfolio/demo project. They do not represent real people, accounts, banks, or transactions.

## Files
- customers.csv: 100 synthetic customers
- accounts.csv: synthetic savings/current accounts linked to customers
- transactions.csv: 5,000 synthetic transactions linked to accounts and customers
- cards.csv: synthetic card metadata; PAN values are masked placeholders
- loans.csv: synthetic loan records
- service_requests.csv: synthetic service workflow records
- bank_policies.json: short policy corpus for RAG demonstrations
- schema.sql: PostgreSQL table definitions

## Important implementation rules
1. Treat customer_id as a server-derived authenticated identity, not a user/LLM-controlled argument.
2. Enforce ownership checks in the API/MCP server before returning records.
3. Do not use an LLM to calculate balances, authorize access, or execute state changes.
4. Require explicit confirmation for sensitive actions such as card blocking.
5. This dataset is for local development and testing only.
