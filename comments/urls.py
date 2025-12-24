from django.urls import path

from comments.views import CommentDetailView, CommentListCreateView

urlpatterns = [
    path(
        "posts/<int:post_id>/comments/", CommentListCreateView.as_view(), name="comment-list-create"
    ),
    path(
        "posts/<int:post_id>/comments/<int:comment_id>/",
        CommentDetailView.as_view(),
        name="comment-detail",
    ),
]
