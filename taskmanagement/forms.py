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
        fields = ["goal_name", "goal_desc", "target_date", "visibility"]

    def clean_goal_name(self):
        name = self.cleaned_data.get("goal_name", "").strip()
        if not name:
            raise forms.ValidationError("Goal name cannot be blank.")
        return name

    def clean_target_date(self):
        target_date = self.cleaned_data.get("target_date")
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
        fields = [
            "goal",
            "milestone_title",
            "milestone_desc",
            "progress",
            "target_date",
            "visibility",
        ]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["goal"].queryset = Goal.objects.filter(user=user)
        self.fields["goal"].empty_label = "No parent goal (Standalone Milestone)"

    def clean_milestone_title(self):
        title = self.cleaned_data.get("milestone_title", "").strip()
        if not title:
            raise forms.ValidationError("Milestone title cannot be blank.")
        return title