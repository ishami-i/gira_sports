import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../lib/AuthContext";
import { Button, Field, FormError, Loading, Page, PageTitle } from "../components/ui";

const useAfterAuth = () => {
  const { state } = useLocation();
  return state?.from || "/home";
};

export const LoginPage = () => {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const from = useAfterAuth();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (user) return <Navigate to={from} replace />;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try { await login(form.email, form.password); navigate(from, { replace: true }); }
    catch (err) { setError(err.message); setBusy(false); }
  };

  return (
    <Page narrow>
      <PageTitle kicker="Welcome back">Sign in</PageTitle>
      <form onSubmit={submit}>
        <FormError>{error}</FormError>
        <Field label="Email" type="email" autoComplete="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <Field label="Password" type="password" autoComplete="current-password" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        <Button disabled={busy} className="w-full sm:w-auto">{busy ? "Signing in…" : "Sign in"}</Button>
      </form>
      <p className="mt-6 text-sm text-muted">New here? <Link to="/register" state={{ from }} className="underline">Create an account</Link></p>
    </Page>
  );
};

export const RegisterPage = () => {
  const { user, register } = useAuth();
  const navigate = useNavigate();
  const from = useAfterAuth();
  const [form, setForm] = useState({ name: "", email: "", phone_number: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (user) return <Navigate to={from} replace />;
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try { await register(form); navigate(from, { replace: true }); }
    catch (err) { setError(err.message); setBusy(false); }
  };

  return (
    <Page narrow>
      <PageTitle kicker="Join Gira Sports">Create an account</PageTitle>
      <form onSubmit={submit}>
        <FormError>{error}</FormError>
        <Field label="Full name" autoComplete="name" required value={form.name} onChange={set("name")} />
        <Field label="Email" type="email" autoComplete="email" required value={form.email} onChange={set("email")} />
        <Field label="Phone number" type="tel" autoComplete="tel" placeholder="+250788123456" required value={form.phone_number} onChange={set("phone_number")} />
        <Field label="Password (8+ characters)" type="password" autoComplete="new-password" minLength={8} required value={form.password} onChange={set("password")} />
        <Button disabled={busy} className="w-full sm:w-auto">{busy ? "Creating…" : "Create account"}</Button>
      </form>
      <p className="mt-6 text-sm text-muted">Already registered? <Link to="/login" className="underline">Sign in</Link></p>
    </Page>
  );
};

/** Wrap routes that need a signed-in user (optionally with a role check). */
export const RequireAuth = ({ children, allow }) => {
  const { user, loading, canWrite, isEditor, isChief } = useAuth();
  const location = useLocation();
  if (loading) return <Loading />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  const ok = { writer: canWrite, editor: isEditor, chief: isChief }[allow] ?? true;
  if (!ok) return (
    <Page narrow><PageTitle kicker="Restricted">Not available</PageTitle><p className="text-muted">Your account doesn't have access to this page.</p></Page>
  );
  return children;
};
