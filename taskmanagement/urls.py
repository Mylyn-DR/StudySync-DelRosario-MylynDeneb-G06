from django.urls import path
from . import views

urlpatterns = [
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