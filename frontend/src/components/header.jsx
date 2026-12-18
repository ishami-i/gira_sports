import { useEffect, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import logo from "../assets/logo.png";
import "../styles/header.css";
import { useAuth } from "../lib/AuthContext";
import { useTheme } from "../lib/theme";

const NAV_LINKS = [
    { to: "/home", label: "Home" },
    { to: "/scores", label: "Scores & Fixtures" },
    { to: "/watch", label: "Watch" },
    { to: "/blog", label: "Blog" },
    { to: "/forums", label: "Forums" },
];

const Header = () => {
    const location = useLocation();
    // The menu is open only for the page it was opened on, so any navigation closes it.
    const [openKey, setOpenKey] = useState(null);
    const isOpen = openKey === location.key;
    const setIsOpen = (v) => setOpenKey(v ? location.key : null);
    const [query, setQuery] = useState("");
    const navigate = useNavigate();
    const { user, logout, canWrite } = useAuth();
    const { theme, toggle } = useTheme();

    const closeMenu = () => setIsOpen(false);

    // Escape closes the dropdown.
    useEffect(() => {
        if (!isOpen) return;
        const onKey = (e) => e.key === "Escape" && setOpenKey(null);
        document.addEventListener("keydown", onKey);
        return () => document.removeEventListener("keydown", onKey);
    }, [isOpen]);

    const onSearch = (e) => {
        e.preventDefault();
        const q = query.trim();
        if (q) { navigate(`/search?q=${encodeURIComponent(q)}`); setIsOpen(false); }
    };

    const links = [
        ...NAV_LINKS,
        ...(canWrite ? [{ to: "/dashboard", label: "Dashboard" }] : []),
        ...(user ? [] : [{ to: "/login", label: "Sign in" }]),
    ];

    return (
        <header className="header">
            <Link to="/home" className="logo-link" onClick={closeMenu}>
                <img src={logo} alt="Gira Sports" className="logo" />
            </Link>

            <form className="search-container" onSubmit={onSearch} role="search">
                <input
                    type="search"
                    placeholder="Search..."
                    aria-label="Search"
                    className="search-input"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                />
            </form>

            <nav id="site-nav" aria-label="Main" className={`nav ${isOpen ? "open" : ""}`}>
                <ul className="nav-list">
                    <li className="mobile-search">
                        <form onSubmit={onSearch} role="search">
                            <input
                                type="search"
                                placeholder="Search..."
                                aria-label="Search"
                                className="search-input"
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                            />
                        </form>
                    </li>
                    {links.map(({ to, label }) => (
                        <li className="nav-item" key={to}>
                            <NavLink to={to} onClick={closeMenu} className={({ isActive }) => (isActive ? "active" : undefined)}>
                                {label}
                            </NavLink>
                        </li>
                    ))}
                    {user && (
                        <li className="nav-item">
                            <a href="/home" onClick={(e) => { e.preventDefault(); closeMenu(); logout().then(() => navigate("/home")); }}>
                                Sign out
                            </a>
                        </li>
                    )}
                </ul>
            </nav>

            <button type="button" className="theme-toggle" onClick={toggle} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`} title="Toggle theme">
                {theme === "dark" ? "\u2600" : "\u263E"}
            </button>

            <button type="button" className="burger-menu" onClick={() => setIsOpen(!isOpen)} aria-label="Toggle navigation" aria-expanded={isOpen} aria-controls="site-nav">
                <span className={`bar ${isOpen ? "transform-top" : ""}`}></span>
                <span className={`bar ${isOpen ? "transform-middle" : ""}`}></span>
                <span className={`bar ${isOpen ? "transform-bottom" : ""}`}></span>
            </button>
        </header>
    );
};

export default Header;
