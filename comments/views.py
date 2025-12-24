from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from blog_management.exceptions import BlogAPIException, ResourceNotFoundException
from comments.models import Comment
from comments.serializers import CommentSerializer
from posts.models import Post


class CommentListCreateView(APIView):
    @extend_schema(
        summary="Get Comments For Post REST API",
        description="Get Comments for Post REST API is used to get a comments for a single post",
        tags=["comment-controller"],
    )
    @permission_classes([AllowAny])
    def get(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", post_id)

        comments = Comment.objects.filter(post=post)
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary="Create Comment REST API",
        description="Create Comment REST API is used to create a comment in database",
        request=CommentSerializer,
        responses={201: CommentSerializer},
        tags=["comment-controller"],
    )
    @permission_classes([IsAuthenticated])
    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", post_id)

        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment = Comment.objects.create(
            name=serializer.validated_data["name"],
            email=serializer.validated_data["email"],
            body=serializer.validated_data["body"],
            post=post,
        )
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class CommentDetailView(APIView):
    @extend_schema(
        summary="Get Comment By Id REST API",
        description="Get Comment By Id REST API is used to get a single comment from database",
        tags=["comment-controller"],
    )
    @permission_classes([AllowAny])
    def get(self, request, post_id, comment_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", post_id)

        try:
            comment = Comment.objects.get(id=comment_id, post=post)
        except Comment.DoesNotExist:
            raise ResourceNotFoundException("Comment", "id", comment_id)

        if comment.post.id != post.id:
            raise BlogAPIException(status.HTTP_BAD_REQUEST, "Comment does not belong to post")

        serializer = CommentSerializer(comment)
        return Response(serializer.data)

    @extend_schema(
        summary="Update Comment REST API",
        description="Update Comment REST API is used to update a particular comment in database",
        request=CommentSerializer,
        responses={200: CommentSerializer},
        tags=["comment-controller"],
    )
    @permission_classes([IsAuthenticated])
    def put(self, request, post_id, comment_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", post_id)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            raise ResourceNotFoundException("Comment", "id", comment_id)

        if comment.post.id != post.id:
            raise BlogAPIException(status.HTTP_BAD_REQUEST, "Comment does not belong to post")

        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment.name = serializer.validated_data["name"]
        comment.email = serializer.validated_data["email"]
        comment.body = serializer.validated_data["body"]
        comment.save()

        return Response(CommentSerializer(comment).data)

    @extend_schema(
        summary="Delete Comment By Id REST API",
        description="Delete Comment REST API is used to delete a single comment from database",
        tags=["comment-controller"],
    )
    @permission_classes([IsAuthenticated])
    def delete(self, request, post_id, comment_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ResourceNotFoundException("Post", "id", post_id)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            raise ResourceNotFoundException("Comment", "id", comment_id)

        if comment.post.id != post.id:
            raise BlogAPIException(status.HTTP_BAD_REQUEST, "Comment does not belong to post")

        comment.delete()
        return Response("Comment deleted successfully", status=status.HTTP_200_OK)
