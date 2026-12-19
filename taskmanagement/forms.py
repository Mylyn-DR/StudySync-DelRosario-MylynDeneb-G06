from django import forms
from .models import Task, TaskList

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