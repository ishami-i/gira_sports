import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, fmtDate } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { useFetch, usePaged } from "../lib/useFetch";
import { chipClass } from "../lib/chip";
import { ArticleCard, Button, ChipRow, Empty, ErrorBox, FormError, LoadMore, Loading, Page, PageTitle } from "../components/ui";

const Tab = ({ active, to, children }) => (
  <Link to={to} aria-current={active ? "page" : undefined} className={chipClass(active, true)}>
    {children}
  </Link>
);

const Articles = () => {
  const [params] = useSearchParams();
  const category = params.get("category") || "";
  const cats = useFetch("/categories/");
  const list = usePaged(`/articles/?${category ? `category=${category}` : ""}`);
  return (
    <>
      <ChipRow label="Filter by category">
        <Link to="/blog" className={chipClass(!category)}>All</Link>
        {cats.data?.map((c) => (
          <Link key={c.id} to={`/blog?category=${c.slug}`} className={chipClass(category === c.slug)}>{c.name}</Link>
        ))}
      </ChipRow>
      {list.loading ? <Loading /> : list.error ? <ErrorBox error={list.error} onRetry={list.reload} /> :
        list.items.length === 0 ? <Empty>No articles here yet.</Empty> : (
          <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">{list.items.map((a) => <ArticleCard key={a.id} a={a} />)}</div>
        )}
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </>
  );
};

const Community = () => {
  const { user } = useAuth();
  const list = usePaged("/blog/");
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ title: "", content: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await api("/blog/", { method: "POST", body: form });
      setForm({ title: "", content: "" }); setOpen(false); list.reload();
    } catch (err) { setError(err.message); }
    setBusy(false);
  };

  return (
    <>
      {user ? (
        open ? (
          <form onSubmit={submit} className="mb-10 max-w-2xl">
            <FormError>{error}</FormError>
            <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="Title" aria-label="Title" className="w-full min-h-11 mb-3 rounded-lg border border-control px-3 py-2 text-lg font-serif" />
            <textarea required rows={6} value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} placeholder="Share your take…" aria-label="Post" className="w-full rounded-lg border border-control p-3" />
            <div className="mt-3 flex gap-2"><Button disabled={busy}>{busy ? "Publishing…" : "Publish"}</Button><Button type="button" variant="outline" onClick={() => setOpen(false)}>Cancel</Button></div>
          </form>
        ) : <Button className="mb-8" onClick={() => setOpen(true)}>Write a post</Button>
      ) : <p className="mb-8 text-muted"><Link to="/login" className="underline">Sign in</Link> to write a post.</p>}

      {list.loading ? <Loading /> : list.error ? <ErrorBox error={list.error} onRetry={list.reload} /> :
        list.items.length === 0 ? <Empty>No community posts yet — be the first.</Empty> : (
          <div className="grid gap-8 sm:grid-cols-2">
            {list.items.map((p) => (
              <Link key={p.id} to={`/blog/community/${p.slug}`} className="group block border-t border-[var(--border)] pt-5">
                <h3 className="font-serif text-h5 font-bold text-fg group-hover:underline">{p.title}</h3>
                <p className="mt-2 text-sm text-muted line-clamp-3">{p.content}</p>
                <p className="mt-2 text-xs text-muted">{p.author_name} · {fmtDate(p.created_at)}</p>
              </Link>
            ))}
          </div>
        )}
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </>
  );
};

const BlogPage = ({ community = false }) => (
  <Page>
    <PageTitle>Blog</PageTitle>
    <div className="flex flex-wrap gap-2 mb-8">
      <Tab to="/blog" active={!community}>Match reports & analysis</Tab>
      <Tab to="/blog/community" active={community}>Community posts</Tab>
    </div>
    {community ? <Community /> : <Articles />}
  </Page>
);

export default BlogPage;