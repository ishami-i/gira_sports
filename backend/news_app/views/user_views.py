from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.models import User
from news_app.permissions import IsChiefEditor
from news_app.serializers import RoleSerializer, UserSerializer
from news_app.services.user_service import set_user_role
from news_app.utils.pagination import StandardPagination


class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsChiefEditor]
    pagination_class = StandardPagination


class UserRoleView(APIView):
    permission_classes = [IsChiefEditor]

    def patch(self, request, user_id):
        serializer = RoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target = get_object_or_404(User, pk=user_id)
        if target.pk == request.user.pk:
            return Response({"detail": "You cannot change your own role."}, status=400)
        set_user_role(target, serializer.validated_data["role"])
        return Response(UserSerializer(target).data)
