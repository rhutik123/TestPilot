
from django.urls import path

from . import views

urlpatterns = [
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/",
        views.test_case_list,
        name="test-case-list",
    ),
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/create/",
        views.test_case_create,
        name="test-case-create",
    ),
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/<int:test_case_id>/",
        views.test_case_detail,
        name="test-case-detail",
    ),
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/<int:test_case_id>/assertions/create/",
        views.assertion_create,
        name="assertion-create",
    ),
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/<int:test_case_id>/assertions/<int:assertion_id>/edit/",
        views.assertion_edit,
        name="assertion-edit",
    ),
    path(
        "workspaces/<int:workspace_id>/requests/<int:api_request_id>/test-cases/<int:test_case_id>/assertions/<int:assertion_id>/delete/",
        views.assertion_delete,
        name="assertion-delete",
    ),
]
