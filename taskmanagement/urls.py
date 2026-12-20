from django.urls import path
from . import views

app_name = "taskmanagement"

urlpatterns = [
    path("", views.tasklist_list, name="tasklist_list"),
    path("lists/create/", views.tasklist_create, name="tasklist_create"),
    path("lists/<int:pk>/", views.tasklist_detail, name="tasklist_detail"),
    path("lists/<int:pk>/edit/", views.tasklist_update, name="tasklist_update"),
    path("lists/<int:pk>/delete/", views.tasklist_delete, name="tasklist_delete"),
    path("lists/<int:pk>/modal-save/", views.tasklist_modal_save, name="tasklist_modal_save"),
    path("lists/modal-create/", views.tasklist_modal_create, name="tasklist_modal_create"),

    path("lists/<int:tasklist_pk>/tasks/add/", views.task_create, name="task_create"),
    path("tasks/<int:pk>/edit/", views.task_update, name="task_update"),
    path("tasks/<int:pk>/toggle/", views.task_toggle, name="task_toggle"),
    path("tasks/<int:pk>/delete/", views.task_delete, name="task_delete"),
    path("tasks/modal-create/", views.task_modal_create, name="task_modal_create"),
    path("lists/<int:pk>/modal-delete/", views.tasklist_modal_delete, name="tasklist_modal_delete"),
]