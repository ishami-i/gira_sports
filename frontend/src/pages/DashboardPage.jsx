import { useState } from "react";
import { Link } from "react-router-dom";
import { api, fmtDate } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { usePaged } from "../lib/useFetch";
import { chipClass } from "../lib/chip";
import { Button, ChipRow, Empty, ErrorBox, FormError, LoadMore, Loading, Page, PageTitle } from "../components/ui";

const STATUS = { draft: "Draft", pending: "Awaiting editing", published: "Published", archived: "Archived" };

const Row = ({ a, actions }) => (
  <li className="border-t border-[var(--border)] py-4 flex flex-wrap items-center justify-between gap-3">
    <div>
      <Link to={`/blog/${a.slug}`} className="font-serif text-lg font-bold text-fg hover:underline">{a.title}</Link>
      <p className="text-xs text-muted">{a.category_name} · {a.author_name} · {STATUS[a.status]} · {a.views} views · {fmtDate(a.published_at || a.created_at)}</p>
    </div>
    <div className="flex flex-wrap items-center gap-1">{actions}</div>
  </li>
);

const MyArticles = () => {
  const list = usePaged("/articles/mine/");
  const remove = async (a) => {
    if (!window.confirm(`Delete “${a.title}”?`)) return;
    await api(`/articles/${a.slug}/`, { method: "DELETE" }).catch((e) => alert(e.message));
    list.reload();
  };
  if (list.loading) return <Loading />;
  if (list.error) return <ErrorBox error={list.error} onRetry={list.reload} />;
  return (
    <>
      {list.items.length === 0 && <Empty>You haven't written anything yet.</Empty>}
      <ul>{list.items.map((a) => (
        <Row key={a.id} a={a} actions={<>
          <Link to={`/write/${a.slug}`} className="inline-flex items-center justify-center min-h-11 min-w-11 px-2 text-sm underline">Edit</Link>
          <button onClick={() => remove(a)} className="inline-flex items-center justify-center min-h-11 min-w-11 px-2 text-sm text-danger underline">Delete</button>
        </>} />
      ))}</ul>
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </>
  );
};

const ReviewQueue = () => {
  const list = usePaged("/articles/review/");
  const [error, setError] = useState("");
  const setStatus = async (a, status) => {
    setError("");
    try { await api(`/articles/${a.slug}/`, { method: "PATCH", body: { status } }); list.reload(); }
    catch (e) { setError(e.message); }
  };
  if (list.loading) return <Loading />;
  if (list.error) return <ErrorBox error={list.error} onRetry={list.reload} />;
  return (
    <>
      <FormError>{error}</FormError>
      {list.items.length === 0 && <Empty>Nothing waiting for review.</Empty>}
      <ul>{list.items.map((a) => (
        <Row key={a.id} a={a} actions={<>
          <Link to={`/write/${a.slug}`} className="inline-flex items-center justify-center min-h-11 min-w-11 px-2 text-sm underline">Edit</Link>
          <Button onClick={() => setStatus(a, "published")} >Publish</Button>
          <Button variant="outline" onClick={() => setStatus(a, "draft")} >Send back</Button>
        </>} />
      ))}</ul>
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </>
  );
};

const Users = () => {
  const { user: me } = useAuth();
  const list = usePaged("/users/");
  const [error, setError] = useState("");
  const change = async (u, role) => {
    setError("");
    try { await api(`/users/${u.id}/role/`, { method: "PATCH", body: { role } }); list.reload(); }
    catch (e) { setError(e.message); }
  };
  if (list.loading) return <Loading />;
  if (list.error) return <ErrorBox error={list.error} onRetry={list.reload} />;
  return (
    <>
      <FormError>{error}</FormError>
      <ul>{list.items.map((u) => (
        <li key={u.id} className="border-t border-[var(--border)] py-3 flex flex-wrap items-center justify-between gap-3">
          <div><p className="font-semibold text-fg">{u.name}</p><p className="text-xs text-muted">{u.email} · joined {fmtDate(u.created_at)}</p></div>
          <select aria-label={`Role for ${u.name}`} value={u.role} disabled={u.id === me.id} onChange={(e) => change(u, e.target.value)} className="min-h-11 rounded-lg border border-control bg-surface text-fg px-3 text-base">
            <option value="VIEWER">Viewer</option><option value="AUTHOR">Author</option><option value="EDITOR">Editor</option><option value="CHIEF_ED">Chief editor</option>
          </select>
        </li>
      ))}</ul>
      <LoadMore data={list} onMore={list.more} busy={list.busy} />
    </>
  );
};

const DashboardPage = () => {
  const { isEditor, isChief } = useAuth();
  const [tab, setTab] = useState("mine");
  const tabs = [["mine", "My articles"], ...(isEditor ? [["review", "Review queue"]] : []), ...(isChief ? [["users", "Users & roles"]] : [])];
  return (
    <Page>
      <div className="flex items-end justify-between flex-wrap gap-3">
        <PageTitle kicker="Newsroom">Dashboard</PageTitle>
        <Link to="/write" className="mb-8 inline-flex items-center justify-center min-h-11 px-5 rounded-full text-sm font-semibold text-on-primary bg-primary-500 hover:bg-primary-400">New article</Link>
      </div>
      <ChipRow label="Dashboard sections" role="tablist">
        {tabs.map(([k, label]) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)} className={chipClass(tab === k, true)}>{label}</button>
        ))}
      </ChipRow>
      {tab === "mine" && <MyArticles />}
      {tab === "review" && <ReviewQueue />}
      {tab === "users" && <Users />}
    </Page>
  );
};

export default DashboardPage;
