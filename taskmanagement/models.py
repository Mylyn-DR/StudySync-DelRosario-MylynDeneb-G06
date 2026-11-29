from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Visibility(models.TextChoices):
    PRIVATE = "PRIVATE", "Private"
    PUBLIC = "PUBLIC", "Public"
    ONLYME = "ONLYME", "Only Me"

class Goal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="goals",
    )
    title = models.CharField(max_length=255)
    desc = models.TextField(blank=True)
    target_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )

    def __str__(self):
        return self.goal_name


class Milestone(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="milestones",
    )
    goal = models.ForeignKey(
        Goal,
        on_delete=models.CASCADE,
        related_name="milestones",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=255)
    desc = models.TextField(blank=True)
    target_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )

    def __str__(self):
        return self.milestone_title


class TaskList(models.Model):
    class TypeChoices(models.TextChoices):
        ROOM = "ROOM", "Room"
        PERSONAL = "PERSONAL", "Personal"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasklists",
    )
    milestone = models.ForeignKey(
        Milestone,
        on_delete=models.CASCADE,
        related_name="tasklists",
        null=True,
        blank=True,
    )
    # room_id = models.IntegerField(null=True, blank=True)
    title = models.CharField(max_length=255)
    desc = models.TextField(blank=True)
    tasklist_type = models.CharField(
        max_length=20,
        choices=TypeChoices.choices,
        default=TypeChoices.PERSONAL,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )

    def __str__(self):
        return self.tasklist_title


class Task(models.Model):
    class StatusChoices(models.TextChoices):
        TODO = "TODO", "To Do"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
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
        return self.task_title