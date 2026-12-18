from django.urls import path
from . import views

urlpatterns = [
    path("goals/", views.GoalListView.as_view(), name="goal_list"),
    path("goals/new/", views.GoalCreateView.as_view(), name="goal_create"),
    path("goals/<int:pk>/edit/", views.GoalUpdateView.as_view(), name="goal_update"),
    path("goals/<int:pk>/delete/", views.GoalDeleteView.as_view(), name="goal_delete"),
    path("goals/<int:pk>/tree/", views.GoalHierarchyView.as_view(), name="goal_hierarchy"),

    path("milestones/new/", views.MilestoneCreateView.as_view(), name="milestone_create"),
    path("milestones/<int:pk>/edit/", views.MilestoneUpdateView.as_view(), name="milestone_update"),
    path("milestones/<int:pk>/delete/", views.MilestoneDeleteView.as_view(), name="milestone_delete"),
    path("milestones/<int:pk>/tree/", views.MilestoneHierarchyView.as_view(), name="milestone_hierarchy"),
    
    path("tasklists/", views.GoalListView.as_view(), name="tasklist_list"),
    path("tasklists/new/", views.TaskListCreateView.as_view(), name="tasklist_create"),
    path("tasklists/<int:tasklist_pk>/tasks/new/", views.TaskCreateView.as_view(), name="task_create"),
    path("tasklists/<int:pk>/tree/", views.TaskListHierarchyView.as_view(), name="tasklist_hierarchy"),
    path("tasklists/<int:pk>/tree/", views.TaskListHierarchyView.as_view(), name="tasklist_hierarchy"),
    path("tasklists/<int:pk>/delete/", views.TaskListDeleteView.as_view(), name="tasklist_delete"),
    path("tasks/<int:pk>/toggle/", views.task_toggle_complete, name="task_toggle"),
    path("tasks/<int:pk>/status/", views.task_update_status, name="task_update_status"),
    path("tasks/<int:pk>/delete/", views.task_delete, name="task_delete"),
    path("tasks/<int:pk>/edit-modal/", views.task_update_modal, name="task_update_modal"),
]