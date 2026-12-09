from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Workspace
from .forms import WorkspaceForm
from django.shortcuts import redirect

# Create your views here.

@login_required
def workspace_list(request):
    workspaces = Workspace.objects.filter(
        owner = request.user
    )

    return render(
        request, "workspaces/workspace_list.html",
        {"workspaces":workspaces}
    )

@login_required
def workspace_detail(request, pk):
    workspace = get_object_or_404(
        Workspace,
        pk=pk,
        owner=request.user
    )

    return render(
        request,
        "workspaces/workspace_detail.html",
        {"workspace": workspace}
    )

@login_required
def workspace_create(request):

    if request.method == "POST":
        form = WorkspaceForm(request.POST)

        if form.is_valid():
            workspace = form.save(commit=False)
            workspace.owner = request.user
            workspace.save()

            return redirect("workspace-list")

    else:
        form = WorkspaceForm()

    return render(
        request,
        "workspaces/workspace_form.html",
        {"form": form}
    )


@login_required
def workspace_members(request, pk):
    from django.contrib.auth import get_user_model
    from workspaces.models import WorkspaceMember

    workspace = get_object_or_404(Workspace, pk=pk, owner=request.user)
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        role = request.POST.get("role", WorkspaceMember.ROLE_VIEWER)
        User = get_user_model()
        try:
            member_user = User.objects.get(username=username)
            WorkspaceMember.objects.update_or_create(
                workspace=workspace,
                user=member_user,
                defaults={"role": role},
            )
            return redirect("workspace-members", pk=workspace.pk)
        except User.DoesNotExist:
            error = f"User '{username}' not found."

    members = workspace.members.select_related("user").all()
    return render(
        request,
        "workspaces/workspace_members.html",
        {"workspace": workspace, "members": members, "error": error},
    )
