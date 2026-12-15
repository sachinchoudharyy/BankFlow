const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.token
        ? { Authorization: `Bearer ${options.token}` }
        : {}),
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || "Something went wrong."
    );
  }

  return data;
}

export function createSession(customerId, fullName) {
  return apiRequest("/sessions/", {
    method: "POST",
    body: JSON.stringify({
      customer_id: customerId,
      full_name: fullName,
    }),
  });
}

export function sendMessage(query, token) {
  return apiRequest("/chat/", {
    method: "POST",
    token,
    body: JSON.stringify({ query }),
  });
}

export function logout(token) {
  return apiRequest("/sessions/logout", {
    method: "POST",
    token,
  });
}