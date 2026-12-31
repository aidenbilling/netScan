import subprocess
import ipaddress


# Private IPv4 ranges permitted by the scanner
PRIVATE_RANGES = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16")
]


def get_default_route():
    """
    Retrieve the default route and extract its gateway and interface.

    Returns:
        Dictionary containing gateway and interface, or None.
    """
    try:
        route = subprocess.run(
            ["ip", "route", "show", "default"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )

        route_info = route.stdout.split()

        if not route_info:
            return None

        gateway = None
        interface = None

        if "via" in route_info:
            gateway = route_info[route_info.index("via") + 1]

        if "dev" in route_info:
            interface = route_info[route_info.index("dev") + 1]

        if not interface:
            return None

        return {
            "interface": interface,
            "gateway": gateway
        }

    except (subprocess.SubprocessError, FileNotFoundError, IndexError):
        return None


def get_interface_ip(interface):
    """
    Retrieve the IPv4 address and subnet assigned to an interface.
    """
    try:
        address = subprocess.run(
            ["ip", "-4", "addr", "show", "dev", interface],
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )

        for line in address.stdout.splitlines():
            line = line.strip()

            if line.startswith("inet "):
                ip_with_prefix = line.split()[1]
                network = ipaddress.ip_interface(ip_with_prefix)

                return {
                    "local_ip": str(network.ip),
                    "subnet": str(network.network)
                }

        return None

    except (subprocess.SubprocessError, FileNotFoundError, ValueError, IndexError):
        return None


def get_local_ip():
    """
    Find the local IPv4 address of the active connection.
    """
    route = get_default_route()

    if not route:
        return None

    address = get_interface_ip(route["interface"])

    if not address:
        return None

    return address["local_ip"]


def get_default_gateway():
    """
    Find the default gateway/router address.
    """
    route = get_default_route()

    if not route:
        return None

    return route["gateway"]


def get_network_info():
    """
    Collect the computer's current network configuration.

    Returns:
        Dictionary containing interface, local_ip, subnet and gateway.
        Returns None if information cannot be retrieved.
    """
    route = get_default_route()

    if not route:
        return None

    address = get_interface_ip(route["interface"])

    if not address:
        return None

    return {
        "interface": route["interface"],
        "local_ip": address["local_ip"],
        "subnet": address["subnet"],
        "gateway": route["gateway"]
    }


def validate_network(subnet):
    """
    Validate that a subnet is a small, conventional private IPv4 network.

    Maximum size: 256 addresses.

    Returns:
        True if valid, False otherwise.
    """
    try:
        network = ipaddress.ip_network(subnet, strict=False)

        if not isinstance(network, ipaddress.IPv4Network):
            return False

        # Restrict to the three conventional private IPv4 ranges
        is_private_range = any(
            network.subnet_of(private_range)
            for private_range in PRIVATE_RANGES
        )

        if not is_private_range:
            return False

        # Limit the maximum network size
        if network.num_addresses > 256:
            return False

        return True

    except (ValueError, TypeError):
        return False


if __name__ == "__main__":

    print("\n--- DEDSEC NETWORK DIAGNOSTICS ---\n")

    network_info = get_network_info()

    if network_info:
        for key, value in network_info.items():
            print(f"{key}: {value}")

        print("\nNetwork validation:")
        print(validate_network(network_info["subnet"]))

    else:
        print("Unable to retrieve network information.")

    print("\n--- VALIDATION TESTS ---")

    test_networks = [
        "192.168.1.0/24",
        "10.0.0.0/24",
        "172.20.0.0/24",
        "8.8.8.0/24",
        "192.168.1.0/16",
        "notanip"
    ]

    for subnet in test_networks:
        print(f"{subnet}: {validate_network(subnet)}")
