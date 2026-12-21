from django.urls import path
from .views import ProfileView, SignUpView, toggle_follow
from django.contrib.auth import views as auth_views
from .forms import CustomAuthenticationForm

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path("login/", auth_views.LoginView.as_view(
        template_name="registration/login.html",
        authentication_form=CustomAuthenticationForm,
    ), name="login",),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("u/<str:username>/", ProfileView.as_view(), name="public_profile"),
    path("u/<str:username>/follow/", toggle_follow, name="toggle_follow"),
]