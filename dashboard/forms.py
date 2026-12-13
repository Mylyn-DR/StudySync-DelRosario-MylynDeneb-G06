from django import forms
from taskmanagement.models import Goal, Milestone, Task, TaskList
from .models import Comment, Post


class PostForm(forms.ModelForm):
    attachment = forms.ChoiceField(
        required=False,
        label="Attach a Goal, Milestone, Task List, or Task",
    )

    class Meta:
        model = Post
        fields = ["title", "body", "visibility"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Post title (optional)"}),
            "body": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Share your study progress or achievement...",
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [("", "No attachment")]
        if user is not None:
            goals = Goal.objects.filter(user=user).order_by("-created_at")
            if goals.exists():
                choices.append(
                    ("Goals", [(f"GOAL:{g.pk}", g.title) for g in goals])
                )

            milestones = Milestone.objects.filter(user=user).order_by("-created_at")
            if milestones.exists():
                choices.append(
                    ("Milestones", [(f"MILESTONE:{m.pk}", m.title) for m in milestones])
                )

            tasklists = TaskList.objects.filter(user=user).order_by("-created_at")
            if tasklists.exists():
                choices.append(
                    ("Task Lists", [(f"TASKLIST:{tl.pk}", tl.title) for tl in tasklists])
                )

            tasks = (
                Task.objects.filter(tasklist__user=user)
                .select_related("tasklist")
                .order_by("-created_at")
            )
            if tasks.exists():
                choices.append(
                    (
                        "Tasks",
                        [(f"TASK:{t.pk}", f"{t.title} ({t.tasklist.title})") for t in tasks],
                    )
                )

        self.fields["attachment"].choices = choices

    def clean_body(self):
        body = self.cleaned_data.get("body", "").strip()
        if not body:
            raise forms.ValidationError("Post content cannot be blank.")
        return body


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.TextInput(attrs={"placeholder": "Write a comment..."}),
        }

    def clean_body(self):
        body = self.cleaned_data.get("body", "").strip()
        if not body:
            raise forms.ValidationError("Comment cannot be blank.")
        return body