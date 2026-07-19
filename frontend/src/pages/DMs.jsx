import { useState } from "react";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function DMs() {
  const { token, user } = useAuth();
  const [recipientId, setRecipientId] = useState("");
  const [activeThread, setActiveThread] = useState(null);
  const [messages, setMessages] = useState([]);
  const [body, setBody] = useState("");
  const [notice, setNotice] = useState(null);

  async function openThread(e) {
    e.preventDefault();
    setNotice(null);
    try {
      const thread = await api.getThread(token, recipientId);
      setMessages(thread);
      setActiveThread(recipientId);
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  async function handleSend(e) {
    e.preventDefault();
    setNotice(null);
    try {
      await api.sendMessage(token, Number(activeThread), body);
      setBody("");
      const thread = await api.getThread(token, activeThread);
      setMessages(thread);
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  return (
    <div className="dms">
      <h2>Direct Messages</h2>
      <form onSubmit={openThread} className="dm-open-form">
        <input
          placeholder="Recipient user ID"
          value={recipientId}
          onChange={(e) => setRecipientId(e.target.value)}
          required
        />
        <button type="submit">Open thread</button>
      </form>

      {activeThread && (
        <>
          <ul className="message-list">
            {messages.map((m) => (
              <li key={m.id} className={m.sender_id === user.id ? "me" : "them"}>
                {m.body}
              </li>
            ))}
            {messages.length === 0 && <li>No messages yet.</li>}
          </ul>
          <form onSubmit={handleSend} className="dm-send-form">
            <input placeholder="Message..." value={body} onChange={(e) => setBody(e.target.value)} required />
            <button type="submit">Send</button>
          </form>
        </>
      )}
      {notice && <p className={notice.type === "error" ? "error-text" : "warn-text"}>{notice.text}</p>}
    </div>
  );
}
