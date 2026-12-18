from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.services import youtube_service


class VideoListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            "configured": youtube_service.is_configured(),
            "results": youtube_service.latest_videos(),
        })
