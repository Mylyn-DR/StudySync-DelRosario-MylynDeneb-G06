from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TaskForm, TaskListForm
from .models import Task, TaskList, Visibility

@login_required
def tasklist_list(request):
    """Show the user's own task lists."""
    tasklists = TaskList.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "taskmanagement/tasklist_list.html", {"tasklists": tasklists})

@login_required
def tasklist_detail(request, pk):
    """View a task list and its tasks. Allows owner OR anyone if visibility is PUBLIC."""
    tasklist = get_object_or_404(
        TaskList.objects.filter(Q(user=request.user) | Q(visibility=Visibility.PUBLIC)),
        pk=pk,
    )
    tasks = tasklist.tasks.all().order_by("is_completed", "-created_at")
    is_owner = tasklist.user == request.user
    task_form = TaskForm() if is_owner else None

    return render(
        request,
        "taskmanagement/tasklist_detail.html",
        {
            "tasklist": tasklist,
            "tasks": tasks,
            "is_owner": is_owner,
            "task_form": task_form,
        },
    )

@login_required
def tasklist_create(request):
    if request.method == "POST":
        form = TaskListForm(request.POST)
        if form.is_valid():
            tasklist = form.save(commit=False)
            tasklist.user = request.user
            tasklist.save()
            messages.success(request, "Task list created!")
            return redirect("taskmanagement:tasklist_detail", pk=tasklist.pk)
    else:
        form = TaskListForm()
    return render(request, "taskmanagement/tasklist_form.html", {"form": form, "action": "Create"})

@login_required
def tasklist_update(request, pk):
    tasklist = get_object_or_404(TaskList, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskListForm(request.POST, instance=tasklist)
        if form.is_valid():
            form.save()
            messages.success(request, "Task list updated!")
            return redirect("taskmanagement:tasklist_detail", pk=tasklist.pk)
    else:
        form = TaskListForm(instance=tasklist)
    return render(
        request,
        "taskmanagement/tasklist_form.html",
        {"form": form, "action": "Update", "tasklist": tasklist},
    )

@login_required
def tasklist_delete(request, pk):
    tasklist = get_object_or_404(TaskList, pk=pk, user=request.user)
    if request.method == "POST":
        tasklist.delete()
        messages.success(request, "Task list deleted!")
        return redirect("taskmanagement:tasklist_list")
    return render(request, "taskmanagement/tasklist_confirm_delete.html", {"tasklist": tasklist})


@login_required
def task_create(request, tasklist_pk):
    tasklist = get_object_or_404(TaskList, pk=tasklist_pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.tasklist = tasklist
            # Keep status & checkbox roughly in sync
            if task.is_completed:
                task.task_status = Task.StatusChoices.DONE
            task.save()
            messages.success(request, "Task added!")
            return redirect("taskmanagement:tasklist_detail", pk=tasklist.pk)
    else:
        form = TaskForm()
    return render(
        request,
        "taskmanagement/task_form.html",
        {"form": form, "tasklist": tasklist, "action": "Add"},
    )

@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            updated_task = form.save(commit=False)
            if updated_task.task_status == Task.StatusChoices.DONE:
                updated_task.is_completed = True
            updated_task.save()
            messages.success(request, "Task updated!")
            return redirect("taskmanagement:tasklist_detail", pk=task.tasklist.pk)
    else:
        form = TaskForm(instance=task)
    return render(
        request,
        "taskmanagement/task_form.html",
        {"form": form, "tasklist": task.tasklist, "action": "Update", "task": task},
    )

@login_required
def task_toggle(request, pk):
    """Quick POST endpoint to check/uncheck a task right from the detail page."""
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    if request.method == "POST":
        task.is_completed = not task.is_completed
        task.task_status = (
            Task.StatusChoices.DONE if task.is_completed else Task.StatusChoices.TODO
        )
        task.save()
    return redirect("taskmanagement:tasklist_detail", pk=task.tasklist.pk)

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, tasklist__user=request.user)
    tasklist_pk = task.tasklist.pk
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted!")
        return redirect("taskmanagement:tasklist_detail", pk=tasklist_pk)
    return render(request, "taskmanagement/task_confirm_delete.html", {"task": task})