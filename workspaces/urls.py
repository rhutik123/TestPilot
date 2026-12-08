from django.urls import path

from . import views

urlpatterns = [
    path("", views.workspace_list, name="workspace-list"),
    path("<int:pk>/", views.workspace_detail, name="workspace-detail"),
    path("create/", views.workspace_create, name="workspace-create")
]