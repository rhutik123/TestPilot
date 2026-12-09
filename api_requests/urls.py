from django.urls import path

from . import views


urlpatterns = [
    path(
        "workspaces/<int:workspace_id>/requests/",
        views.api_request_list,
        name="api-request-list"
    ),
    path(
        "workspaces/<int:workspace_id>/requests/create/",
        views.api_request_create,
        name="api-request-create"
    ),
    path("workspaces/<int:workspace_id>/requests/<int:request_id>/edit/", views.api_request_edit, name="api-request-edit"),
    path("workspaces/<int:workspace_id>/requests/<int:request_id>/execute/", views.api_request_execute, name="api-request-execute"),
    path("workspaces/<int:workspace_id>/requests/import-openapi/", views.api_request_import_openapi, name="api-request-import-openapi"),
    path("workspaces/<int:workspace_id>/requests/<int:request_id>/smoke-test/", views.api_request_smoke_test, name="api-request-smoke-test"),
]