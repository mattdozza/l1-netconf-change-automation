"""Console view of the running-config."""


def print_running_config(summary):
    print("=" * 64)
    print(f" Running-config of {summary['hostname'] or '<unknown host>'}")
    print("=" * 64)
    print(f" Banner      : {(summary['banner'] or '-').strip()}")
    print(f" NTP servers : {', '.join(filter(None, summary['ntp_servers'])) or '-'}")
    print(f" DNS servers : {', '.join(summary['dns_servers']) or '-'}")
    print(" Interfaces  :")
    for intf in summary["interfaces"]:
        state = "up  " if str(intf["enabled"]).lower() == "true" else "down"
        print(f"   [{state}] {intf['name']:<24} {intf['ipv4'] or '':<16} "
              f"{intf['description'] or '(no description)'}")
    print()
