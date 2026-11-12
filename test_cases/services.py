
def get_json_path_value(data, path):
    """
    Retrieve a value from nested JSON data using dot notation.
    Supports dictionary keys and numeric list indexes.
    """
    keys = path.split(".")
    current_value = data

    for key in keys:
        if isinstance(current_value, dict):
            if key not in current_value:
                raise ValueError(
                    f"JSON path '{path}' does not exist."
                )
            current_value = current_value[key]

        elif isinstance(current_value, list):
            try:
                index = int(key)
            except ValueError:
                raise ValueError(
                    f"Expected a numeric list index in JSON path '{path}'."
                )

            if index < 0 or index >= len(current_value):
                raise ValueError(
                    f"List index '{index}' is out of range in JSON path '{path}'."
                )

            current_value = current_value[index]

        else:
            raise ValueError(
                f"Cannot access '{key}' because the current value is not an object or list."
            )

    return current_value



def get_required_configuration(assertion, key):
    """
    Retrieve a required configuration value.
    """
    configuration = assertion.configuration

    if not isinstance(configuration, dict):
        raise ValueError(
            "Assertion configuration must be a JSON object."
        )

    if key not in configuration:
        raise ValueError(
            f"Missing required configuration: '{key}'."
        )

    value = configuration[key]

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"Configuration '{key}' must be a non-empty string."
        )

    return value


def make_result(passed, expected, actual, message):
    """
    Return a consistent assertion evaluation result.
    """
    return {
        "passed": passed,
        "expected_value": expected,
        "actual_value": actual,
        "message": message,
    }


def evaluate_assertion(assertion, response, response_time_ms):
    """
    Evaluate one assertion against an API response.
    """

    # 1. Status code equals
    if assertion.assertion_type == "status_equals":
        expected = assertion.expected_value
        actual = response.status_code
        passed = actual == expected

        return make_result(
            passed,
            expected,
            actual,
            f"Expected status {expected}, received {actual}.",
        )

    # 2. Response header exists
    if assertion.assertion_type == "header_exists":
        header = get_required_configuration(assertion, "header")
        passed = header in response.headers

        return make_result(
            passed,
            True,
            passed,
            f"Header '{header}' "
            f"{'exists' if passed else 'does not exist'}.",
        )

    # 3. Response header equals
    if assertion.assertion_type == "header_equals":
        header = get_required_configuration(assertion, "header")
        expected = assertion.expected_value
        actual = response.headers.get(header)
        passed = actual == expected

        return make_result(
            passed,
            expected,
            actual,
            f"Header '{header}' comparison "
            f"{'passed' if passed else 'failed'}.",
        )

    # 4. Response body contains text
    if assertion.assertion_type == "contains_text":
        expected = assertion.expected_value
        passed = expected in response.text

        return make_result(
            passed,
            expected,
            passed,
            f"Response {'contains' if passed else 'does not contain'} "
            f"the expected text.",
        )

    # 5. Response time is below threshold
    if assertion.assertion_type == "response_time_less_than":
        expected = assertion.expected_value
        actual = response_time_ms
        passed = actual < expected

        return make_result(
            passed,
            expected,
            actual,
            f"Expected response time below {expected} ms, "
            f"received {actual} ms.",
        )

    # 6. JSON path exists
    if assertion.assertion_type == "json_path_exists":
        path = get_required_configuration(assertion, "json_path")

        try:
            data = response.json()
            get_json_path_value(data, path)
            passed = True

        except (ValueError, TypeError):
            passed = False

        return make_result(
            passed,
            True,
            passed,
            (
                f"JSON path '{path}' exists."
                if passed
                else (
                    f"JSON path '{path}' does not exist "
                    "or the response contains invalid JSON."
                )
            ),
        )

    # 7. JSON path equals
    if assertion.assertion_type == "json_path_equals":
        path = get_required_configuration(assertion, "json_path")
        expected = assertion.expected_value

        try:
            data = response.json()
            actual = get_json_path_value(data, path)
            passed = actual == expected

        except (ValueError, TypeError):
            actual = None
            passed = False

        return make_result(
            passed,
            expected,
            actual,
            f"JSON path '{path}' comparison "
            f"{'passed' if passed else 'failed or response JSON is invalid'}.",
        )

    raise ValueError(
        f"Unsupported assertion type: {assertion.assertion_type}"
    )
