from django.urls import path

from . import views

urlpatterns = [
    path("", views.run_history, name="run-history"),
    path("analytics/", views.analytics_dashboard, name="run-analytics"),
    path("compare/<int:run_id>/<int:other_id>/", views.compare_runs, name="run-compare"),
    path("<int:run_id>/", views.run_detail, name="run-detail"),
]
