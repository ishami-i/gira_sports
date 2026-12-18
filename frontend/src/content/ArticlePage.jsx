import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ArticleLayout from "../layouts/articleLayout";
import { api, fmtDate } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { useFetch, usePaged } from "../lib/useFetch";
import { Button, ErrorBox, FormError, Loading, Paragraphs } from "../components/ui";

const Comments = ({ slug }) => {
  const { user, isChief } = useAuth();
  const list = usePaged(`/articles/${slug}/comments/`);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await api(`/articles/${slug}/comments/`, { method: "POST", body: { content: text } });
      setText("");
      list.reload();
    } catch (err) { setError(err.message); }
    setBusy(false);
  };

  const remove = async (id) => {
    if (!window.confirm("Delete this comment?")) return;
    try { await api(`/comments/${id}/`, { method: "DELETE" }); list.reload(); } catch (err) { setError(err.message); }
  };

  return (
    <section className="max-w-3xl mx-auto px-4 pb-16 w-full">
      <h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-4">Comments</h2>
      {user ? (
        <form onSubmit={submit} className="mb-8">
          <FormError>{error}</FormError>
          <textarea
            value={text} onChange={(e) => setText(e.target.value)} required rows={3} placeholder="Add to the discussion…"
            aria-label="Comment" className="w-full rounded-lg border border-control p-3 text-base focus:outline-none focus:border-fg"
          />
          <Button disabled={busy || !text.trim()} className="mt-2">{busy ? "Posting…" : "Post comment"}</Button>
        </form>
      ) : (
        <p className="mb-8 text-muted"><Link to="/login" className="underline">Sign in</Link> to join the discussion.</p>
      )}
      {list.items.length === 0 && !list.loading && <p className="text-muted">No comments yet.</p>}
      <ul className="space-y-5">
        {list.items.map((c) => (
          <li key={c.id} className="border-t border-[var(--border)] pt-4">
            <p className="text-sm font-semibold text-fg">{c.author_name} <span className="font-normal text-muted">· {fmtDate(c.created_at)}</span></p>
            <p className="mt-1 text-text-800 whitespace-pre-wrap break-words">{c.content}</p>
            {user && (user.id === c.author_id || isChief) && (
              <button onClick={() => remove(c.id)} className="inline-flex items-center min-h-11 pr-3 text-sm text-muted hover:text-danger">Delete</button>
            )}
          </li>
        ))}
      </ul>
      {list.next && <div className="text-center mt-6"><Button variant="outline" onClick={list.more} disabled={list.busy}>Load more</Button></div>}
    </section>
  );
};

const ArticlePage = () => {
  const { slug } = useParams();
  const { data: a, error, loading, reload } = useFetch(`/articles/${slug}/`);
  const { user } = useAuth();

  useEffect(() => {
    // Count one read per browser session per article.
    if (!a || a.status !== "published") return;
    const key = `viewed:${slug}`;
    if (!sessionStorage.getItem(key)) {
      sessionStorage.setItem(key, "1");
      api(`/articles/${slug}/view/`, { method: "POST", auth: false }).catch(() => {});
    }
  }, [a, slug]);

  useEffect(() => { if (a) document.title = `${a.title} · Gira Sports`; return () => { document.title = "Gira Sports"; }; }, [a]);

  if (loading) return <Loading />;
  if (error) return error.status === 404
    ? <ErrorBox error={{ message: "We couldn't find that article." }} />
    : <ErrorBox error={error} onRetry={reload} />;

  return (
    <>
      <ArticleLayout kicker={a.category_name} headline={a.title} byline={`By ${a.author_name}`} publishedOn={fmtDate(a.published_at || a.created_at)}>
        {a.status !== "published" && (
          <p className="text-sm font-sans font-semibold text-warn-text bg-warn-bg rounded px-3 py-2">
            Preview — this article is {a.status === "pending" ? "awaiting editing" : a.status} and not public.
          </p>
        )}
        <Paragraphs text={a.content} />
        {user && (user.id === a.author_id || user.role === "CHIEF_ED") && (
          <p className="text-sm font-sans"><Link className="inline-flex items-center min-h-11 underline" to={`/write/${a.slug}`}>Edit this article</Link></p>
        )}
      </ArticleLayout>
      {a.status === "published" && <Comments slug={slug} />}
    </>
  );
};

export default ArticlePage;
