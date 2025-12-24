from rest_framework import serializers

from comments.models import Comment


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["id", "name", "email", "body"]

    def validate_name(self, value):
        if not value:
            raise serializers.ValidationError("Name should not be null or empty")
        return value

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError("Email should not be null or empty")
        return value

    def validate_body(self, value):
        if not value:
            raise serializers.ValidationError("Body should not be null or empty")
        if len(value) < 10:
            raise serializers.ValidationError("Comment body must be minimum 10 characters")
        return value
