"""
Validate JSON syntax and structure.
Useful for validating IAM policies, CloudFormation templates, etc.
"""
import json


def handler(event, context):
    """
    Validate JSON syntax and optionally check for required fields.

    Args:
        event: {
            "json_string": '{"key": "value"}',
            "required_fields": ["key"] (optional)
        }

    Returns:
        {
            "valid": bool,
            "parsed": dict (if valid),
            "error": str (if invalid),
            "missing_fields": [str] (if required_fields provided)
        }
    """
    json_string = event.get("json_string", "")
    required_fields = event.get("required_fields", [])

    if not json_string:
        return {
            "valid": False,
            "error": "json_string is required"
        }

    # Try to parse JSON
    try:
        parsed = json.loads(json_string)
    except json.JSONDecodeError as e:
        return {
            "valid": False,
            "error": f"Invalid JSON syntax: {str(e)}"
        }

    result = {
        "valid": True,
        "parsed": parsed
    }

    # Check for required fields if specified
    if required_fields:
        if not isinstance(parsed, dict):
            result["valid"] = False
            result["error"] = "JSON must be an object to check for required fields"
            return result

        missing = [field for field in required_fields if field not in parsed]

        if missing:
            result["valid"] = False
            result["missing_fields"] = missing
            result["error"] = f"Missing required fields: {', '.join(missing)}"
        else:
            result["all_required_fields_present"] = True

    return result


def validate_iam_policy(policy_dict):
    """
    Additional validation for IAM policy structure.
    Returns list of warnings/errors.
    """
    issues = []

    # Check required top-level fields
    if "Version" not in policy_dict:
        issues.append("Missing 'Version' field (recommended: '2012-10-17')")

    if "Statement" not in policy_dict:
        issues.append("Missing 'Statement' field (required)")
        return issues

    # Validate Statement array
    if not isinstance(policy_dict["Statement"], list):
        issues.append("'Statement' must be an array")
        return issues

    # Check each statement
    for i, statement in enumerate(policy_dict["Statement"]):
        if "Effect" not in statement:
            issues.append(f"Statement {i}: Missing 'Effect' field")
        elif statement["Effect"] not in ["Allow", "Deny"]:
            issues.append(f"Statement {i}: Invalid Effect value (must be 'Allow' or 'Deny')")

        if "Action" not in statement and "NotAction" not in statement:
            issues.append(f"Statement {i}: Missing 'Action' or 'NotAction' field")

        if "Resource" not in statement and "NotResource" not in statement:
            issues.append(f"Statement {i}: Missing 'Resource' or 'NotResource' field")

    return issues
