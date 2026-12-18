from rest_framework.test import APITestCase

from news_app.models import Article, Category, User


def make_user(email, role=User.Role.VIEWER, n=[0]):
    n[0] += 1
    return User.objects.create_user(email=email, password="Passw0rd!x", name="Test User",
                                    phone_number=f"+25078000{n[0]:04d}", role=role)


class AuthTests(APITestCase):
    def test_register_login_me(self):
        r = self.client.post("/api/v1/auth/register/", {
            "name": "Amara Ngoy", "email": "A@x.com", "phone_number": "+250788123456", "password": "Passw0rd!x"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["user"]["role"], "VIEWER")
        r = self.client.post("/api/v1/auth/login/", {"email": "a@x.com", "password": "Passw0rd!x"})
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {r.data['token']}")
        self.assertEqual(self.client.get("/api/v1/auth/me/").data["email"], "a@x.com")

    def test_cannot_self_assign_role(self):
        r = self.client.post("/api/v1/auth/register/", {
            "name": "Sneaky", "email": "s@x.com", "phone_number": "+250788123457",
            "password": "Passw0rd!x", "role": "CHIEF_ED"})
        self.assertEqual(r.data["user"]["role"], "VIEWER")

    def test_bad_login(self):
        make_user("b@x.com")
        self.assertEqual(self.client.post("/api/v1/auth/login/", {"email": "b@x.com", "password": "no"}).status_code, 400)


class ArticleTests(APITestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Analysis", slug="analysis")
        self.viewer = make_user("v@x.com")
        self.author = make_user("a@x.com", User.Role.AUTHOR)
        self.editor = make_user("e@x.com", User.Role.EDITOR)
        self.chief = make_user("c@x.com", User.Role.CHIEF_EDITOR)
        self.payload = {"title": "A fine headline", "content": "x" * 40, "category": "analysis"}

    def login(self, user):
        self.client.force_authenticate(user)

    def test_viewer_cannot_write(self):
        self.login(self.viewer)
        self.assertEqual(self.client.post("/api/v1/articles/", self.payload).status_code, 403)

    def test_author_draft_then_submit_but_not_publish(self):
        self.login(self.author)
        r = self.client.post("/api/v1/articles/", self.payload)
        self.assertEqual(r.status_code, 201, r.data)
        slug = r.data["slug"]
        self.assertEqual(r.data["status"], "draft")
        self.assertEqual(self.client.patch(f"/api/v1/articles/{slug}/", {"status": "pending"}).status_code, 200)
        self.assertEqual(self.client.patch(f"/api/v1/articles/{slug}/", {"status": "published"}).status_code, 400)

    def test_drafts_hidden_publicly_editor_publishes(self):
        self.login(self.author)
        slug = self.client.post("/api/v1/articles/", {**self.payload, "status": "pending"}).data["slug"]
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(f"/api/v1/articles/{slug}/").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/articles/").data["count"], 0)
        self.login(self.editor)
        self.assertEqual(self.client.get("/api/v1/articles/review/").data["count"], 1)
        r = self.client.patch(f"/api/v1/articles/{slug}/", {"status": "published"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertIsNotNone(Article.objects.get(slug=slug).published_at)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/v1/articles/").data["count"], 1)

    def test_other_author_cannot_edit(self):
        self.login(self.author)
        slug = self.client.post("/api/v1/articles/", self.payload).data["slug"]
        other = make_user("a2@x.com", User.Role.AUTHOR)
        self.login(other)
        # someone else's draft is invisible (404); once published it is visible but still not editable (403)
        self.assertEqual(self.client.patch(f"/api/v1/articles/{slug}/", {"title": "Hijacked title"}).status_code, 404)
        Article.objects.filter(slug=slug).update(status="published")
        self.assertEqual(self.client.patch(f"/api/v1/articles/{slug}/", {"title": "Hijacked title"}).status_code, 403)
        self.login(self.chief)
        self.assertEqual(self.client.delete(f"/api/v1/articles/{slug}/").status_code, 204)

    def test_views_comments_search(self):
        self.login(self.chief)
        slug = self.client.post("/api/v1/articles/", {**self.payload, "status": "published"}).data["slug"]
        self.client.force_authenticate(None)
        self.client.post(f"/api/v1/articles/{slug}/view/")
        self.assertEqual(Article.objects.get(slug=slug).views, 1)
        self.assertEqual(self.client.post(f"/api/v1/articles/{slug}/comments/", {"content": "hi"}).status_code, 401)
        self.login(self.viewer)
        self.assertEqual(self.client.post(f"/api/v1/articles/{slug}/comments/", {"content": "Great"}).status_code, 201)
        self.assertEqual(self.client.get(f"/api/v1/articles/{slug}/comments/").data["count"], 1)
        self.assertEqual(len(self.client.get("/api/v1/search/?q=fine").data["articles"]), 1)
        self.assertEqual(len(self.client.get("/api/v1/search/?q=a").data["articles"]), 0)


class CommunityTests(APITestCase):
    def test_viewer_blog_forum_and_role_management(self):
        v = make_user("v@x.com"); chief = make_user("c@x.com", User.Role.CHIEF_EDITOR)
        self.client.force_authenticate(v)
        r = self.client.post("/api/v1/blog/", {"title": "My take", "content": "Long enough text"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(self.client.get(f"/api/v1/blog/{r.data['slug']}/").status_code, 200)
        f = self.client.post("/api/v1/forum/", {"title": "Thread", "content": "Body"})
        self.assertEqual(self.client.post(f"/api/v1/forum/{f.data['id']}/replies/", {"content": "reply"}).status_code, 201)
        self.assertEqual(self.client.get("/api/v1/users/").status_code, 403)
        self.client.force_authenticate(chief)
        self.assertEqual(self.client.patch(f"/api/v1/users/{v.id}/role/", {"role": "AUTHOR"}).data["role"], "AUTHOR")
        self.assertEqual(self.client.patch(f"/api/v1/users/{chief.id}/role/", {"role": "VIEWER"}).status_code, 400)
