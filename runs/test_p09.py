from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from api_requests.models import APIRequest
from request_collections.models import Collection
from runs.models import CollectionRun, Run
from runs.reporting import compare_collection_runs, compute_analytics, filter_collection_runs
from workspaces.models import Environment, Workspace

User = get_user_model()


class Phase9ReportingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="p09user", password="password123")
        self.other_user = User.objects.create_user(username="other", password="password123")
        self.workspace = Workspace.objects.create(name="P09 WS", owner=self.user)
        self.other_ws = Workspace.objects.create(name="Other WS", owner=self.other_user)
        self.env = Environment.objects.create(name="Local", workspace=self.workspace)
        self.collection = Collection.objects.create(name="P09 Col", workspace=self.workspace)
        self.other_col = Collection.objects.create(name="Other Col", workspace=self.other_ws)

        now = timezone.now()
        self.run_ok = CollectionRun.objects.create(
            collection=self.collection,
            environment=self.env,
            triggered_by=self.user,
            status=CollectionRun.STATUS_COMPLETED,
            summary={"passed_count": 3, "failed_count": 0},
            started_at=now - timedelta(seconds=2),
            finished_at=now,
        )
        self.run_fail = CollectionRun.objects.create(
            collection=self.collection,
            environment=self.env,
            triggered_by=self.user,
            status=CollectionRun.STATUS_FAILED,
            summary={"passed_count": 1, "failed_count": 2},
            started_at=now - timedelta(seconds=5),
            finished_at=now,
        )
        self.other_run = CollectionRun.objects.create(
            collection=self.other_col,
            triggered_by=self.other_user,
            status=CollectionRun.STATUS_COMPLETED,
        )

        api_req = APIRequest.objects.create(
            workspace=self.workspace,
            name="Get Products",
            method="GET",
            url="http://127.0.0.1:8001/products/",
        )
        Run.objects.create(api_request=api_req, status_code=200, response_time_ms=100.0)
        Run.objects.create(api_request=api_req, status_code=200, response_time_ms=200.0)

    def test_filter_collection_runs_respects_ownership_and_filters(self):
        qs = filter_collection_runs(
            self.user,
            collection_id=self.collection.pk,
            status=CollectionRun.STATUS_FAILED,
            environment_id=self.env.pk,
        )
        self.assertEqual(list(qs), [self.run_fail])

    def test_compute_analytics_metrics(self):
        metrics = compute_analytics(self.user)
        self.assertEqual(metrics["total_runs"], 2)
        self.assertEqual(metrics["completed_runs"], 1)
        self.assertEqual(metrics["failed_runs"], 1)
        self.assertEqual(metrics["pass_rate"], 50.0)
        self.assertEqual(metrics["avg_response_ms"], 150.0)

    def test_compare_collection_runs(self):
        diff = compare_collection_runs(self.run_fail, self.run_ok)
        self.assertTrue(diff["status_changed"])
        self.assertEqual(diff["passed_delta"], -2)
        self.assertEqual(diff["failed_delta"], 2)
        self.assertEqual(diff["new_failures"], 2)
        self.assertIsNotNone(diff["duration_delta_ms"])

    def test_analytics_and_compare_views_enforce_ownership(self):
        self.client.login(username="p09user", password="password123")
        resp = self.client.get(reverse("run-analytics"))
        self.assertEqual(resp.status_code, 200)

        resp_compare = self.client.get(
            reverse("run-compare", args=[self.run_fail.pk, self.run_ok.pk])
        )
        self.assertEqual(resp_compare.status_code, 200)

        resp_forbidden = self.client.get(
            reverse("run-compare", args=[self.run_fail.pk, self.other_run.pk])
        )
        self.assertEqual(resp_forbidden.status_code, 404)
