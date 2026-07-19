import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function ModerationQueue() {
  const { token } = useAuth();
  const [comments, setComments] = useState([]);
  const [messages, setMessages] = useState([]);

  function refresh() {
    api.flaggedComments(token).then(setComments);
    api.flaggedMessages(token).then(setMessages);
  }

  useEffect(refresh, [token]);

  async function decideComment(id, action) {
    await api.decideComment(token, id, action);
    refresh();
  }

  async function decideMessage(id, action) {
    await api.decideMessage(token, id, action);
    refresh();
  }

  return (
    <div className="moderation-queue">
      <h2>Flagged Comments</h2>
      <ul>
        {comments.map((c) => (
          <li key={c.id}>
            <p>"{c.body}"</p>
            <p className="reason">{c.moderation_reason}</p>
            <button onClick={() => decideComment(c.id, "allow")}>Allow</button>
            <button onClick={() => decideComment(c.id, "block")}>Block</button>
          </li>
        ))}
        {comments.length === 0 && <li>Nothing flagged.</li>}
      </ul>

      <h2>Flagged Messages</h2>
      <ul>
        {messages.map((m) => (
          <li key={m.id}>
            <p>"{m.body}"</p>
            <p className="reason">{m.moderation_reason}</p>
            <button onClick={() => decideMessage(m.id, "allow")}>Allow</button>
            <button onClick={() => decideMessage(m.id, "block")}>Block</button>
          </li>
        ))}
        {messages.length === 0 && <li>Nothing flagged.</li>}
      </ul>
    </div>
  );
}
