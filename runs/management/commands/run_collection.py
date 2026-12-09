import sys

from django.core.management.base import BaseCommand, CommandError

from request_collections.models import Collection
from runs.execution import execute_collection


class Command(BaseCommand):
    help = "Run a TestPilot collection synchronously for CI/CD pipelines."

    def add_arguments(self, parser):
        parser.add_argument("collection_id", type=int, help="ID of the Collection to run")
        parser.add_argument(
            "--continue-on-failure",
            action="store_true",
            help="Continue executing remaining steps if a step fails",
        )

    def handle(self, *args, **options):
        collection_id = options["collection_id"]
        try:
            collection = Collection.objects.get(pk=collection_id)
        except Collection.DoesNotExist as exc:
            raise CommandError(f"Collection {collection_id} does not exist.") from exc

        result = execute_collection(
            collection,
            stop_on_failure=not options["continue_on_failure"],
        )
        steps = result.get("steps", [])
        failed = sum(1 for s in steps if s.get("status") == "failed")
        passed = sum(1 for s in steps if s.get("status") == "passed")

        self.stdout.write(
            f"Collection '{collection.name}': {passed} passed, {failed} failed, {len(steps)} total."
        )
        if failed > 0:
            sys.exit(1)
