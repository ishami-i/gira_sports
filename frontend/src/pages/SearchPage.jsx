import { Link, useSearchParams } from "react-router-dom";
import { useFetch } from "../lib/useFetch";
import { ArticleCard, Empty, ErrorBox, Loading, Page, PageTitle } from "../components/ui";

const SearchPage = () => {
  const [params] = useSearchParams();
  const q = (params.get("q") || "").trim();
  const { data, error, loading, reload } = useFetch(`/search/?q=${encodeURIComponent(q)}`, { enabled: q.length >= 2 });
  return (
    <Page>
      <PageTitle kicker="Search">{q ? `Results for “${q}”` : "Search"}</PageTitle>
      {q.length < 2 ? <Empty>Type at least two characters to search.</Empty> :
        loading ? <Loading /> : error ? <ErrorBox error={error} onRetry={reload} /> :
        !data.articles.length && !data.blog.length && !data.forum.length ? <Empty>Nothing matched “{q}”.</Empty> : (
          <div className="space-y-12">
            {data.articles.length > 0 && <section><h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-4">Articles</h2><div className="grid gap-8 md:grid-cols-3">{data.articles.map((a) => <ArticleCard key={a.id} a={a} />)}</div></section>}
            {data.blog.length > 0 && <section><h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-4">Community posts</h2><ul>{data.blog.map((p) => <li key={p.id}><Link className="block py-2.5 font-serif text-lg hover:underline" to={`/blog/community/${p.slug}`}>{p.title}</Link></li>)}</ul></section>}
            {data.forum.length > 0 && <section><h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-4">Forum threads</h2><ul>{data.forum.map((t) => <li key={t.id}><Link className="block py-2.5 font-serif text-lg hover:underline" to={`/forums/${t.id}`}>{t.title}</Link></li>)}</ul></section>}
          </div>
        )}
    </Page>
  );
};

export default SearchPage;
