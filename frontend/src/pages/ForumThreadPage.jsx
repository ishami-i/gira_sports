import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, fmtDate } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { useFetch, usePaged } from "../lib/useFetch";
import { Button, ErrorBox, FormError, LoadMore, Loading, Page } from "../components/ui";

const ForumThreadPage = () => {
  const { id } = useParams();
  const { user, isChief } = useAuth();
  const thread = useFetch(`/forum/${id}/`);
  const replies = usePaged(`/forum/${id}/replies/`);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (thread.loading) return <Loading />;
  if (thread.error) return <ErrorBox error={thread.error.status === 404 ? { message: "We couldn't find that thread." } : thread.error} />;
  const t = thread.data;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try { await api(`/forum/${id}/replies/`, { method: "POST", body: { content: text } }); setText(""); replies.reload(); }
    catch (err) { setError(err.message); }
    setBusy(false);
  };
  const removeReply = async (rid) => {
    if (!window.confirm("Delete this reply?")) return;
    try { await api(`/forum/replies/${rid}/`, { method: "DELETE" }); replies.reload(); } catch (err) { setError(err.message); }
  };

  return (
    <Page>
      <Link to="/forums" className="inline-flex items-center min-h-11 text-sm text-muted hover:underline">← All threads</Link>
      <h1 className="font-serif text-3xl font-bold text-fg !mt-3 !mb-1">{t.title}</h1>
      <p className="text-sm text-muted mb-4">{t.author_name} · {fmtDate(t.created_at)}</p>
      <p className="text-text-800 whitespace-pre-wrap break-words mb-10">{t.content}</p>

      <h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-4">Replies</h2>
      <ul className="space-y-5 mb-8">
        {replies.items.map((r) => (
          <li key={r.id} className="border-t border-[var(--border)] pt-4">
            <p className="text-sm font-semibold text-fg">{r.author_name} <span className="font-normal text-muted">· {fmtDate(r.created_at)}</span></p>
            <p className="mt-1 text-text-800 whitespace-pre-wrap break-words">{r.content}</p>
            {user && (user.id === r.author_id || isChief) && <button onClick={() => removeReply(r.id)} className="inline-flex items-center min-h-11 pr-3 text-sm text-muted hover:text-danger">Delete</button>}
          </li>
        ))}
        {!replies.loading && replies.items.length === 0 && <li className="text-muted">No replies yet.</li>}
      </ul>
      <LoadMore data={replies} onMore={replies.more} busy={replies.busy} />

      {user ? (
        <form onSubmit={submit} className="mt-8 max-w-2xl">
          <FormError>{error}</FormError>
          <textarea required rows={3} value={text} onChange={(e) => setText(e.target.value)} placeholder="Write a reply…" aria-label="Reply" className="w-full rounded-lg border border-control p-3" />
          <Button disabled={busy || !text.trim()} className="mt-2">{busy ? "Posting…" : "Reply"}</Button>
        </form>
      ) : <p className="mt-8 text-muted"><Link to="/login" className="underline">Sign in</Link> to reply.</p>}
    </Page>
  );
};

export default ForumThreadPage;
