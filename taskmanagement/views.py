from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.views.generic import CreateView, DeleteView, ListView, UpdateView, DetailView
from .forms import GoalForm, MilestoneForm, TaskForm, TaskListForm
from .models import Goal, Milestone, Task, TaskList

class GoalListView(LoginRequiredMixin, ListView):
    model = Goal
    template_name = "planner/goal_list.html"
    context_object_name = "goals"

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user).prefetch_related("milestones").order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["milestones"] = (
            Milestone.objects.filter(user=self.request.user)
            .select_related("goal")
            .order_by("-created_at")
        )

        
        default_tl, _ = TaskList.objects.get_or_create(
            user=self.request.user,
            title="General / Unsorted",
            defaults={
                "desc": "Loose tasks not yet assigned to a specific task list.",
            },
        )
        context["default_tasklist"] = default_tl
        context["custom_tasklists"] = (
            TaskList.objects.filter(user=self.request.user)
            .exclude(pk=default_tl.pk)
            .select_related("milestone")
            .prefetch_related("tasks")
            .order_by("-created_at")
        )
        return context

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

class TaskListListView(LoginRequiredMixin, ListView):
    model, template_name, context_object_name = TaskList, "taskmanagement/tasklist_list.html", "tasklists"
    def get_queryset(self):
        return TaskList.objects.filter(user=self.request.user).select_related("milestone").prefetch_related("tasks").order_by("-created_at")

class TaskListCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model, form_class, template_name = TaskList, TaskListForm, "taskmanagement/tasklist_form.html"
    success_url, success_message = reverse_lazy("tasklist_list"), "Task list created!"
    def get_form_kwargs(self): return {**super().get_form_kwargs(), "user": self.request.user}
    def get_initial(self): return {**super().get_initial(), "milestone": self.request.GET.get("milestone")}
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class TaskListUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model, form_class, template_name = TaskList, TaskListForm, "taskmanagement/tasklist_form.html"
    success_url, success_message = reverse_lazy("tasklist_list"), "Task list updated!"
    def get_queryset(self): return TaskList.objects.filter(user=self.request.user)
    def get_form_kwargs(self): return {**super().get_form_kwargs(), "user": self.request.user}

class TaskListDeleteView(LoginRequiredMixin, DeleteView):
    model, template_name, success_url = TaskList, "taskmanagement/confirm_delete.html", reverse_lazy("tasklist_list")
    def get_queryset(self): return TaskList.objects.filter(user=self.request.user)
    def form_valid(self, form):
        messages.success(self.request, "Task list deleted.")
        return super().form_valid(form)

class TaskCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model, form_class, template_name = Task, TaskForm, "taskmanagement/task_form.html"
    success_url, success_message = reverse_lazy("tasklist_list"), "Task added!"
    def dispatch(self, request, *args, **kwargs):
        self.tasklist = get_object_or_404(TaskList, pk=kwargs["tasklist_pk"], user=request.user)
        return super().dispatch(request, *args, **kwargs)
    def form_valid(self, form):
        form.instance.tasklist = self.tasklist
        return super().form_valid(form)

class TaskUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model, form_class, template_name = Task, TaskForm, "taskmanagement/task_form.html"
    success_url, success_message = reverse_lazy("tasklist_list"), "Task updated!"
    def get_queryset(self): return Task.objects.filter(tasklist__user=self.request.user)

class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model, template_name, success_url = Task, "taskmanagement/confirm_delete.html", reverse_lazy("tasklist_list")
    def get_queryset(self): return Task.objects.filter(tasklist__user=self.request.user)
    def form_valid(self, form):
        messages.success(self.request, "Task deleted.")
        return super().form_valid(form)

@login_required
@require_POST
def toggle_task(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    task.is_completed = not task.is_completed
    task.task_status = Task.StatusChoices.DONE if task.is_completed else Task.StatusChoices.TODO
    task.save()
    messages.success(request, f"Marked '{task.title}' as {'Done' if task.is_completed else 'To Do'}.")
    return redirect("tasklist_list")

@login_required
@require_POST
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    task.is_completed = not task.is_completed
    if task.is_completed:
        task.task_status = Task.StatusChoices.DONE
    elif task.task_status == Task.StatusChoices.DONE:
        task.task_status = Task.StatusChoices.PENDING
    task.save()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "id": task.pk,
            "is_completed": task.is_completed,
            "task_status": task.task_status,
        })
    return redirect("goal_list")

@login_required
@require_POST
def task_update_status(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    new_status = request.POST.get("task_status")
    valid_statuses = dict(Task.StatusChoices.choices)
    if new_status in valid_statuses:
        task.task_status = new_status
        task.is_completed = (new_status == Task.StatusChoices.DONE)
        task.save()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "id": task.pk,
            "is_completed": task.is_completed,
            "task_status": task.task_status,
        })
    return redirect("goal_list")

@login_required
@require_POST
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    deleted_id = task.pk
    task.delete()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "deleted_id": deleted_id})
    messages.success(request, f"Deleted task '{task.title}'.")
    return redirect("goal_list")


@login_required
@require_POST
def task_update_modal(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    title = request.POST.get("title", "").strip()
    if title:
        task.title = title

    task.desc = request.POST.get("desc", "").strip()

    new_status = request.POST.get("task_status")
    valid_statuses = dict(Task.StatusChoices.choices)
    if new_status in valid_statuses:
        task.task_status = new_status

    is_completed = request.POST.get("is_completed") == "on"
    task.is_completed = is_completed

    if task.is_completed:
        task.task_status = Task.StatusChoices.DONE
    elif task.task_status == Task.StatusChoices.DONE:
        task.is_completed = True

    target_date = request.POST.get("target_date") or None
    if hasattr(task, "target_date"):
        task.target_date = target_date

    task.save()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "id": task.pk,
            "title": task.title,
            "is_completed": task.is_completed,
            "task_status": task.task_status,
        })
    messages.success(request, f"Updated task '{task.title}'.")
    return redirect("goal_list")

class GoalHierarchyView(LoginRequiredMixin, DetailView):
    model = Goal
    template_name = "taskmanagement/hierarchy_detail.html"
    context_object_name = "focus_goal"

    def get_queryset(self):
        return (
            Goal.objects.filter(user=self.request.user)
            .prefetch_related("milestones__tasklists__tasks")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["hierarchy_kind"] = "goal"
        ctx["goals"] = [self.object]
        return ctx


class MilestoneHierarchyView(LoginRequiredMixin, DetailView):
    model = Milestone
    template_name = "taskmanagement/hierarchy_detail.html"
    context_object_name = "focus_milestone"

    def get_queryset(self):
        return (
            Milestone.objects.filter(user=self.request.user)
            .select_related("goal")
            .prefetch_related("tasklists__tasks")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["hierarchy_kind"] = "milestone"
        ctx["goal"] = self.object.goal
        ctx["milestone"] = self.object
        ctx["tasklists"] = self.object.tasklists.all()
        return ctx


class TaskListHierarchyView(LoginRequiredMixin, DetailView):
    model = TaskList
    template_name = "taskmanagement/hierarchy_detail.html"
    context_object_name = "focus_tasklist"

    def get_queryset(self):
        return (
            TaskList.objects.filter(user=self.request.user)
            .select_related("milestone__goal")
            .prefetch_related("tasks")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["hierarchy_kind"] = "tasklist"
        ctx["tasklist"] = self.object
        ctx["milestone"] = self.object.milestone
        ctx["goal"] = self.object.milestone.goal if self.object.milestone else None
        return ctx

class TaskListDeleteView(LoginRequiredMixin, DeleteView):
    model, template_name, success_url = TaskList, "taskmanagement/confirm_delete.html", reverse_lazy("goal_list")

    def get_queryset(self):
        return TaskList.objects.filter(user=self.request.user)

    def form_valid(self, form):
        deleted_id = self.object.pk
        response = super().form_valid(form)
        if self.request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": True, "deleted_id": deleted_id})
        messages.success(self.request, "Task list deleted.")
        return response