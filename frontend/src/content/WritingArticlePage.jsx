import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../lib/api";
import { useAuth } from "../lib/AuthContext";
import { useFetch } from "../lib/useFetch";

/** Textarea that grows with its content, so long headlines wrap instead of being clipped. */
const AutoTextarea = ({ value, ...props }) => {
  const ref = useRef(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const fit = () => { el.style.height = "auto"; el.style.height = `${el.scrollHeight}px`; };
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [value]);
  return <textarea ref={ref} rows={1} value={value} {...props} />;
};

const EditorialWritingLayout = () => {
  const { slug } = useParams(); // present when editing an existing article
  const navigate = useNavigate();
  const { isEditor } = useAuth();
  const categories = useFetch("/categories/");
  const [headline, setHeadline] = useState("");
  const [summary, setSummary] = useState("");
  const [category, setCategory] = useState("");
  const [bodyText, setBodyText] = useState("");
  const [wordCount, setWordCount] = useState(0);
  const [status, setStatus] = useState("draft");
  const [message, setMessage] = useState({ type: "", text: "" });
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(!slug);
  const [pane, setPane] = useState("write"); // phones/tablets: "write" or "preview" (desktop shows both)

  useEffect(() => {
    if (!slug) return;
    api(`/articles/${slug}/`)
      .then((a) => {
        setHeadline(a.title); setSummary(a.summary); setBodyText(a.content);
        setCategory(a.category_slug); setStatus(a.status);
        setWordCount(a.content.trim() ? a.content.trim().split(/\s+/).length : 0);
        setLoaded(true);
      })
      .catch((e) => setMessage({ type: "error", text: e.message }));
  }, [slug]);

  const save = async (nextStatus) => {
    setBusy(true); setMessage({ type: "", text: "" });
    try {
      const body = { title: headline, summary, content: bodyText, category, status: nextStatus };
      if (slug) await api(`/articles/${slug}/`, { method: "PATCH", body });
      else await api("/articles/", { method: "POST", body });
      navigate("/dashboard");
    } catch (e) {
      setMessage({ type: "error", text: e.message });
      setBusy(false);
    }
  };

  // Update text and automatically compute simple word metrics
  const handleTextChange = (e) => {
    const text = e.target.value;
    setBodyText(text);
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    setWordCount(words);
  };

  return (
    <div className="h-dvh flex flex-col bg-surface text-fg font-sans overflow-hidden">
      
      {/* 1. Global Editor Control Header */}
      <header className="border-b border-line bg-page px-3 sm:px-4 py-2 flex flex-wrap items-center justify-between gap-x-3 gap-y-1 shrink-0 select-none">
        <div className="flex items-center space-x-3">
          <span className="bg-primary-500 text-on-primary font-serif tracking-tighter text-sm font-black px-2 py-0.5 rounded">NC</span>
          <h1 className="text-xs font-bold uppercase tracking-wider text-muted !m-0">Newsroom Composer</h1>
        </div>
        <div className="flex flex-wrap items-center justify-end gap-1 sm:gap-2 ml-auto">
          <span className="hidden sm:inline text-xs text-muted mr-2 font-mono">{wordCount} words</span>
          <Link to="/dashboard" className="inline-flex items-center min-h-11 px-3 text-sm font-semibold text-muted hover:bg-surface rounded transition">Cancel</Link>
          <button disabled={busy || !loaded} onClick={() => save("draft")} className="inline-flex items-center min-h-11 px-3 text-sm font-semibold text-muted hover:bg-surface rounded transition disabled:opacity-50">Save draft</button>
          <button disabled={busy || !loaded} onClick={() => save(isEditor ? "published" : "pending")} className="inline-flex items-center min-h-11 px-4 text-sm font-bold text-on-primary bg-primary-500 hover:bg-primary-400 rounded shadow-sm transition disabled:opacity-50">
            {isEditor ? "Publish" : "Submit to edit"}
          </button>
        </div>
      </header>

      <div role="tablist" aria-label="Composer view" className="lg:hidden flex border-b border-line bg-page shrink-0">
        {["write", "preview"].map((p) => (
          <button key={p} role="tab" aria-selected={pane === p} onClick={() => setPane(p)}
            className={`flex-1 min-h-11 text-sm font-semibold capitalize border-b-2 ${pane === p ? "border-primary-500 text-fg" : "border-transparent text-muted"}`}>
            {p}{p === "write" && <span className="ml-2 font-mono text-xs text-muted">{wordCount}w</span>}
          </button>
        ))}
      </div>

      {/* Main Multi-Pane Workspace Container */}
      <div className="flex flex-1 overflow-hidden w-full">
        
        {/* 2. Left Rail: Formatting Utilities & Elements Toolbar */}
        <nav aria-label="Formatting" className="hidden md:flex w-16 border-r border-line bg-page flex-col items-center py-4 space-y-2 shrink-0 select-none">
          <button title="Bold text" className="min-w-11 min-h-11 p-2 text-muted hover:text-text-800 hover:bg-surface rounded-lg transition">
            <span className="font-bold text-sm">B</span>
          </button>
          <button title="Italic text" className="min-w-11 min-h-11 p-2 text-muted hover:text-text-800 hover:bg-surface rounded-lg transition">
            <span className="italic text-sm">I</span>
          </button>
          <button title="Insert Image block" className="min-w-11 min-h-11 p-2 text-muted hover:text-text-800 hover:bg-surface rounded-lg transition">
            <span className="text-xs block">📷</span>
          </button>
          <button title="Insert Blockquote" className="min-w-11 min-h-11 p-2 text-muted hover:text-text-800 hover:bg-surface rounded-lg transition">
            <span className="font-serif text-sm">“ ”</span>
          </button>
          <div className="w-8 border-b border-line my-2"></div>
          <button title="Layout Settings" className="min-w-11 min-h-11 p-2 text-muted hover:text-text-800 rounded-lg transition">
            <span className="text-sm">⚙️</span>
          </button>
        </nav>

        {/* 3. Center Column: Clean Writing Canvas */}
        <main className={`${pane === "preview" ? "hidden lg:flex" : "flex"} flex-1 min-w-0 bg-page overflow-y-auto px-4 sm:px-8 md:px-12 py-5 sm:py-10 justify-center border-r border-line`}>
          <div className="w-full max-w-2xl flex flex-col space-y-4 min-h-full">
            {/* Headline Entry Input */}
            <AutoTextarea
              placeholder="Type your working headline here..."
              value={headline}
              onChange={(e) => setHeadline(e.target.value.replace(/\n/g, " "))}
              aria-label="Headline"
              className="w-full min-h-11 shrink-0 resize-none overflow-hidden text-2xl sm:text-3xl font-serif font-black leading-tight border-none outline-none focus:ring-0 placeholder:text-muted p-0 text-fg bg-transparent"
            />
            {message.text && <p role="alert" className="text-sm text-danger-text bg-danger-bg border border-danger-border rounded px-3 py-2">{message.text}</p>}
            <div className="flex flex-wrap gap-3 shrink-0">
              <select aria-label="Category" value={category} onChange={(e) => setCategory(e.target.value)} className="min-h-11 border border-control bg-surface rounded-lg px-3 text-base text-text-800">
                <option value="">Choose category…</option>
                {categories.data?.map((c) => <option key={c.id} value={c.slug}>{c.name}</option>)}
              </select>
              {slug && <span className="text-xs text-muted self-center">Status: {status}</span>}
            </div>
            <AutoTextarea maxLength={300} placeholder="One-line summary (shown on cards)" value={summary} onChange={(e) => setSummary(e.target.value.replace(/\n/g, " "))} aria-label="Summary" className="w-full min-h-11 shrink-0 resize-none overflow-hidden text-base border-none outline-none focus:ring-0 placeholder:text-muted p-0 text-muted bg-transparent" />
            <hr className="border-line/40 shrink-0" />
            {/* Main Text Content Entry Canvas */}
            <textarea
              placeholder="Compose your article story. Use double returns to separate paragraphs. Check out the live typography preview layout instantly on your right..."
              value={bodyText}
              onChange={handleTextChange}
              aria-label="Article body" className="w-full flex-1 min-h-[45dvh] border-none outline-none focus:ring-0 font-serif text-base leading-relaxed text-text-800 placeholder:text-muted resize-none p-0 bg-transparent"
            />
          </div>
        </main>

        {/* 4. Right Rail: Live Drop-Cap Desktop Editorial Preview */}
        <aside className={`${pane === "preview" ? "block" : "hidden"} lg:block w-full lg:w-96 min-w-0 bg-surface overflow-y-auto p-4 sm:p-6 shrink-0 lg:shrink-0 flex-1 lg:flex-none`}>
          <h2 className="text-xs font-bold uppercase tracking-widest text-muted mb-3 block">Live Production Layout</h2>
          
          <div className="bg-page border border-line/60 rounded-lg p-5 shadow-sm min-h-[400px]">
            {/* Meta Tags */}
            <span className="inline-block border border-danger-border text-danger text-xs font-extrabold uppercase tracking-widest px-1.5 py-0.5 rounded mb-3">
              LIVE PREVIEW
            </span>

            {/* Dynamic Headline Render */}
            <h3 className="font-serif text-xl font-bold tracking-tight text-fg leading-tight mb-4 break-words">
              {headline || "Untitled Working Draft"}
            </h3>

            {/* Structured Article Preview Canvas with Drop-Cap Logic */}
            <div 
              className="
                font-serif text-sm leading-relaxed text-text-800 space-y-4 break-words whitespace-pre-wrap
                first-of-type:p:first-letter:text-5xl 
                first-of-type:p:first-letter:font-black 
                first-of-type:p:first-letter:font-sans 
                first-of-type:p:first-letter:float-left 
                first-of-type:p:first-letter:mr-2 
                first-of-type:p:first-letter:mt-0.5 
                first-of-type:p:first-letter:text-fg
                first-of-type:p:first-letter:leading-none
              "
            >
              {bodyText ? (
                bodyText.split("\n\n").map((paragraph, index) => <p key={index}>{paragraph}</p>)
              ) : (
                <p className="text-muted font-sans text-xs italic">Your editorial drop-cap typography layout generates instantly here as soon as text is provided into the central drafting column.</p>
              )}
            </div>
          </div>
        </aside>

      </div>
    </div>
  );
};

export default EditorialWritingLayout;