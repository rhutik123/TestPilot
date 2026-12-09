from datetime import timedelta
from unittest.mock import patch

import httpx
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone

from request_collections.models import Collection
from runs.models import CollectionRun, CollectionSchedule, Notification
from runs.tasks import dispatch_due_schedules, execute_collection_task
from workspaces.models import Workspace

User = get_user_model()


@override_settings(CELERY_TASK_ALWAYS_EAGER=True, CELERY_TASK_EAGER_PROPAGATES=True)
class Phase8CeleryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="p08user", password="password123")
        self.workspace = Workspace.objects.create(name="P08 Workspace", owner=self.user)
        self.collection = Collection.objects.create(
            name="P08 Collection",
            workspace=self.workspace,
        )

    @patch("runs.tasks.execute_collection")
    def test_async_collection_run_completes_and_notifies(self, mock_execute):
        mock_execute.return_value = {
            "steps": [
                {"status": "passed"},
                {"status": "passed"},
            ]
        }
        collection_run = CollectionRun.objects.create(
            collection=self.collection,
            triggered_by=self.user,
        )

        execute_collection_task.delay(collection_run.pk)

        collection_run.refresh_from_db()
        self.assertEqual(collection_run.status, CollectionRun.STATUS_COMPLETED)
        self.assertEqual(collection_run.summary["passed_count"], 2)
        self.assertEqual(collection_run.summary["failed_count"], 0)
        self.assertIsNotNone(collection_run.started_at)
        self.assertIsNotNone(collection_run.finished_at)

        notification = Notification.objects.get(collection_run=collection_run)
        self.assertEqual(notification.user, self.user)
        self.assertEqual(notification.level, Notification.LEVEL_SUCCESS)

    @patch("runs.tasks.execute_collection")
    def test_non_retryable_error_marks_run_failed_without_retry(self, mock_execute):
        mock_execute.side_effect = ValueError("Invalid configuration")
        collection_run = CollectionRun.objects.create(
            collection=self.collection,
            triggered_by=self.user,
        )

        execute_collection_task.delay(collection_run.pk)

        collection_run.refresh_from_db()
        self.assertEqual(collection_run.status, CollectionRun.STATUS_FAILED)
        self.assertEqual(mock_execute.call_count, 1)
        notification = Notification.objects.get(collection_run=collection_run)
        self.assertEqual(notification.level, Notification.LEVEL_ERROR)

    @patch("runs.tasks.execute_collection")
    def test_transient_network_error_retries_up_to_max(self, mock_execute):
        mock_execute.side_effect = httpx.ConnectTimeout("Timed out")
        collection_run = CollectionRun.objects.create(
            collection=self.collection,
            triggered_by=self.user,
        )

        from celery.exceptions import Retry

        with self.assertRaises(Retry):
            execute_collection_task.delay(collection_run.pk)

        self.assertEqual(mock_execute.call_count, 1)

    @patch("runs.tasks.execute_collection")
    def test_dispatch_due_schedules_runs_and_prevents_duplicates(self, mock_execute):
        mock_execute.return_value = {"steps": [{"status": "passed"}]}
        schedule = CollectionSchedule.objects.create(
            collection=self.collection,
            created_by=self.user,
            interval_minutes=30,
            is_enabled=True,
            next_run_at=timezone.now() - timedelta(minutes=1),
        )

        dispatched = dispatch_due_schedules()
        self.assertEqual(len(dispatched), 1)

        schedule.refresh_from_db()
        self.assertIsNotNone(schedule.last_run_at)
        self.assertGreater(schedule.next_run_at, timezone.now())
        self.assertFalse(schedule.is_dispatching)

        # Calling again immediately should not dispatch a duplicate
        dispatched_again = dispatch_due_schedules()
        self.assertEqual(dispatched_again, [])
