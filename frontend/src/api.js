const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

class ApiError extends Error {
  constructor(message, status, detail) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

async function request(path, { method = "GET", body, token, form } = {}) {
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;

  let payload;
  if (form) {
    payload = new URLSearchParams(body);
    headers["Content-Type"] = "application/x-www-form-urlencoded";
  } else if (body !== undefined) {
    payload = JSON.stringify(body);
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, { method, headers, body: payload });

  if (!res.ok) {
    let detail;
    try {
      detail = (await res.json()).detail;
    } catch {
      detail = res.statusText;
    }
    const message = typeof detail === "string" ? detail : detail?.message || "Request failed";
    throw new ApiError(message, res.status, detail);
  }

  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  signup: (username, email, password) => request("/auth/signup", { method: "POST", body: { username, email, password } }),
  login: (username, password) => request("/auth/login", { method: "POST", body: { username, password }, form: true }),
  me: (token) => request("/auth/me", { token }),

  listPosts: () => request("/posts"),
  createPost: (token, caption, image_url) => request("/posts", { method: "POST", body: { caption, image_url }, token }),

  listComments: (postId) => request(`/posts/${postId}/comments`),
  createComment: (token, postId, body) => request(`/posts/${postId}/comments`, { method: "POST", body: { body }, token }),

  sendMessage: (token, recipient_id, body) => request("/messages", { method: "POST", body: { recipient_id, body }, token }),
  getThread: (token, otherUserId) => request(`/messages/thread/${otherUserId}`, { token }),

  flaggedComments: (token) => request("/moderation/queue/comments", { token }),
  flaggedMessages: (token) => request("/moderation/queue/messages", { token }),
  decideComment: (token, id, action) => request(`/moderation/comments/${id}/decision`, { method: "POST", body: { action }, token }),
  decideMessage: (token, id, action) => request(`/moderation/messages/${id}/decision`, { method: "POST", body: { action }, token }),
};

export { ApiError };
