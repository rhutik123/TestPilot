from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from workspaces.models import Workspace
from django.db.models import Max
from .forms import CollectionForm
from .models import Collection, CollectionRequest
from django.db.models import F
from django.views.decorators.http import require_POST
from api_requests.models import APIRequest

# Create your views here.

@login_required
def collection_list(request, workspace_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user
    )

    collections = workspace.collections.all()

    return render(request, "request_collections/collection_list.html", {'workspace':workspace, 'collections':collections})

@login_required
def collection_create(request, workspace_id):
    workspace = get_object_or_404(
            Workspace,
            pk=workspace_id,
            owner=request.user
        )

    if request.method == "POST":
        form = CollectionForm(request.POST)

        if form.is_valid():
            collection = form.save(commit=False)
            collection.workspace = workspace
            collection.save()

            return redirect("collection-list", workspace_id=workspace.id)

    else:
        form = CollectionForm

    return render(request, "request_collections/collection_form.html", {"form":form, "workspace":workspace})



@login_required
def collection_detail(request, workspace_id, collection_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user,
    )

    collection = get_object_or_404(
        Collection,
        pk=collection_id,
        workspace=workspace,
    )

    available_requests = APIRequest.objects.filter(
        workspace=workspace,
    ).exclude(
        collections=collection,
    )

    collection_items = collection.collection_items.select_related(
        "api_request"
    ).order_by("position", "id")

    return render(
        request,
        "request_collections/collection_detail.html",
        {
            "workspace": workspace,
            "collection": collection,
            "available_requests": available_requests,
            "collection_items": collection_items,
        },
    )


@login_required
@require_POST
def collection_add_request(request, workspace_id, collection_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user,
    )

    collection = get_object_or_404(
        Collection,
        pk=collection_id,
        workspace=workspace,
    )

    api_request_id = request.POST.get("api_request_id")

    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace=workspace,
    )

    with transaction.atomic():
        existing = CollectionRequest.objects.filter(
            collection=collection,
            api_request=api_request,
        ).exists()

        if not existing:
            current_max = collection.collection_items.aggregate(
                max_position=Max("position")
            )["max_position"]

            next_position = (
                1 if current_max is None else current_max + 1
            )

            CollectionRequest.objects.create(
                collection=collection,
                api_request=api_request,
                position=next_position,
            )

            collection.save()

    return redirect(
        "collection-detail",
        workspace_id=workspace.id,
        collection_id=collection.id,
    )


@login_required
@require_POST
def collection_remove_request(
    request,
    workspace_id,
    collection_id,
    request_id,
):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user,
    )

    collection = get_object_or_404(
        Collection,
        pk=collection_id,
        workspace=workspace,
    )

    collection_item = get_object_or_404(
        CollectionRequest,
        collection=collection,
        api_request_id=request_id,
    )

    with transaction.atomic():
        collection_item.delete()

        remaining_items = collection.collection_items.order_by(
            "position",
            "id",
        )

        for position, item in enumerate(remaining_items, start=1):
            item.position = position

        CollectionRequest.objects.bulk_update(
            remaining_items,
            ["position"],
        )

        collection.save()

    return redirect(
        "collection-detail",
        workspace_id=workspace.id,
        collection_id=collection.id,
    )


@login_required
@require_POST
def collection_move_request(
    request,
    workspace_id,
    collection_id,
    item_id,
    direction,
):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user,
    )

    collection = get_object_or_404(
        Collection,
        pk=collection_id,
        workspace=workspace,
    )

    if direction not in ("up", "down"):
        return redirect(
            "collection-detail",
            workspace_id=workspace.id,
            collection_id=collection.id,
        )

    with transaction.atomic():
        current_item = get_object_or_404(
            CollectionRequest.objects.select_for_update(),
            pk=item_id,
            collection=collection,
        )

        if direction == "up":
            adjacent_item = (
                CollectionRequest.objects
                .filter(
                    collection=collection,
                    position__lt=current_item.position,
                )
                .order_by("-position", "-id")
                .first()
            )
        else:
            adjacent_item = (
                CollectionRequest.objects
                .filter(
                    collection=collection,
                    position__gt=current_item.position,
                )
                .order_by("position", "id")
                .first()
            )

        if adjacent_item:
            current_position = current_item.position

            current_item.position = adjacent_item.position
            adjacent_item.position = current_position

            current_item.save(update_fields=["position"])
            adjacent_item.save(update_fields=["position"])

    return redirect(
        "collection-detail",
        workspace_id=workspace.id,
        collection_id=collection.id,
    )
