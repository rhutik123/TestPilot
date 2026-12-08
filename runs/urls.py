from django.urls import path

from . import views

urlpatterns = [
    path("", views.run_history, name="run-history"),
    path("<int:run_id>/", views.run_detail, name="run-detail"),
]