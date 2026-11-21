
from django.urls import path

from . import views

urlpatterns = [
    path(
        "workspaces/<int:workspace_id>/collections/",
        views.collection_list,
        name="collection-list",
    ),
    path(
        "workspaces/<int:workspace_id>/collections/create/",
        views.collection_create,
        name="collection-create",
    ),

    path(
        "workspaces/<int:workspace_id>/collections/<int:collection_id>/",
        views.collection_detail,
        name="collection-detail",
    ),
    path(
        "workspaces/<int:workspace_id>/collections/<int:collection_id>/add-request/",
        views.collection_add_request,
        name="collection-add-request",
    ),
    path(
        "workspaces/<int:workspace_id>/collections/<int:collection_id>/remove-request/<int:request_id>/",
        views.collection_remove_request,
        name="collection-remove-request",
    ),
    path(
    "workspaces/<int:workspace_id>/collections/<int:collection_id>/requests/<int:item_id>/move/<str:direction>/",
    views.collection_move_request,
    name="collection-move-request",
    ),
]
