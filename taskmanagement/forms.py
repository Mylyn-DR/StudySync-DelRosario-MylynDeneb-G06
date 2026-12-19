from django import forms
from .models import Task, TaskList


class TaskListForm(forms.ModelForm):
    class Meta:
        model = TaskList
        fields = ["title", "desc", "visibility"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "List title"}),
            "desc": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional description"}),
            "visibility": forms.Select(attrs={"class": "form-select"}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "desc", "task_status", "is_completed"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Task title"}),
            "desc": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Optional description"}),
            "task_status": forms.Select(attrs={"class": "form-select"}),
            "is_completed": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }