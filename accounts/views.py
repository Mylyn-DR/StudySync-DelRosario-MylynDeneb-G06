from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.http import require_POST
from django.views.generic import CreateView
from django.db.models import Q
from .forms import CustomUserCreationForm, ProfileUpdateForm, UserUpdateForm
from .models import Follow, Profile, User
from dashboard.models import Post, PostLike
from taskmanagement.models import Visibility

class SignUpView(SuccessMessageMixin, CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")
    success_message = "Account created successfully! Please log in with your credentials."


@method_decorator(login_required, name="dispatch")
class ProfileView(View):
    template_name = "accounts/profile.html"

    def _get_target_user(self, request, username=None):
        if username:
            return get_object_or_404(User, username=username)
        return request.user

    def _build_context(self, request, target_user, u_form=None, p_form=None, edit_mode=False):
        profile, _ = Profile.objects.get_or_create(user=target_user)
        is_self = target_user == request.user
        is_following = False
        if not is_self:
            is_following = Follow.objects.filter(
                follower=request.user, following=target_user
            ).exists()

        follower_count = Follow.objects.filter(following=target_user).count()
        following_count = Follow.objects.filter(follower=target_user).count()

        # Filter target_user's posts based on who is viewing
        if is_self: posts_qs = Post.objects.filter(user=target_user)
        elif is_following: posts_qs = Post.objects.filter(user=target_user,visibility__in=[Visibility.PUBLIC, Visibility.PRIVATE],)
        else: posts_qs = Post.objects.filter(user=target_user,visibility=Visibility.PUBLIC,)
        
        posts = (
            posts_qs.select_related("user", "user__profile")
            .prefetch_related("attachments", "comments__commenter", "likes")
            .order_by("-created_at")
        )

        liked_post_ids = set(PostLike.objects.filter(user=request.user).values_list("post_id", flat=True))

        context = {
            "target_user": target_user,
            "profile": profile,
            "is_self": is_self,
            "is_following": is_following,
            "follower_count": follower_count,
            "following_count": following_count,
            "posts": posts,
            "liked_post_ids": liked_post_ids,
            "edit_mode": edit_mode,
        }

        if is_self:
            context["u_form"] = u_form or UserUpdateForm(instance=request.user)
            context["p_form"] = p_form or ProfileUpdateForm(instance=profile)
        return context

    def get(self, request, username=None, *args, **kwargs):
        target_user = self._get_target_user(request, username)
        context = self._build_context(request, target_user)
        return render(request, self.template_name, context)

    def post(self, request, username=None, *args, **kwargs):
        target_user = self._get_target_user(request, username)
        if target_user != request.user:
            messages.error(request, "You can only edit your own profile.")
            return redirect("public_profile", username=target_user.username)

        profile, _ = Profile.objects.get_or_create(user=request.user)
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect("profile")

        messages.error(request, "Please correct the errors below.")
        context = self._build_context(
            request, target_user, u_form=u_form, p_form=p_form, edit_mode=True
        )
        return render(request, self.template_name, context)


@login_required
@require_POST
def toggle_follow(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        messages.error(request, "You cannot follow yourself.")
        return redirect(request.POST.get("next") or "profile")

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target_user,
    )
    if created:
        messages.success(request, f"You are now following @{target_user.username}.")
    else:
        follow.delete()
        messages.info(request, f"You unfollowed @{target_user.username}.")

    return redirect(
        request.POST.get("next") or "public_profile",
        username=target_user.username,
    )