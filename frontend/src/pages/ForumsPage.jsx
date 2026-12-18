import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, fmtDate } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { usePaged } from "../lib/useFetch";
import { Button, Empty, ErrorBox, FormError, LoadMore, Loading, Page, PageTitle } from "../components/ui";

const ForumsPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const list = usePaged("/forum/");
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ title: "", content: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const t = await api("/forum/", { method: "POST", body: form });
      navigate(`/forums/${t.id}`);
    } catch (err) { setError(err.message); setBusy(false); }
  };

  return (
    <Page>
      <PageTitle>Forums</PageTitle>
      {user ? (
        open ? (
          <form onSubmit={submit} className="mb-10 max-w-2xl">
            <FormError>{error}</FormError>
            <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="Thread title" aria-label="Thread title" className="w-full min-h-11 mb-3 rounded-lg border border-control px-3 py-2 text-base" />
            <textarea required rows={4} value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} placeholder="What do you want to discuss?" aria-label="Message" className="w-full rounded-lg border border-control p-3" />
            <div className="mt-3 flex gap-2"><Button disabled={busy}>{busy ? "Posting…" : "Start thread"}</Button><Button type="button" variant="outline" onClick={() => setOpen(false)}>Cancel</Button></div>
          </form>
        ) : <Button className="mb-8" onClick={() => setOpen(true)}>Start a thread</Button>
      ) : <p className="mb-8 text-muted"><Link to="/login" className="underline">Sign in</Link> to start or join a discussion.</p>}

      {list.loading ? <Loading /> : list.error ? <ErrorBox error={list.error} onRetry={list.reload} /> :
        list.items.length === 0 ? <Empty>No threads yet.</Empty> : (
          <ul>
            {list.items.map((t) => (
              <li key={t.id} className="border-t border-[var(--border)] py-4">
                <Link to={`/forums/${t.id}`} className="font-serif text-lg font-bold text-fg hover:underline">{t.title}</Link>
                <p className="text-xs text-muted mt-1">{t.author_name} · {fmtDate(t.created_at)} · {t.reply_count} {t.reply_count === 1 ? "reply" : "replies"}</p>
              </li>
            ))}
          </ul>
        )}
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </Page>
  );
};

export default ForumsPage;
