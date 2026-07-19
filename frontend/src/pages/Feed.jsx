import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function Feed() {
  const { token } = useAuth();
  const [posts, setPosts] = useState([]);
  const [caption, setCaption] = useState("");
  const [imageUrl, setImageUrl] = useState("");
  const [error, setError] = useState(null);

  function refresh() {
    api.listPosts().then(setPosts).catch((err) => setError(err.message));
  }

  useEffect(refresh, []);

  async function handleCreate(e) {
    e.preventDefault();
    setError(null);
    try {
      await api.createPost(token, caption, imageUrl);
      setCaption("");
      setImageUrl("");
      refresh();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="feed">
      {token && (
        <form onSubmit={handleCreate} className="new-post-form">
          <input placeholder="Image URL" value={imageUrl} onChange={(e) => setImageUrl(e.target.value)} required />
          <input placeholder="Caption" value={caption} onChange={(e) => setCaption(e.target.value)} />
          {error && <p className="error-text">{error}</p>}
          <button type="submit">Post</button>
        </form>
      )}

      {posts.map((post) => (
        <div className="post-card" key={post.id}>
          <div className="post-author">@{post.author.username}</div>
          <img src={post.image_url} alt={post.caption} onError={(e) => (e.target.style.display = "none")} />
          {post.caption && <p className="post-caption">{post.caption}</p>}
          <Link to={`/post/${post.id}`}>View comments</Link>
        </div>
      ))}
      {posts.length === 0 && <p>No posts yet.</p>}
    </div>
  );
}
