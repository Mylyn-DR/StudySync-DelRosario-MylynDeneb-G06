from django.utils import timezone
from django import forms
from .models import Goal, Milestone, Task, TaskList

class GoalForm(forms.ModelForm):
    target_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Optional target completion date and time.",
    )

    class Meta:
        model = Goal
        fields = ["title", "desc", "target_date", "visibility"]

    def clean_goal_title(self):
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be blank.")
        return title

    def clean_target_date(self):
        target_date = self.cleaned_data.get("date")
        if target_date and target_date < timezone.now():
            raise forms.ValidationError("Target date cannot be in the past.")
        return target_date

class MilestoneForm(forms.ModelForm):
    target_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
    )

    class Meta:
        model = Milestone
        fields = [ "goal", "title", "desc", "target_date", "visibility", ]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["goal"].queryset = Goal.objects.filter(user=user)
        self.fields["goal"].empty_label = "No parent goal (Standalone Milestone)"

    def clean_milestone_title(self):
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be blank.")
        return title 

class TaskListForm(forms.ModelForm):
    class Meta:
        model = TaskList
        fields = ["milestone", "title", "desc", "tasklist_type", "visibility"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields["milestone"].queryset = Milestone.objects.filter(user=user)
        self.fields["milestone"].empty_label = "Standalone Task List (No Milestone)"

    def clean_tasklist_title(self):
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be blank.")
        return title

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "desc", "task_status", "is_completed"]

    def clean_task_title(self):
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be blank.")
        return title

    def save(self, commit=True):
        task = super().save(commit=False)
        if task.is_completed:
            task.task_status = Task.StatusChoices.DONE
        elif task.task_status == Task.StatusChoices.DONE:
            task.is_completed = True
        if commit:
            task.save()
        return task