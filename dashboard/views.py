from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView, View
from accounts.models import User

class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return redirect(
            "admin_dashboard"
            if request.user.role == User.Role.ADMIN
            else "user_dashboard"
        )

class UserDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/user_dashboard.html"

    def test_func(self):
        return self.request.user.role == User.Role.USER

class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def test_func(self):
        return self.request.user.role == User.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_users"] = User.objects.count()
        context["users"] = User.objects.all()
        return context


@login_required
@require_POST
def post_create(request):
    form = PostForm(request.POST, user=request.user)
    if form.is_valid():
        post = form.save(commit=False)
        post.user = request.user
        post.save()

        attachment_val = form.cleaned_data.get("attachment")
        if attachment_val and ":" in attachment_val:
            entity_type, raw_id = attachment_val.split(":", 1)
            entity = _resolve_owned_entity(request.user, entity_type, int(raw_id))
            if entity:
                PostLink.objects.create(
                    post=post,
                    entity_type=entity_type,
                    entity_id=entity.pk,
                    mode=PostLink.ModeChoices.LIVE,
                    snapshot_data=_build_snapshot(entity_type, entity),
                )

        messages.success(request, "Post published!")
    else:
        messages.error(request, "Could not publish post. Please check your input.")
    return redirect(request.POST.get("next") or "user_dashboard")


@login_required
@require_POST
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, user=request.user)
    post.delete()
    messages.success(request, "Post deleted.")
    return redirect(request.POST.get("next") or "user_dashboard")


@login_required
@require_POST
def toggle_post_like(request, pk):
    post = get_object_or_404(
        Post,
        Q(visibility=Visibility.PUBLIC) | Q(user=request.user),
        pk=pk,
    )
    like, created = PostLike.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return redirect(request.POST.get("next") or "user_dashboard")


@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(
        Post,
        Q(visibility=Visibility.PUBLIC) | Q(user=request.user),
        pk=pk,
    )
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.commenter = request.user
        comment.save()
        messages.success(request, "Comment added.")
    else:
        messages.error(request, "Comment cannot be blank.")
    return redirect(request.POST.get("next") or "user_dashboard")


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(
        Comment,
        Q(commenter=request.user) | Q(post__user=request.user),
        pk=pk,
    )
    comment.delete()
    messages.success(request, "Comment deleted.")
    return redirect(request.POST.get("next") or "user_dashboard")


@login_required
@require_POST
def toggle_post_task(request, post_pk, task_pk):
    post = get_object_or_404(Post, pk=post_pk, user=request.user)
    attachment = getattr(post, "attachment", None)
    if not attachment:
        return redirect(request.POST.get("next") or "user_dashboard")

    # Verify the task belongs to this post's attached Task or TaskList
    task = None
    if attachment.entity_type == PostLink.EntityType.TASK and attachment.entity_id == task_pk:
        task = get_object_or_404(Task, pk=task_pk, tasklist__user=request.user)
    elif attachment.entity_type == PostLink.EntityType.TASKLIST:
        task = get_object_or_404(
            Task,
            pk=task_pk,
            tasklist_id=attachment.entity_id,
            tasklist__user=request.user,
        )

    if task:
        task.is_completed = not task.is_completed
        task.task_status = (
            Task.StatusChoices.DONE if task.is_completed else Task.StatusChoices.TODO
        )
        task.save()
        messages.success(
            request,
            f"Updated '{task.title}' to {'Done' if task.is_completed else 'To Do'}.",
        )

    return redirect(request.POST.get("next") or "user_dashboard")
