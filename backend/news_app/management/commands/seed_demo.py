from django.core.management.base import BaseCommand
from django.utils import timezone

from news_app.models import Article, BlogPost, Category, ForumPost, User
from news_app.utils.slug_generator import unique_slug

CATEGORIES = ["Match Report", "Transfer News", "Analysis", "Fixtures", "Scores"]


class Command(BaseCommand):
    help = "Create default categories, a chief editor account and a few demo posts."

    def add_arguments(self, parser):
        parser.add_argument("--email", default="chief@gira.local")
        parser.add_argument("--password", default="ChangeMe-123")

    def handle(self, *args, **o):
        cats = {}
        for name in CATEGORIES:
            cats[name], _ = Category.objects.get_or_create(
                name=name, defaults={"slug": unique_slug(Category, name, max_length=60)}
            )
        chief, created = User.objects.get_or_create(
            email=o["email"],
            defaults={"name": "Chief Editor", "phone_number": "+250700000000",
                      "role": User.Role.CHIEF_EDITOR, "is_staff": True, "is_superuser": True},
        )
        if created:
            chief.set_password(o["password"])
            chief.save()
        if not Article.objects.exists():
            for title, cat, summary, body in [
                ("Late strike sends Gira City through to the final", "Match Report",
                 "A stoppage-time header settled a tense semi-final on Saturday.",
                 "A stoppage-time header settled a tense semi-final on Saturday, sending Gira City through to their first cup final in six years.\n\nIt was a fitting end to a game that swung on fine margins throughout."),
                ("Three clubs circle as contract talks stall", "Transfer News",
                 "Sources close to the deal say a decision is expected this week.",
                 "Three clubs have registered interest as contract talks stall.\n\nA decision is expected this week."),
                ("How the back three finally clicked", "Analysis",
                 "A tactical breakdown of the shift that turned the season around.",
                 "The switch to a back three changed the shape of the whole side.\n\nHere is how it worked."),
            ]:
                Article.objects.create(
                    title=title, slug=unique_slug(Article, title), summary=summary, content=body,
                    status="published", published_at=timezone.now(), author=chief, category=cats[cat],
                )
        if not BlogPost.objects.exists():
            t = "Welcome to the Gira Sports blog"
            BlogPost.objects.create(title=t, slug=unique_slug(BlogPost, t), author=chief,
                                    content="Share your match thoughts and analysis here.", status="published")
        if not ForumPost.objects.exists():
            ForumPost.objects.create(title="Who is your player of the season?", author=chief,
                                     content="Tell us who has impressed you most and why.")
        self.stdout.write(self.style.SUCCESS(
            f"Seeded. Chief editor login: {o['email']} / {o['password']} (change it!)" if created
            else "Seeded (chief editor already existed)."))
