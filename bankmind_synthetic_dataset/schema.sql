-- BankMind synthetic demo schema (PostgreSQL)
CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
  phone TEXT, city TEXT, kyc_status TEXT, customer_status TEXT, created_date DATE
);
CREATE TABLE accounts (
  account_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  account_type TEXT, currency CHAR(3), balance NUMERIC(14,2), account_status TEXT,
  branch_code TEXT, opened_date DATE
);
CREATE TABLE transactions (
  transaction_id TEXT PRIMARY KEY, account_id TEXT NOT NULL REFERENCES accounts(account_id),
  customer_id TEXT NOT NULL REFERENCES customers(customer_id), transaction_date DATE,
  transaction_type TEXT, category TEXT, amount NUMERIC(14,2), currency CHAR(3),
  merchant_or_counterparty TEXT, status TEXT, reference TEXT
);
CREATE TABLE cards (
  card_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  account_id TEXT NOT NULL REFERENCES accounts(account_id), card_type TEXT, network TEXT,
  masked_pan TEXT, expiry_month INT, expiry_year INT, card_status TEXT
);
CREATE TABLE loans (
  loan_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  loan_type TEXT, principal_amount NUMERIC(14,2), outstanding_amount NUMERIC(14,2),
  annual_interest_rate NUMERIC(5,2), tenure_months INT, emi_amount NUMERIC(14,2), loan_status TEXT
);
CREATE TABLE service_requests (
  request_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  account_id TEXT REFERENCES accounts(account_id), request_type TEXT, request_status TEXT,
  created_at DATE, details TEXT
);
