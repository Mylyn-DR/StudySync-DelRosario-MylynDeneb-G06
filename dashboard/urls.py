from django.urls import path
from . import views

urlpatterns = [
    path("", views.DashboardRedirectView.as_view(), name="dashboard"),
    path("user/", views.UserDashboardView.as_view(), name="user_dashboard"),
    path("admin-panel/", views.AdminDashboardView.as_view(), name="admin_dashboard"),
    # Posts, Attachments, Likes & Comments
    path("posts/new/", views.post_create, name="post_create"),
    path("posts/<int:pk>/delete/", views.post_delete, name="post_delete"),
    path("posts/<int:pk>/like/", views.toggle_post_like, name="toggle_post_like"),
    path("posts/<int:pk>/comment/", views.add_comment, name="add_comment"),
    path("comments/<int:pk>/delete/", views.delete_comment, name="delete_comment"),
    path(
        "posts/<int:post_pk>/tasks/<int:task_pk>/toggle/",
        views.toggle_post_task,
        name="toggle_post_task",
    ),
]


# from django.urls import path
# from .views import AdminDashboardView, DashboardRedirectView, UserDashboardView

# urlpatterns = [
#     path("", DashboardRedirectView.as_view(), name="dashboard"),
#     path("user/", UserDashboardView.as_view(), name="user_dashboard"),
#     path("admin-panel/", AdminDashboardView.as_view(), name="admin_dashboard"),
# ]