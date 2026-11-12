
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
import json

from api_requests.models import APIRequest

from .forms import AssertionForm, TestCaseForm
from .models import Assertion


@login_required
def test_case_list(request, workspace_id, api_request_id):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    test_cases = api_request.test_cases.all()

    return render(
        request,
        "test_cases/test_case_list.html",
        {
            "api_request": api_request,
            "workspace": api_request.workspace,
            "test_cases": test_cases,
        },
    )


@login_required
def test_case_create(request, workspace_id, api_request_id):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    if request.method == "POST":
        form = TestCaseForm(request.POST)

        if form.is_valid():
            test_case = form.save(commit=False)
            test_case.api_request = api_request
            test_case.save()

            return redirect(
                "test-case-list",
                workspace_id=workspace_id,
                api_request_id=api_request_id,
            )
    else:
        form = TestCaseForm()

    return render(
        request,
        "test_cases/test_case_form.html",
        {
            "form": form,
            "api_request": api_request,
            "workspace": api_request.workspace,
        },
    )


@login_required
def test_case_detail(request, workspace_id, api_request_id, test_case_id):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    test_case = get_object_or_404(
        api_request.test_cases,
        pk=test_case_id,
    )

    assertions = test_case.assertions.all()

    return render(
        request,
        "test_cases/test_case_detail.html",
        {
            "workspace": api_request.workspace,
            "api_request": api_request,
            "test_case": test_case,
            "assertions": assertions,
        },
    )


@login_required
def assertion_create(
    request,
    workspace_id,
    api_request_id,
    test_case_id,
):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    test_case = get_object_or_404(
        api_request.test_cases,
        pk=test_case_id,
    )

    if request.method == "POST":
        form = AssertionForm(request.POST)

        if form.is_valid():
            assertion = Assertion(
                test_case=test_case,
                assertion_type=form.cleaned_data["assertion_type"],
                expected_value=form.cleaned_data["expected_value"],
                configuration=form.cleaned_data["configuration"],
            )

            assertion.full_clean()
            assertion.save()

            return redirect(
                "test-case-detail",
                workspace_id=workspace_id,
                api_request_id=api_request_id,
                test_case_id=test_case_id,
            )
    else:
        form = AssertionForm()

    return render(
        request,
        "test_cases/assertion_form.html",
        {
            "form": form,
            "workspace": api_request.workspace,
            "api_request": api_request,
            "test_case": test_case,
        },
    )


@login_required
def assertion_edit(
    request,
    workspace_id,
    api_request_id,
    test_case_id,
    assertion_id,
):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    test_case = get_object_or_404(
        api_request.test_cases,
        pk=test_case_id,
    )

    assertion = get_object_or_404(
        test_case.assertions,
        pk=assertion_id,
    )

    if request.method == "POST":
        form = AssertionForm(request.POST)

        if form.is_valid():
            assertion.assertion_type = form.cleaned_data["assertion_type"]
            assertion.expected_value = form.cleaned_data["expected_value"]
            assertion.configuration = form.cleaned_data["configuration"]

            assertion.full_clean()
            assertion.save()

            return redirect(
                "test-case-detail",
                workspace_id=workspace_id,
                api_request_id=api_request_id,
                test_case_id=test_case_id,
            )
    else:
        configuration = assertion.configuration or {}

        if assertion.assertion_type in [
            Assertion.AssertionType.HEADER_EXISTS,
            Assertion.AssertionType.JSON_PATH_EXISTS,
        ]:
            expected_value = ""
        elif assertion.assertion_type == Assertion.AssertionType.JSON_PATH_EQUALS:
            expected_value = json.dumps(assertion.expected_value)
        else:
            expected_value = str(assertion.expected_value)

        form = AssertionForm(
            initial={
                "assertion_type": assertion.assertion_type,
                "expected_value": expected_value,
                "header": configuration.get("header", ""),
                "json_path": configuration.get("json_path", ""),
            }
        )

    return render(
        request,
        "test_cases/assertion_form.html",
        {
            "form": form,
            "workspace": api_request.workspace,
            "api_request": api_request,
            "test_case": test_case,
            "assertion": assertion,
        },
    )


@login_required
def assertion_delete(
    request,
    workspace_id,
    api_request_id,
    test_case_id,
    assertion_id,
):
    api_request = get_object_or_404(
        APIRequest,
        pk=api_request_id,
        workspace_id=workspace_id,
        workspace__owner=request.user,
    )

    test_case = get_object_or_404(
        api_request.test_cases,
        pk=test_case_id,
    )

    assertion = get_object_or_404(
        test_case.assertions,
        pk=assertion_id,
    )

    if request.method == "POST":
        assertion.delete()

    return redirect(
        "test-case-detail",
        workspace_id=workspace_id,
        api_request_id=api_request_id,
        test_case_id=test_case_id,
    )
