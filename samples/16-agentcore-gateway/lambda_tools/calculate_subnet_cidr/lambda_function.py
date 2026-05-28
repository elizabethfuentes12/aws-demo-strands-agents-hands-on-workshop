"""
Calculate subnet CIDR ranges from a VPC CIDR block.
Uses the ipaddress library to perform real network calculations.
"""
import json
import ipaddress


def handler(event, context):
    """
    Calculate subnet CIDR ranges.

    Args:
        event: {
            "vpc_cidr": "10.0.0.0/16",
            "num_subnets": 4
        }

    Returns:
        {
            "vpc_cidr": str,
            "num_subnets": int,
            "subnets": [
                {"cidr": "10.0.0.0/18", "hosts": 16382, "range": "10.0.0.1 - 10.0.63.254"},
                ...
            ],
            "error": str (if invalid)
        }
    """
    vpc_cidr = event.get("vpc_cidr", "")
    num_subnets = event.get("num_subnets", 4)

    if not vpc_cidr:
        return {"error": "vpc_cidr is required"}

    if not isinstance(num_subnets, int) or num_subnets < 1 or num_subnets > 256:
        return {"error": "num_subnets must be between 1 and 256"}

    try:
        # Parse VPC CIDR
        vpc_network = ipaddress.ip_network(vpc_cidr, strict=False)

        # Calculate new prefix length for subnets
        # For example: /16 split into 4 subnets = /18 each
        import math
        bits_needed = math.ceil(math.log2(num_subnets))
        new_prefix = vpc_network.prefixlen + bits_needed

        if new_prefix > 28:  # AWS max subnet size is /28
            return {
                "error": f"Cannot split /{vpc_network.prefixlen} into {num_subnets} subnets. "
                         f"Would require /{new_prefix} which is too small (max /28 for AWS)."
            }

        # Generate subnets
        subnets = list(vpc_network.subnets(new_prefix=new_prefix))[:num_subnets]

        result = {
            "vpc_cidr": str(vpc_network),
            "num_subnets": num_subnets,
            "subnets": []
        }

        for subnet in subnets:
            # Calculate usable host range (excluding network and broadcast)
            hosts = list(subnet.hosts())
            usable_hosts = len(hosts)

            subnet_info = {
                "cidr": str(subnet),
                "prefix_length": subnet.prefixlen,
                "usable_hosts": usable_hosts,
                "network_address": str(subnet.network_address),
                "broadcast_address": str(subnet.broadcast_address)
            }

            if usable_hosts > 0:
                subnet_info["first_usable"] = str(hosts[0])
                subnet_info["last_usable"] = str(hosts[-1])

            result["subnets"].append(subnet_info)

        return result

    except ValueError as e:
        return {"error": f"Invalid CIDR: {str(e)}"}
