from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.serializers import ArticleListSerializer, BlogPostSerializer, ForumPostSerializer
from news_app.services import search_service


class SearchView(APIView):
    """GET /search/?q=<text> -> matching articles, blog posts and forum threads."""
    permission_classes = [AllowAny]

    def get(self, request):
        q = search_service.clean_query(request.query_params.get("q"))
        return Response({
            "query": q,
            "articles": ArticleListSerializer(search_service.search_articles(q), many=True).data,
            "blog": BlogPostSerializer(search_service.search_blog_posts(q), many=True).data,
            "forum": ForumPostSerializer(search_service.search_forum_posts(q), many=True).data,
        })
