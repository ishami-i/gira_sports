import { useEffect } from "react";
import { useParams } from "react-router-dom";
import { api, fmtDate } from "../lib/api";
import { useFetch } from "../lib/useFetch";
import { ErrorBox, Loading, Page, Paragraphs, Kicker } from "../components/ui";

const CommunityPostPage = () => {
  const { slug } = useParams();
  const { data: p, error, loading, reload } = useFetch(`/blog/${slug}/`);
  useEffect(() => {
    const key = `viewed:blog:${slug}`;
    if (p && !sessionStorage.getItem(key)) {
      sessionStorage.setItem(key, "1");
      api(`/blog/${slug}/view/`, { method: "POST", auth: false }).catch(() => {});
    }
  }, [p, slug]);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error.status === 404 ? { message: "We couldn't find that post." } : error} onRetry={error.status === 404 ? undefined : reload} />;
  return (
    <Page narrow>
      <Kicker>Community</Kicker>
      <h1 className="font-serif text-3xl md:text-4xl font-bold text-fg !mt-2">{p.title}</h1>
      <p className="text-sm text-muted mb-8">{p.author_name} · {fmtDate(p.created_at)}</p>
      <div className="font-serif text-lg leading-relaxed text-text-800 space-y-5"><Paragraphs text={p.content} /></div>
    </Page>
  );
};

export default CommunityPostPage;
