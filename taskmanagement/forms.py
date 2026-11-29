from django import forms
from django.utils import timezone
from .models import Goal, Milestone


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