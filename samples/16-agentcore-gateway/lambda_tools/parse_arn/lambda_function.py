"""
Parse and validate AWS ARNs.
Returns the components of an ARN: partition, service, region, account, resource.
"""
import json
import re


def handler(event, context):
    """
    Parse an AWS ARN into its components.

    Args:
        event: {"arn": "arn:aws:s3:::my-bucket"}

    Returns:
        {
            "valid": bool,
            "partition": str,
            "service": str,
            "region": str,
            "account_id": str,
            "resource": str,
            "resource_type": str (optional),
            "error": str (if invalid)
        }
    """
    arn = event.get("arn", "")

    if not arn:
        return {
            "valid": False,
            "error": "ARN is required"
        }

    # ARN format: arn:partition:service:region:account-id:resource
    # or: arn:partition:service:region:account-id:resource-type/resource-id
    # or: arn:partition:service:region:account-id:resource-type:resource-id

    arn_pattern = r'^arn:([^:]+):([^:]+):([^:]*):([^:]*):(.*)'
    match = re.match(arn_pattern, arn)

    if not match:
        return {
            "valid": False,
            "error": f"Invalid ARN format. Expected: arn:partition:service:region:account:resource"
        }

    partition, service, region, account_id, resource = match.groups()

    result = {
        "valid": True,
        "partition": partition,
        "service": service,
        "region": region or "(global)",
        "account_id": account_id or "(not applicable)",
        "resource": resource
    }

    # Try to parse resource type from resource
    # Formats: resource-type/resource-id or resource-type:resource-id
    if "/" in resource:
        parts = resource.split("/", 1)
        result["resource_type"] = parts[0]
        result["resource_id"] = parts[1]
    elif ":" in resource:
        parts = resource.split(":", 1)
        result["resource_type"] = parts[0]
        result["resource_id"] = parts[1]

    return result
