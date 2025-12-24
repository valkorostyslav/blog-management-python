from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from blog_management.exceptions import ResourceNotFoundException
from blog_management.permissions import IsAdmin
from categories.models import Category
from categories.serializers import CategorySerializer


@extend_schema(tags=["category-controller"])
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]

    @extend_schema(
        summary="Create Category REST API",
        description="Create Category REST API is used to create a category in database",
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Get Category REST API",
        description="Get Category REST API is used to get a single category from database",
    )
    def retrieve(self, request, *args, **kwargs):
        try:
            category = self.get_object()
            serializer = self.get_serializer(category)
            return Response(serializer.data)
        except Category.DoesNotExist:
            raise ResourceNotFoundException("Category", "id", kwargs.get("pk"))

    @extend_schema(
        summary="Get All Categories REST API",
        description="Get All Categories REST API is used to get a all categories from database",
    )
    def list(self, request, *args, **kwargs):
        categories = Category.objects.all()
        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary="Update Category REST API",
        description="Update Category REST API is used to update a particular category in database",
    )
    def update(self, request, *args, **kwargs):
        try:
            category = self.get_object()
        except Category.DoesNotExist:
            raise ResourceNotFoundException("Category", "id", kwargs.get("pk"))

        partial = kwargs.get("partial", False)
        serializer = self.get_serializer(category, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(
        summary="Partial Update Category REST API",
        description="Partial Update Category REST API is used to update a particular category in database",
    )
    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self.update(request, *args, **kwargs)

    @extend_schema(
        summary="Delete Category REST API",
        description="Delete Category REST API is used to delete a single category from database",
    )
    def destroy(self, request, *args, **kwargs):
        try:
            category = self.get_object()
            category.delete()
            return Response("Category deleted successfully", status=status.HTTP_200_OK)
        except Category.DoesNotExist:
            raise ResourceNotFoundException("Category", "id", kwargs.get("pk"))
