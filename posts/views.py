from django.core.paginator import Paginator
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from blog_management.exceptions import ResourceNotFoundException
from blog_management.permissions import IsAdmin
from categories.models import Category
from posts.models import Post
from posts.serializers import PostSerializer


@extend_schema(tags=["CRUD REST APIs for Post Resource"])
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]

    @extend_schema(
        summary="Create Post REST API",
        description="Create Post REST API is used to save post into database",
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        category_id = serializer.validated_data.get("category_id")
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ResourceNotFoundException("Category", "id", category_id)

        post = Post.objects.create(
            title=serializer.validated_data["title"],
            description=serializer.validated_data["description"],
            content=serializer.validated_data["content"],
            category=category,
        )
        return Response(PostSerializer(post).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Get All Posts REST API",
        description="Get All Posts REST API is used to fetch all posts from database",
    )
    def list(self, request, *args, **kwargs):
        page_no = int(request.query_params.get("pageNo", 0))
        page_size = int(request.query_params.get("pageSize", 10))
        sort_by = request.query_params.get("sortBy", "id")
        sort_dir = request.query_params.get("sortDir", "asc")

        order_field = sort_by if sort_dir == "asc" else f"-{sort_by}"
        posts = Post.objects.all().order_by(order_field)

        paginator = Paginator(posts, page_size)
        page_obj = paginator.get_page(page_no + 1)

        serializer = self.get_serializer(page_obj, many=True)

        response_data = {
            "content": serializer.data,
            "page_no": page_obj.number - 1,
            "page_size": page_size,
            "total_elements": paginator.count,
            "total_pages": paginator.num_pages,
            "last": not page_obj.has_next(),
        }
        return Response(response_data)

    @extend_schema(
        summary="Get Post By Id REST API",
        description="Get Post By Id REST API is used to get a single post from database",
    )
    def retrieve(self, request, *args, **kwargs):
        try:
            post = self.get_object()
            serializer = self.get_serializer(post)
            return Response(serializer.data)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", kwargs.get("pk"))

    @extend_schema(
        summary="Update Post REST API",
        description="Update Post REST API is used to update a particular post in database",
    )
    def update(self, request, *args, **kwargs):
        try:
            post = self.get_object()
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", kwargs.get("pk"))

        partial = kwargs.get("partial", False)
        serializer = self.get_serializer(post, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        if "category_id" in serializer.validated_data:
            category_id = serializer.validated_data.get("category_id")
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise ResourceNotFoundException("Category", "id", category_id)
            post.category = category

        serializer.save()
        return Response(serializer.data)

    @extend_schema(
        summary="Partial Update Post REST API",
        description="Partial Update Post REST API is used to update a particular post in database",
    )
    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self.update(request, *args, **kwargs)

    @extend_schema(
        summary="Delete Post REST API",
        description="Delete Post REST API is used to delete a particular post from database",
    )
    def destroy(self, request, *args, **kwargs):
        try:
            post = self.get_object()
            post.delete()
            return Response("Post entity deleted successfully", status=status.HTTP_200_OK)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", kwargs.get("pk"))

    @extend_schema(
        summary="Get All Posts By Category REST API",
        description="Get All Posts REST API is used to fetch all posts by category from database",
    )
    @action(detail=False, methods=["get"], url_path="category/(?P<category_id>[^/.]+)")
    def by_category(self, request, category_id=None):
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ResourceNotFoundException("Category", "id", category_id)

        posts = Post.objects.filter(category=category)
        serializer = self.get_serializer(posts, many=True)
        return Response(serializer.data)
