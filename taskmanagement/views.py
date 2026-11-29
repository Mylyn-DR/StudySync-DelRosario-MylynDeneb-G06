from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from .forms import GoalForm, MilestoneForm
from .models import Goal, Milestone

class GoalListView(LoginRequiredMixin, ListView):
    model = Goal
    template_name = "taskmanagement/goal_list.html"
    context_object_name = "goals"

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user).prefetch_related("milestones").order_by("-created_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["standalone_milestones"] = Milestone.objects.filter(user=self.request.user, goal__isnull=True).order_by("-created_at")
        return ctx

class GoalCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model, form_class, template_name = Goal, GoalForm, "taskmanagement/goal_form.html"
    success_url, success_message = reverse_lazy("goal_list"), "Goal created!"

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class GoalUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model, form_class, template_name = Goal, GoalForm, "taskmanagement/goal_form.html"
    success_url, success_message = reverse_lazy("goal_list"), "Goal updated!"

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user)

class GoalDeleteView(LoginRequiredMixin, DeleteView):
    model, template_name, success_url = Goal, "taskmanagement/confirm_delete.html", reverse_lazy("goal_list")

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Goal deleted.")
        return super().form_valid(form)

class MilestoneCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model, form_class, template_name = Milestone, MilestoneForm, "taskmanagement/milestone_form.html"
    success_url, success_message = reverse_lazy("goal_list"), "Milestone created!"

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}

    def get_initial(self):
        return {**super().get_initial(), "goal": self.request.GET.get("goal")}

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class MilestoneUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model, form_class, template_name = Milestone, MilestoneForm, "taskmanagement/milestone_form.html"
    success_url, success_message = reverse_lazy("goal_list"), "Milestone updated!"

    def get_queryset(self):
        return Milestone.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}

class MilestoneDeleteView(LoginRequiredMixin, DeleteView):
    model, template_name, success_url = Milestone, "taskmanagement/confirm_delete.html", reverse_lazy("goal_list")

    def get_queryset(self):
        return Milestone.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Milestone deleted.")
        return super().form_valid(form)