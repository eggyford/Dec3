import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function PostDetail() {
  const { postId } = useParams();
  const { token } = useAuth();
  const [comments, setComments] = useState([]);
  const [body, setBody] = useState("");
  const [notice, setNotice] = useState(null);

  function refresh() {
    api.listComments(postId).then(setComments);
  }

  useEffect(refresh, [postId]);

  async function handleSubmit(e) {
    e.preventDefault();
    setNotice(null);
    try {
      const comment = await api.createComment(token, postId, body);
      setBody("");
      if (comment.moderation_status === "flagged") {
        setNotice({ type: "warn", text: "Your comment was posted but is pending moderator review." });
      }
      refresh();
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  return (
    <div className="post-detail">
      <h2>Comments</h2>
      {token && (
        <form onSubmit={handleSubmit} className="comment-form">
          <input placeholder="Add a comment..." value={body} onChange={(e) => setBody(e.target.value)} required />
          <button type="submit">Post</button>
        </form>
      )}
      {notice && <p className={notice.type === "error" ? "error-text" : "warn-text"}>{notice.text}</p>}

      <ul className="comment-list">
        {comments.map((c) => (
          <li key={c.id}>
            <strong>@{c.author.username}</strong> {c.body}
          </li>
        ))}
        {comments.length === 0 && <li>No comments yet.</li>}
      </ul>
    </div>
  );
}
