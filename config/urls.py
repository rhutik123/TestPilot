"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Avg, Count, Q
from django.shortcuts import render
from django.urls import path, include
from django.views.generic import CreateView

from api_requests.models import APIRequest
from request_collections.models import Collection
from runs.models import Run
from workspaces.models import Workspace


def home_view(request):
    context = {}
    if request.user.is_authenticated:
        workspaces = Workspace.objects.filter(owner=request.user).order_by("-created_at")[:6]
        collections = Collection.objects.filter(workspace__owner=request.user).select_related("workspace")[:5]
        requests_qs = APIRequest.objects.filter(workspace__owner=request.user)
        runs_qs = Run.objects.filter(api_request__workspace__owner=request.user).select_related("api_request")

        agg = runs_qs.aggregate(
            total=Count("id"),
            passed=Count("id", filter=Q(status_code__gte=200, status_code__lt=400)),
            avg_ms=Avg("response_time_ms"),
        )
        total_execs = agg["total"] or 0
        passed_execs = agg["passed"] or 0
        pass_rate = round((passed_execs / total_execs) * 100, 1) if total_execs > 0 else None
        avg_ms = round(agg["avg_ms"], 1) if agg["avg_ms"] is not None else None

        context = {
            "workspaces": workspaces,
            "collections": collections,
            "recent_runs": runs_qs[:8],
            "total_requests": requests_qs.count(),
            "total_executions": total_execs,
            "pass_rate": pass_rate,
            "avg_response_ms": avg_ms,
        }
    return render(request, "home.html", context)


urlpatterns = [
    path("", home_view, name="home"),
    path("admin/", admin.site.urls),
    path(
        "accounts/register/",
        CreateView.as_view(
            template_name="registration/register.html",
            form_class=UserCreationForm,
            success_url="/accounts/login/",
        ),
        name="register",
    ),
    path("accounts/", include("django.contrib.auth.urls")),
    path("workspaces/", include("workspaces.urls")),
    path("", include("api_requests.urls")),
    path("runs/", include("runs.urls")),
    path("", include("test_cases.urls")),
    path("", include("request_collections.urls")),
]