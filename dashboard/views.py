from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView, View
from .forms import CommentForm, PostForm
from .models import Comment, Post, PostLike, PostLink
from taskmanagement.models import Task, TaskList, Visibility
from accounts.models import Follow, User

# ---------------- FOLLOWER SYSTEM ----------------
def _visible_posts_queryset(user):
    following_ids = Follow.objects.filter(follower=user).values_list("following_id", flat=True)
    return Post.objects.filter(
        Q(visibility=Visibility.PUBLIC)
        | Q(user=user)
        | Q(visibility=Visibility.PRIVATE, user_id__in=following_ids)
    )

# ---------------- HELPERS ----------------
def _resolve_owned_entity(user, entity_type, entity_id):
    if entity_type == PostLink.EntityType.TASKLIST:
        return TaskList.objects.filter(pk=entity_id, user=user).prefetch_related("tasks").first()
    if entity_type == PostLink.EntityType.TASK:
        return Task.objects.filter(pk=entity_id, tasklist__user=user).select_related("tasklist").first()
    return None

def _build_snapshot(entity_type, entity):
    if entity_type == PostLink.EntityType.TASKLIST:
        return {
            "type": "TASKLIST",
            "mode": "SNAPSHOT",
            "title": entity.title,
            "desc": entity.desc,
            "tasks": [
                {
                    "id": t.pk,
                    "title": t.title,
                    "is_completed": t.is_completed,
                    "task_status": t.task_status,
                }
                for t in entity.tasks.all()
            ],
        }
    if entity_type == PostLink.EntityType.TASK:
        return {
            "type": "TASK",
            "mode": "SNAPSHOT",
            "id": entity.pk,
            "title": entity.title,
            "desc": entity.desc,
            "is_completed": entity.is_completed,
            "task_status": entity.task_status,
            "tasklist_title": entity.tasklist.title,
        }
    return {}

ALLOWED_ATTACHMENT_VISIBILITIES = {
    Visibility.PUBLIC: {Visibility.PUBLIC},
    Visibility.PRIVATE: {Visibility.PUBLIC, Visibility.PRIVATE},
    Visibility.ONLYME: {Visibility.PUBLIC, Visibility.PRIVATE, Visibility.ONLYME},
}

def _is_entity_allowed_for_post(post_visibility, entity_type, entity):
    allowed = ALLOWED_ATTACHMENT_VISIBILITIES.get(post_visibility, {Visibility.PUBLIC})
    if entity_type == PostLink.EntityType.TASKLIST:
        return entity.visibility in allowed
    if entity_type == PostLink.EntityType.TASK:
        return entity.tasklist.visibility in allowed
    return False

# ---------------- DASHBOARD VIEWS ----------------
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        posts = (
            _visible_posts_queryset(self.request.user)
            .select_related("user", "user__profile")
            .prefetch_related("attachments", "comments__commenter", "likes")
            .order_by("-created_at")
        )
        # Attach precomputed display_data to each PostLink so the template stays simple
        for post in posts:
            post.display_attachments = [
                {
                    "link": link,
                    "data": link.get_display_data(),
                }
                for link in post.attachments.all()
            ]
        liked_post_ids = set(
            PostLike.objects.filter(user=self.request.user).values_list("post_id", flat=True)
        )
        context["posts"] = posts
        context["liked_post_ids"] = liked_post_ids
        context["comment_form"] = CommentForm()
        return context

class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def test_func(self):
        return self.request.user.role == User.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_users"] = User.objects.count()
        context["users"] = User.objects.all()
        return context

# ---------------- POST & COMMENT VIEWS ----------------

@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST, user=request.user)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()

            attachment_vals = request.POST.getlist("attachment")
            attachment_modes = request.POST.getlist("attachment_mode")

            seen = set()
            skipped_count = 0
            for idx, val in enumerate(attachment_vals):
                if not val or ":" not in val:
                    continue
                entity_type, raw_id = val.split(":", 1)
                if not raw_id.isdigit():
                    continue
                entity_id = int(raw_id)

                key = (entity_type, entity_id)
                if key in seen:
                    continue
                seen.add(key)

                entity = _resolve_owned_entity(request.user, entity_type, entity_id)
                if not entity:
                    continue

                if not _is_entity_allowed_for_post(post.visibility, entity_type, entity):
                    skipped_count += 1
                    continue

                mode = (
                    attachment_modes[idx]
                    if idx < len(attachment_modes)
                    and attachment_modes[idx] in PostLink.ModeChoices.values
                    else PostLink.ModeChoices.LIVE
                )
                PostLink.objects.create(
                    post=post,
                    entity_type=entity_type,
                    entity_id=entity.pk,
                    mode=mode,
                    snapshot_data=_build_snapshot(entity_type, entity),
                )

            if skipped_count:
                messages.warning(
                    request,
                    f"Post published, but {skipped_count} attachment(s) were skipped due to visibility rules.",
                )
            else:
                messages.success(request, "Post published!")
            return redirect("user_dashboard")
        messages.error(request, "Could not publish post. Please check your input.")
    else:
        form = PostForm(user=request.user)

    # Pass a map of "TASKLIST:1" -> "PRIVATE" so the template can filter options live
    attachment_visibility_map = {}
    for tl in TaskList.objects.filter(user=request.user):
        attachment_visibility_map[f"TASKLIST:{tl.pk}"] = tl.visibility
    for t in Task.objects.filter(tasklist__user=request.user).select_related("tasklist"):
        attachment_visibility_map[f"TASK:{t.pk}"] = t.tasklist.visibility

    return render(
        request,
        "dashboard/post_form.html",
        {
            "form": form,
            "attachment_visibility_map": attachment_visibility_map,
        },
    )

@login_required
def post_detail(request, pk):
    post = get_object_or_404(
        _visible_posts_queryset(request.user)
        .select_related("user", "user__profile")
        .prefetch_related("attachments", "comments__commenter", "likes"),
        pk=pk,
    )

    display_attachments = [
        {
            "link": link,
            "data": link.get_display_data(),
        }
        for link in post.attachments.all()
    ]

    is_liked = PostLike.objects.filter(post=post, user=request.user).exists()

    return render(
        request,
        "dashboard/post_detail.html",
        {
            "post": post,
            "display_attachments": display_attachments,
            "is_liked": is_liked,
            "comment_form": CommentForm(),
        },
    )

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
    post = get_object_or_404(_visible_posts_queryset(request.user), pk=pk)
    like, created = PostLike.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return redirect(request.POST.get("next") or "user_dashboard")

@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(_visible_posts_queryset(request.user), pk=pk)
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
    live_links = post.attachments.filter(mode=PostLink.ModeChoices.LIVE)

    task = None
    # Check direct Task attachments first
    if live_links.filter(entity_type=PostLink.EntityType.TASK, entity_id=task_pk).exists():
        task = get_object_or_404(Task, pk=task_pk, tasklist__user=request.user)
    else:
        # Check TaskList attachments
        tasklist_ids = list(
            live_links.filter(entity_type=PostLink.EntityType.TASKLIST)
            .values_list("entity_id", flat=True)
        )
        if tasklist_ids:
            task = get_object_or_404(
                Task,
                pk=task_pk,
                tasklist_id__in=tasklist_ids,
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
    else:
        messages.info(request, "Snapshot attachments cannot be edited.")

    return redirect(request.POST.get("next") or "user_dashboard")