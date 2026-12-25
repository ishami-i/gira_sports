import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../lib/api";
import { chipClass } from "../lib/chip";
import { useFetch, usePaged } from "../lib/useFetch";
import { ChipRow, Empty, ErrorBox, Loading, LoadMore, Page, PageTitle } from "../components/ui";

// The server syncs every 6 hours; this only notices when that has happened.
const CHECK_EVERY = 5 * 60 * 1000;
const NOT_PLAYING = ["NS", "TBD", "PST", "CANC", "ABD", "FT", "AET", "PEN", "AWD", "WO"];

const fmtKickoff = (iso) =>
  new Date(iso).toLocaleString(undefined, { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });

function statusText(m) {
  if (m.status_short === "NS") return new Date(m.date) < new Date() ? "Awaiting update" : "Not started";
  if (!NOT_PLAYING.includes(m.status_short)) return `${m.status_long} at last update${m.elapsed ? ` (${m.elapsed}')` : ""}`;
  return m.status_long;
}

const Team = ({ team, goals }) => (
  <div className="flex items-center gap-3 min-w-0">
    {team.logo && <img src={team.logo} alt="" loading="lazy" className="w-6 h-6 object-contain" />}
    <span className="flex-1 min-w-0 truncate font-semibold text-fg">{team.name}</span>
    <span className="text-lg font-bold text-fg tabular-nums">{goals ?? "–"}</span>
  </div>
);

const Lineups = ({ id }) => {
  const { data, error, loading, reload } = useFetch(`/fixtures/${id}/lineups/`);
  if (loading) return <Loading label="Loading lineups…" />;
  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data.results.length) return <Empty>Lineups aren't available for this match yet.</Empty>;
  return (
    <div className="mt-4 grid gap-6 sm:grid-cols-2">
      {data.results.map((l) => (
        <div key={l.id} className="min-w-0">
          <h3 className="font-serif text-h5 font-bold text-fg">{l.team.name}</h3>
          <p className="text-xs text-muted">{[l.formation, l.coach_name && `Coach: ${l.coach_name}`].filter(Boolean).join(" · ")}</p>
          {[["Starting XI", true], ["Substitutes", false]].map(([label, starting]) => (
            <div key={label} className="mt-3">
              <h4 className="text-xs font-bold uppercase tracking-widest text-muted">{label}</h4>
              <ul className="mt-1 text-sm text-fg">
                {l.players.filter((p) => p.is_starting === starting).map((p) => (
                  <li key={p.id} className="flex gap-3 py-1">
                    <span className="w-6 text-right text-muted tabular-nums">{p.number}</span>
                    <span className="flex-1 min-w-0 truncate">{p.name}</span>
                    <span className="text-muted">{p.position}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
};

const Match = ({ m }) => {
  const [open, setOpen] = useState(false);
  return (
    <li className={`min-w-0 border-t border-[var(--border)] py-4 ${open ? "md:col-span-2" : ""}`}>
      <p className="mb-2 text-xs text-muted">{m.league} · {fmtKickoff(m.date)} · {statusText(m)}</p>
      <Team team={m.home_team} goals={m.home_goals} />
      <Team team={m.away_team} goals={m.away_goals} />
      <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} className="mt-1 min-h-11 text-sm font-semibold text-muted underline">
        {open ? "Hide lineups" : "Lineups"}
      </button>
      {open && <Lineups id={m.external_id} />}
    </li>
  );
};

const ScoresPage = () => {
  const [params, setParams] = useSearchParams();
  const view = ["upcoming", "results"].includes(params.get("view")) ? params.get("view") : "all";
  const list = usePaged(`/fixtures/?view=${view}&page_size=50`);
  const { reload } = list;
  const [synced, setSynced] = useState(null);

  // Reload the list when the database has been refreshed since we last looked.
  useEffect(() => {
    let cancelled = false;
    let seen;
    const check = () => {
      if (document.hidden) return;
      api(`/fixtures/?view=${view}&page_size=1`)
        .then((d) => {
          if (cancelled) return;
          setSynced(d.last_synced);
          if (seen !== undefined && seen !== d.last_synced) reload();
          seen = d.last_synced;
        })
        .catch(() => {});
    };
    check();
    const timer = setInterval(check, CHECK_EVERY);
    document.addEventListener("visibilitychange", check);
    return () => {
      cancelled = true;
      clearInterval(timer);
      document.removeEventListener("visibilitychange", check);
    };
    // reload only bumps a counter, so it is safe to leave out
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [view]);

  return (
    <Page>
      <PageTitle>Scores &amp; Fixtures</PageTitle>
      <ChipRow label="Matches">
        {[["all", "All"], ["upcoming", "Fixtures"], ["results", "Results"]].map(([key, label]) => (
          <button key={key} type="button" aria-pressed={view === key} className={chipClass(view === key)} onClick={() => setParams(key === "all" ? {} : { view: key })}>
            {label}
          </button>
        ))}
      </ChipRow>
      {synced && <p className="mb-4 text-xs text-muted">Scores last updated {fmtKickoff(synced)}. Refreshed every 6 hours.</p>}
      {list.loading ? <Loading /> : list.error && !list.items.length ? <ErrorBox error={list.error} onRetry={list.reload} /> :
        !list.items.length ? <Empty>{{ all: "No matches in the database yet.", upcoming: "No upcoming fixtures yet.", results: "No results yet." }[view]}</Empty> : (
          <>
            <ul className="grid md:grid-cols-2 md:gap-x-10">{list.items.map((m) => <Match key={m.external_id} m={m} />)}</ul>
            <LoadMore data={list} onMore={list.more} busy={list.busy} />
          </>
        )}
    </Page>
  );
};

export default ScoresPage;