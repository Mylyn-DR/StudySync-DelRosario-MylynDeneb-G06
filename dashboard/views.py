from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.views.generic import TemplateView, View
from accounts.models import User
from taskmanagement.models import Goal, Milestone, Task, TaskList


class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return redirect("admin_dashboard" if request.user.role == User.Role.ADMIN else "user_dashboard")


class UserDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/user_dashboard.html"

    def test_func(self):
        return self.request.user.role == User.Role.USER

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["goal_count"] = Goal.objects.filter(user=self.request.user).count()
        ctx["milestone_count"] = Milestone.objects.filter(user=self.request.user).count()
        ctx["tasklist_count"] = TaskList.objects.filter(user=self.request.user).count()
        ctx["pending_task_count"] = Task.objects.filter(tasklist__user=self.request.user, is_completed=False).count()
        return ctx


class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def test_func(self):
        return self.request.user.role == User.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_users"] = User.objects.count()
        context["users"] = User.objects.all()
        return context
