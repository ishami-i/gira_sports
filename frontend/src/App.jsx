import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './lib/AuthContext'
import SiteLayout from './layouts/siteLayout'
import HomePage from './content/HomePage'
import PlaceholderPage from './content/PlaceholderPage'
import ArticlePage from './content/ArticlePage'
import EditorialWritingLayout from './content/WritingArticlePage'
import BlogPage from './pages/BlogPage'
import CommunityPostPage from './pages/CommunityPostPage'
import ForumsPage from './pages/ForumsPage'
import ForumThreadPage from './pages/ForumThreadPage'
import WatchPage from './pages/WatchPage'
import SearchPage from './pages/SearchPage'
import DashboardPage from './pages/DashboardPage'
import NotFoundPage from './pages/NotFoundPage'
import { PrivacyPage, TermsPage, ContactPage } from './pages/LegalPages'
import { LoginPage, RegisterPage, RequireAuth } from './pages/AuthPages'

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Full-bleed composer, no header/footer chrome */}
          <Route path="/write" element={<RequireAuth allow="writer"><EditorialWritingLayout /></RequireAuth>} />
          <Route path="/write/:slug" element={<RequireAuth allow="writer"><EditorialWritingLayout /></RequireAuth>} />

          <Route element={<SiteLayout />}>
            <Route index element={<Navigate to="/home" replace />} />
            <Route path="/home" element={<HomePage />} />
            <Route path="/scores" element={<PlaceholderPage title="Scores & Fixtures" description="Live scores and upcoming fixtures land here soon." />} />
            <Route path="/watch" element={<WatchPage />} />
            <Route path="/blog" element={<BlogPage />} />
            <Route path="/blog/community" element={<BlogPage community />} />
            <Route path="/blog/community/:slug" element={<CommunityPostPage />} />
            <Route path="/blog/:slug" element={<ArticlePage />} />
            <Route path="/forums" element={<ForumsPage />} />
            <Route path="/forums/:id" element={<ForumThreadPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/dashboard" element={<RequireAuth allow="writer"><DashboardPage /></RequireAuth>} />
            <Route path="/privacy" element={<PrivacyPage />} />
            <Route path="/terms" element={<TermsPage />} />
            <Route path="/contact" element={<ContactPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}

export default App
