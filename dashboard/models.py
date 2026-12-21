from django.conf import settings
from django.db import models
from taskmanagement.models import Task, TaskList, Visibility


class Post(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    title = models.CharField(max_length=255, blank=True)
    body = models.TextField()
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PUBLIC,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or f"Post #{self.pk} by {self.user.username}"


class PostLink(models.Model):
    class EntityType(models.TextChoices):
        TASKLIST = "TASKLIST", "Task List"
        TASK = "TASK", "Task"

    class ModeChoices(models.TextChoices):
        LIVE = "LIVE", "Live"
        SNAPSHOT = "SNAPSHOT", "Snapshot"

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    
    entity_type = models.CharField(max_length=20, choices=EntityType.choices)
    entity_id = models.PositiveIntegerField()
    mode = models.CharField(
        max_length=20,
        choices=ModeChoices.choices,
        default=ModeChoices.LIVE,
    )
    snapshot_data = models.JSONField(default=dict, blank=True)

    MODEL_MAP = {
        EntityType.TASKLIST: TaskList,
        EntityType.TASK: Task,
    }

    def get_live_entity(self):
        model_cls = self.MODEL_MAP.get(self.entity_type)
        if not model_cls:
            return None
        qs = model_cls.objects.filter(pk=self.entity_id)
        if self.entity_type == self.EntityType.TASKLIST:
            qs = qs.prefetch_related("tasks")
        return qs.first()

    def get_display_data(self):
        """Returns live data if mode is LIVE (and entity still exists), otherwise snapshot_data."""
        if self.mode == self.ModeChoices.LIVE:
            entity = self.get_live_entity()
            if entity is None:
                return None  # Live entity was deleted
            if self.entity_type == self.EntityType.TASKLIST:
                return {
                    "type": "TASKLIST",
                    "mode": "LIVE",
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
            return {
                "type": "TASK",
                "mode": "LIVE",
                "id": entity.pk,
                "title": entity.title,
                "desc": entity.desc,
                "is_completed": entity.is_completed,
                "task_status": entity.task_status,
                "tasklist_title": entity.tasklist.title,
            }
        # SNAPSHOT mode: always return frozen data
        return self.snapshot_data

    def __str__(self):
        return f"{self.get_entity_type_display()} #{self.entity_id} on Post #{self.post_id}"


class PostLike(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="post_likes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["post", "user"], name="unique_post_user_like"
            )
        ]

    def __str__(self):
        return f"{self.user.username} liked Post #{self.post_id}"


class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    commenter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.commenter.username} on Post #{self.post_id}"