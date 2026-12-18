import { Link } from "react-router-dom";

const Footer = () => {
  return (
    <footer className="border-t border-[var(--border)] mt-auto">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-4 sm:py-6 flex flex-col sm:flex-row items-center justify-between gap-1 sm:gap-3 text-sm text-[var(--text)]">
        <p>&copy; {new Date().getFullYear()} Gira Sports. All rights reserved.</p>
        <nav aria-label="Legal" className="flex flex-wrap items-center justify-center gap-x-5">
          <Link to="/privacy" className="inline-flex items-center min-h-11 hover:text-[var(--accent)] transition-colors">Privacy Policy</Link>
          <Link to="/terms" className="inline-flex items-center min-h-11 hover:text-[var(--accent)] transition-colors">Terms of Service</Link>
          <Link to="/contact" className="inline-flex items-center min-h-11 hover:text-[var(--accent)] transition-colors">Contact Us</Link>
        </nav>
      </div>
    </footer>
  );
};

export default Footer;