import { Link } from "react-router-dom";
import { useFetch } from "../lib/useFetch";
import { ArticleCard, ErrorBox, Loading, Empty } from "../components/ui";

const HomePage = () => {
  const latest = useFetch("/articles/?page_size=6");
  const trending = useFetch("/articles/trending/");

  return (
    <div className="w-full">
      <section className="border-b border-[var(--border)]">
        <div className="max-w-5xl mx-auto px-6 py-16 md:py-24 text-center">
          <span className="inline-block text-xs font-bold uppercase tracking-widest text-[var(--accent)] mb-4">Gira Sports</span>
          <h1 className="font-serif text-4xl md:text-6xl font-bold tracking-tight text-fg leading-tight max-w-3xl mx-auto">
            The whole match, told properly.
          </h1>
          <p className="mt-5 text-lg text-muted max-w-xl mx-auto">
            Scores, fixtures, and reporting worth reading — updated as the action happens.
          </p>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <Link to="/blog" className="inline-flex items-center justify-center min-h-11 px-5 rounded-full text-sm font-semibold text-on-primary bg-primary-500 hover:bg-primary-400 transition-colors">
              Read the latest
            </Link>
            <Link to="/watch" className="inline-flex items-center justify-center min-h-11 px-5 rounded-full text-sm font-semibold text-text-800 border border-control hover:border-fg transition-colors">
              Watch highlights
            </Link>
          </div>
        </div>
      </section>

      <section className="max-w-5xl mx-auto px-6 py-14 w-full">
        <h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-6">Top Stories</h2>
        {latest.loading ? <Loading /> : latest.error ? <ErrorBox error={latest.error} onRetry={latest.reload} /> :
          latest.data.results.length === 0 ? <Empty>No stories published yet.</Empty> : (
            <div className="grid gap-8 md:grid-cols-3">
              {latest.data.results.map((a) => <ArticleCard key={a.id} a={a} />)}
            </div>
          )}
      </section>

      {trending.data?.length > 0 && (
        <section className="max-w-5xl mx-auto px-6 pb-14 w-full">
          <h2 className="text-sm font-bold uppercase tracking-widest text-muted mb-6">Most read</h2>
          <ol className="space-y-3">
            {trending.data.map((a, i) => (
              <li key={a.id} className="flex gap-4 items-baseline">
                <span className="font-serif text-2xl font-bold text-muted/50 w-8">{i + 1}</span>
                <Link to={`/blog/${a.slug}`} className="block py-2.5 font-serif text-lg text-fg hover:underline">{a.title}</Link>
              </li>
            ))}
          </ol>
        </section>
      )}
    </div>
  );
};

export default HomePage;
