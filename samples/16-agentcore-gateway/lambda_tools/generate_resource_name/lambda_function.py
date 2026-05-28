"""
Generate AWS resource names following best practices and naming conventions.
"""
import json
import re
import random
import string


def handler(event, context):
    """
    Generate AWS resource name following conventions.

    Args:
        event: {
            "resource_type": "s3" | "lambda" | "dynamodb" | "ec2" | "iam-role",
            "environment": "dev" | "staging" | "prod",
            "purpose": "string describing the resource purpose",
            "project": "project name" (optional),
            "include_random": bool (default: true)
        }

    Returns:
        {
            "suggested_name": str,
            "alternatives": [str],
            "constraints": {
                "max_length": int,
                "allowed_chars": str,
                "case": str
            }
        }
    """
    resource_type = event.get("resource_type", "").lower()
    environment = event.get("environment", "dev").lower()
    purpose = event.get("purpose", "").lower()
    project = event.get("project", "").lower()
    include_random = event.get("include_random", True)

    if not resource_type:
        return {"error": "resource_type is required"}

    if not purpose:
        return {"error": "purpose is required (describe what this resource does)"}

    # Clean purpose: remove special chars, replace spaces with hyphens
    purpose_clean = re.sub(r'[^a-z0-9\s-]', '', purpose)
    purpose_clean = re.sub(r'\s+', '-', purpose_clean).strip('-')

    # Clean project name if provided
    project_clean = ""
    if project:
        project_clean = re.sub(r'[^a-z0-9\s-]', '', project)
        project_clean = re.sub(r'\s+', '-', project_clean).strip('-')

    # Generate random suffix if requested
    random_suffix = ""
    if include_random:
        random_suffix = ''.join(random.choices(string.digits + string.ascii_lowercase, k=6))

    # Resource-specific naming rules
    naming_rules = {
        "s3": {
            "max_length": 63,
            "allowed_chars": "lowercase, numbers, hyphens",
            "case": "lowercase",
            "separator": "-",
            "pattern": "{project}-{purpose}-{env}-{random}"
        },
        "lambda": {
            "max_length": 64,
            "allowed_chars": "alphanumeric, hyphens, underscores",
            "case": "mixed",
            "separator": "-",
            "pattern": "{project}-{purpose}-{env}-{random}"
        },
        "dynamodb": {
            "max_length": 255,
            "allowed_chars": "alphanumeric, hyphens, underscores, periods",
            "case": "mixed",
            "separator": "-",
            "pattern": "{project}-{purpose}-{env}"
        },
        "ec2": {
            "max_length": 255,
            "allowed_chars": "alphanumeric, spaces, hyphens, underscores, periods",
            "case": "mixed",
            "separator": "-",
            "pattern": "{project}/{env}/{purpose}"
        },
        "iam-role": {
            "max_length": 64,
            "allowed_chars": "alphanumeric, hyphens, underscores",
            "case": "mixed",
            "separator": "-",
            "pattern": "{project}-{purpose}-{env}-role"
        },
    }

    if resource_type not in naming_rules:
        return {
            "error": f"Unsupported resource_type. Supported: {', '.join(naming_rules.keys())}"
        }

    rules = naming_rules[resource_type]
    sep = rules["separator"]

    # Build name components
    components = []
    if project_clean:
        components.append(project_clean)
    components.append(purpose_clean)
    components.append(environment)
    if include_random and resource_type in ["s3", "lambda"]:
        components.append(random_suffix)

    # Generate primary suggestion
    suggested_name = sep.join(components)

    # Apply case rules
    if rules["case"] == "lowercase":
        suggested_name = suggested_name.lower()

    # Truncate if needed
    max_len = rules["max_length"]
    if len(suggested_name) > max_len:
        suggested_name = suggested_name[:max_len].rstrip(sep)

    # Generate alternatives
    alternatives = []

    # Alternative 1: Different separator for some types
    if resource_type == "ec2":
        alt1 = f"{project_clean}/{environment}/{purpose_clean}".lower()
        alternatives.append(alt1[:max_len])

    # Alternative 2: Shorter version (no project)
    alt2_components = [purpose_clean, environment]
    if include_random and resource_type in ["s3", "lambda"]:
        alt2_components.append(random_suffix)
    alt2 = sep.join(alt2_components)
    if rules["case"] == "lowercase":
        alt2 = alt2.lower()
    alternatives.append(alt2[:max_len])

    # Alternative 3: With resource type prefix
    alt3_components = [resource_type] + components
    alt3 = sep.join(alt3_components)
    if rules["case"] == "lowercase":
        alt3 = alt3.lower()
    alternatives.append(alt3[:max_len])

    return {
        "suggested_name": suggested_name,
        "alternatives": alternatives,
        "constraints": {
            "max_length": rules["max_length"],
            "allowed_chars": rules["allowed_chars"],
            "case": rules["case"]
        },
        "length": len(suggested_name)
    }
