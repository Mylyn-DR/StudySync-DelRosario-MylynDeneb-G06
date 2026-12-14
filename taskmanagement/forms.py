from django import forms
from .models import Goal, Milestone, Task, TaskList


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ["title", "desc", "target_date", "visibility"]
        widgets = {
            "desc": forms.Textarea(attrs={"rows": 3}),
            "target_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class MilestoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["goal", "title", "desc", "target_date", "visibility"]
        widgets = {
            "desc": forms.Textarea(attrs={"rows": 3}),
            "target_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["goal"].queryset = Goal.objects.filter(user=user)
        self.fields["goal"].required = False
        self.fields["goal"].empty_label = "Standalone Milestone (No Goal)"

class TaskListForm(forms.ModelForm):
    class Meta:
        model = TaskList
        fields = ["milestone", "title", "desc", "visibility"]
        widgets = {
            "tasklist_desc": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["milestone"].queryset = Milestone.objects.filter(user=user)
        self.fields["milestone"].required = False
        self.fields["milestone"].empty_label = "No Linked Milestone"


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "desc", "task_status", "is_completed"]
        widgets = {
            "desc": forms.Textarea(attrs={"rows": 3}),
        }