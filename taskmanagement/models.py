from django.conf import settings
from django.db import models


class Visibility(models.TextChoices):
    PRIVATE = "PRIVATE", "Private"
    PUBLIC = "PUBLIC", "Public"
    ONLYME = "ONLYME", "Only Me"

class TaskList(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasklists",
    )
    title = models.CharField(max_length=255)
    desc = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )
    def __str__(self):
        return self.title

class Task(models.Model):
    class StatusChoices(models.TextChoices):
        TODO = "TODO", "To Do"
        PENDING = "PENDING", "Pending"
        DONE = "DONE", "Done"
    tasklist = models.ForeignKey( TaskList, on_delete=models.CASCADE, related_name="tasks",)
    title = models.CharField(max_length=255)
    desc = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    task_status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.TODO,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title