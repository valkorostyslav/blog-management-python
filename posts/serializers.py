from rest_framework import serializers

from comments.serializers import CommentSerializer
from posts.models import Post


class PostSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    category_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Post
        fields = ["id", "title", "description", "content", "comments", "category_id"]

    def validate_title(self, value):
        if not value:
            raise serializers.ValidationError("Title should not be null or empty")
        if len(value) < 2:
            raise serializers.ValidationError("Post title should have at least 2 characters")
        return value

    def validate_description(self, value):
        if not value:
            raise serializers.ValidationError("Description should not be null or empty")
        if len(value) < 10:
            raise serializers.ValidationError("Post description should have at least 10 characters")
        return value

    def validate_content(self, value):
        if not value:
            raise serializers.ValidationError("Content should not be null or empty")
        return value


class PostResponseSerializer(serializers.Serializer):
    content = PostSerializer(many=True)
    page_no = serializers.IntegerField()
    page_size = serializers.IntegerField()
    total_elements = serializers.IntegerField()
    total_pages = serializers.IntegerField()
    last = serializers.BooleanField()
