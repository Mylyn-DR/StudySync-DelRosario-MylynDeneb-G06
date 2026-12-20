from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from .forms import TaskForm, TaskListForm
from .models import Task, TaskList, Visibility
import json

@login_required
def tasklist_modal_create(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    new_title = (payload.get("title") or "").strip()
    if not new_title:
        return JsonResponse({"ok": False, "error": "Title is required"}, status=400)

    tasklist = TaskList.objects.create(
        user=request.user,
        title=new_title,
        desc=(payload.get("desc") or "").strip(),
        visibility=payload.get("visibility") or Visibility.PRIVATE,
    )

    for item in payload.get("tasks", []):
        title = (item.get("title") or "").strip()
        if not title:
            continue
        is_completed = bool(item.get("is_completed", False))
        task_status = item.get("task_status") or (
            Task.StatusChoices.DONE if is_completed else Task.StatusChoices.TODO
        )
        Task.objects.create(
            tasklist=tasklist,
            title=title,
            desc=(item.get("desc") or "").strip(),
            is_completed=is_completed,
            task_status=task_status,
        )

    return JsonResponse({"ok": True, "id": tasklist.pk})


@login_required
def tasklist_modal_save(request, pk):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    tasklist = get_object_or_404(TaskList, pk=pk, user=request.user)
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    if tasklist.title != "Unfiled & Unsorted":
        new_title = (payload.get("title") or "").strip()

        if new_title:
            tasklist.title = new_title
        tasklist.desc = (payload.get("desc") or "").strip()
        tasklist.visibility = payload.get("visibility") or tasklist.visibility
        tasklist.save(update_fields=["title", "desc", "visibility", "updated_at"]) 

    deleted_ids = payload.get("deleted_ids", [])
    if deleted_ids:
        Task.objects.filter(tasklist=tasklist, pk__in=deleted_ids).delete()

    for item in payload.get("tasks", []):
        title = (item.get("title") or "").strip()
        if not title:
            continue
        is_completed = bool(item.get("is_completed", False))
        task_status = item.get("task_status") or (
            Task.StatusChoices.DONE if is_completed else Task.StatusChoices.TODO
        )
        task_id = item.get("id")

        if task_id:
            Task.objects.filter(tasklist=tasklist, pk=task_id).update(
                title=title,
                desc=(item.get("desc") or "").strip(),
                is_completed=is_completed,
                task_status=task_status,
            )
        else:
            Task.objects.create(
                tasklist=tasklist,
                title=title,
                desc=(item.get("desc") or "").strip(),
                is_completed=is_completed,
                task_status=task_status,
            )

    return JsonResponse({"ok": True})

@login_required
def tasklist_list(request):
    all_lists = TaskList.objects.filter(user=request.user).order_by("-created_at")
    default_list = all_lists.filter(title="Unfiled & Unsorted").first()
    tasklists = all_lists.exclude(title="Unfiled & Unsorted")
    return render(
        request,
        "taskmanagement/tasklist_list.html",
        { "tasklists": tasklists, "default_list": default_list, },
    )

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
def task_modal_create(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    title = (payload.get("title") or "").strip()
    if not title:
        return JsonResponse({"ok": False, "error": "Task title is required"}, status=400)

    tasklist_id = payload.get("tasklist_id")
    if tasklist_id:
        tasklist = get_object_or_404(TaskList, pk=tasklist_id, user=request.user)
    else:
        # Sends unfiled tasks to the default list so Task.tasklist stays valid
        tasklist, _ = TaskList.objects.get_or_create(
            user=request.user,
            title="Unfiled & Unsorted",
            defaults={"visibility": Visibility.PRIVATE},
        )

    is_completed = bool(payload.get("is_completed", False))
    task_status = payload.get("task_status") or (
        Task.StatusChoices.DONE if is_completed else Task.StatusChoices.TODO
    )
    task = Task.objects.create(
        tasklist=tasklist,
        title=title,
        desc=(payload.get("desc") or "").strip(),
        is_completed=is_completed,
        task_status=task_status,
    )

    return JsonResponse({"ok": True, "id": task.pk})

@login_required
def tasklist_modal_delete(request, pk):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    tasklist = get_object_or_404(TaskList, pk=pk, user=request.user)
    if tasklist.title == "Unfiled & Unsorted":
        return JsonResponse({"ok": False, "error": "Cannot delete default list"}, status=400)
    tasklist.delete()
    return JsonResponse({"ok": True})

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