from django.urls import path
from . import views

urlpatterns = [
    path("goals/", views.GoalListView.as_view(), name="goal_list"),
    path("goals/new/", views.GoalCreateView.as_view(), name="goal_create"),
    path("goals/<int:pk>/edit/", views.GoalUpdateView.as_view(), name="goal_update"),
    path("goals/<int:pk>/delete/", views.GoalDeleteView.as_view(), name="goal_delete"),
    path("milestones/new/", views.MilestoneCreateView.as_view(), name="milestone_create"),
    path("milestones/<int:pk>/edit/", views.MilestoneUpdateView.as_view(), name="milestone_update"),
    path("milestones/<int:pk>/delete/", views.MilestoneDeleteView.as_view(), name="milestone_delete"),
    path("tasklists/", views.TaskListListView.as_view(), name="tasklist_list"),
    path("tasklists/new/", views.TaskListCreateView.as_view(), name="tasklist_create"),
    path("tasklists/<int:pk>/edit/", views.TaskListUpdateView.as_view(), name="tasklist_update"),
    path("tasklists/<int:pk>/delete/", views.TaskListDeleteView.as_view(), name="tasklist_delete"),
    path("tasklists/<int:tasklist_pk>/tasks/new/", views.TaskCreateView.as_view(), name="task_create"),
    path("tasks/<int:pk>/edit/", views.TaskUpdateView.as_view(), name="task_update"),
    path("tasks/<int:pk>/delete/", views.TaskDeleteView.as_view(), name="task_delete"),
    path("tasks/<int:pk>/toggle/", views.toggle_task, name="task_toggle"),
]