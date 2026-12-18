import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken, setToken } from "./api";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken()));

  useEffect(() => {
    if (!getToken()) return;
    api("/auth/me/")
      .then(setUser)
      .catch(() => setToken(null))
      .finally(() => setLoading(false));
  }, []);

  const finish = useCallback((data) => {
    setToken(data.token);
    setUser(data.user);
    return data.user;
  }, []);

  const login = useCallback(async (email, password) =>
    finish(await api("/auth/login/", { method: "POST", body: { email, password }, auth: false })), [finish]);

  const register = useCallback(async (fields) =>
    finish(await api("/auth/register/", { method: "POST", body: fields, auth: false })), [finish]);

  const logout = useCallback(async () => {
    try { await api("/auth/logout/", { method: "POST" }); } catch { /* token may already be invalid */ }
    setToken(null);
    setUser(null);
  }, []);

  const value = useMemo(() => ({
    user, loading, login, register, logout,
    canWrite: Boolean(user && ["AUTHOR", "EDITOR", "CHIEF_ED"].includes(user.role)),
    isEditor: Boolean(user && ["EDITOR", "CHIEF_ED"].includes(user.role)),
    isChief: user?.role === "CHIEF_ED",
  }), [user, loading, login, register, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext);
