import { useState } from "react";
import { fmtDate } from "../lib/api";
import { useFetch } from "../lib/useFetch";
import { Empty, ErrorBox, Loading, Page, PageTitle } from "../components/ui";

const WatchPage = () => {
  const { data, error, loading, reload } = useFetch("/videos/");
  const [playing, setPlaying] = useState(null);
  return (
    <Page>
      <PageTitle>Watch</PageTitle>
      {loading ? <Loading /> : error ? <ErrorBox error={error} onRetry={reload} /> :
        !data.configured ? <Empty>Highlights aren't connected yet.</Empty> :
        data.results.length === 0 ? <Empty>No videos available right now.</Empty> : (
          <>
            {playing && (
              <div className="mb-8 mx-auto aspect-video w-full max-w-[calc(80dvh*16/9)]">
                <iframe className="w-full h-full rounded-lg" src={`https://www.youtube-nocookie.com/embed/${playing}?autoplay=1`} title="Video player" allow="autoplay; encrypted-media; fullscreen" allowFullScreen />
              </div>
            )}
            <div className="grid gap-6 sm:grid-cols-2 md:grid-cols-3">
              {data.results.map((v) => (
                <button key={v.id} onClick={() => { setPlaying(v.id); window.scrollTo({ top: 0, behavior: "smooth" }); }} className="text-left group">
                  <img src={v.thumbnail} alt="" loading="lazy" className="w-full aspect-video object-cover rounded-lg" />
                  <h3 className="mt-2 font-semibold text-fg group-hover:underline">{v.title}</h3>
                  <p className="text-xs text-muted">{fmtDate(v.published_at)}</p>
                </button>
              ))}
            </div>
          </>
        )}
    </Page>
  );
};

export default WatchPage;
