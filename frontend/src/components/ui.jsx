import { Link } from "react-router-dom";
import { fmtDate } from "../lib/api";

export const Kicker = ({ children }) => (
  <span className="text-xs font-bold uppercase tracking-widest text-[var(--accent)]">{children}</span>
);

export const Loading = ({ label = "Loading…" }) => (
  <p className="text-center text-muted py-16" role="status">{label}</p>
);

export const ErrorBox = ({ error, onRetry }) => (
  <div className="text-center py-16" role="alert">
    <p className="text-muted">{error?.message || "Something went wrong."}</p>
    {onRetry && (
      <button onClick={onRetry} className="mt-4 min-h-11 px-5 rounded-full text-sm font-semibold border border-control hover:border-fg">
        Try again
      </button>
    )}
  </div>
);

export const Empty = ({ children }) => <p className="text-center text-muted py-12">{children}</p>;

export const Page = ({ children, narrow = false }) => (
  <div className={`w-full mx-auto px-4 sm:px-6 py-8 sm:py-10 ${narrow ? "max-w-xl" : "max-w-5xl"}`}>{children}</div>
);

export const PageTitle = ({ kicker = "Gira Sports", children }) => (
  <div className="mb-8">
    <Kicker>{kicker}</Kicker>
    <h1 className="mt-2 font-serif text-3xl md:text-4xl font-bold text-fg !m-0 !mt-2 break-words">{children}</h1>
  </div>
);

export const Button = ({ variant = "solid", className = "", ...props }) => (
  <button
    {...props}
    className={`inline-flex items-center justify-center min-h-11 px-5 py-2.5 rounded-full text-sm font-semibold transition-colors disabled:opacity-50 ${
      variant === "solid"
        ? "text-on-primary bg-primary-500 hover:bg-primary-400"
        : "text-text-800 border border-control hover:border-control"
    } ${className}`}
  />
);

export const Field = ({ label, error, ...props }) => (
  <label className="block mb-4 text-sm font-semibold text-text-800">
    {label}
    <input {...props} className="mt-1 block w-full min-h-11 rounded-lg border border-control px-3 py-2 text-base font-normal text-fg focus:outline-none focus:border-fg" />
    {error && <span className="text-danger font-normal">{error}</span>}
  </label>
);

export const FormError = ({ children }) =>
  children ? <p role="alert" className="mb-4 rounded-lg bg-danger-bg border border-danger-border text-danger-text text-sm px-3 py-2">{children}</p> : null;

export const ArticleCard = ({ a }) => (
  <Link to={`/blog/${a.slug}`} className="group block min-w-0 border-t border-[var(--border)] pt-5">
    <Kicker>{a.category_name}</Kicker>
    <h3 className="mt-2 font-serif text-xl font-bold text-fg leading-snug group-hover:underline">{a.title}</h3>
    {a.summary && <p className="mt-2 text-sm text-muted">{a.summary}</p>}
    <p className="mt-2 text-xs text-muted">{a.author_name} · {fmtDate(a.published_at)}</p>
  </Link>
);

export const Paragraphs = ({ text }) =>
  text.split(/\n{2,}/).filter(Boolean).map((p, i) => <p key={i}>{p}</p>);

export const LoadMore = ({ data, onMore, busy }) =>
  data?.next ? (
    <div className="text-center mt-8">
      <Button variant="outline" onClick={onMore} disabled={busy}>{busy ? "Loading…" : "Load more"}</Button>
    </div>
  ) : null;

export const ChipRow = ({ children, label, role = "group" }) => (
  <div role={role} aria-label={label} className="-mx-4 sm:mx-0 px-4 sm:px-0 mb-8 flex gap-2 overflow-x-auto sm:flex-wrap sm:overflow-visible pb-1">
    {children}
  </div>
);
