const API_URL = "http://127.0.0.1:8000"

export async function apiFetch(
  endpoint: string,
  token?: string,
  options: RequestInit = {}
) {
  const res = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  })

  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail || "API Error")
  }

  return res.json()
}
