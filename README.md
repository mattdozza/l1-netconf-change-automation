# L1 Network Change Automation (NETCONF + YANG)

A Python tool that lets **Level 1 Support Engineers** apply simple, pre-approved configuration changes to a Cisco IOS XE switch over **NETCONF**, using **YANG** data models, and announces each change in a **Webex Teams** space for the L1 and L2 engineers.

DEVASC · Project Activity 5: Network Programmability and Automation

## The problem

L1 SEs take daily customer calls that need small network changes, such as a new interface description. They have no management access, so every request is escalated to L2 network engineers, who lose time on simple manual changes. This tool lets L1 trigger those changes safely, without CLI access.

## How it works

```mermaid
flowchart LR
    L1[L1 SE] -- change request YAML --> T[python -m l1change]
    T -- "1. get-config" --> R[Catalyst 9300<br/>IOS XE]
    T -- "2. edit-config (YANG XML)" --> R
    T -- "3-4. get-config + verify" --> R
    T -- "5. POST /v1/messages" --> W[Webex space<br/>L1 + L2 SEs]
    T --> O[(output/<br/>before/after XML<br/>+ change report)]
```

`python -m l1change` runs five steps:

1. **Verify the current running-config.** NETCONF `<get-config>` on the `running` datastore, filtered to the YANG models used, printed as a summary and saved as `*_before.xml`.
2. **Make three changes.** One NETCONF `<edit-config>` (merge) per change, built from YANG models.
3. **Verify the changes.** `<get-config>` again; each changed YANG leaf is checked (PASS/FAIL).
4. **Verify the new running-config.** Summary plus a before/after diff, saved as `*_after.xml` and a `*_change.json` report.
5. **Notify Webex Teams.** A markdown message to the L1/L2 space through the Webex REST API.

## The three changes

Defined in `changes/l1_request.yaml`:

| # | Change | YANG model | Node |
| --- | --- | --- | --- |
| 1 | Description on `TenGigabitEthernet1/0/1` | `ietf-interfaces` (RFC 8343) | `interfaces/interface/description` |
| 2 | New `Loopback100` with `10.100.100.1/32` | `ietf-interfaces` + `ietf-ip` (RFC 8344) | `interface/ipv4/address` |
| 3 | MOTD banner with a maintenance notice | `Cisco-IOS-XE-native` | `native/banner/motd/banner` |

```yaml
ticket: INC-1042
requested_by: L1 SE Crizza Malang
changes:
  - type: interface_description
    interface: TenGigabitEthernet1/0/1
    description: ACME Corp - Floor 3 - Desk 12
  - type: loopback
    interface: Loopback100
    ip: 10.100.100.1
    netmask: 255.255.255.255
    description: ACME Corp - service test loopback
  - type: banner
    text: Authorized access only. Activity is monitored. Maintenance window Sat 02:00-04:00.
```

`changes/l1_request_revert.yaml` undoes all three.

### YANG models

- **ietf-interfaces** (RFC 8343): the standard interface model. `interfaces/interface` is a list keyed by `name`, with `description`, `type` (an `iana-if-type` identity such as `ethernetCsmacd` or `softwareLoopback`) and `enabled`.
- **ietf-ip** (RFC 8344): augments each interface with `ipv4/address` (`ip`, `netmask`).
- **Cisco-IOS-XE-native**: Cisco's vendor model of the IOS XE configuration; `native/banner/motd/banner` holds the banner.

The standard IETF models are used where one exists, and the vendor model only for IOS XE-specific settings. Example payload (change 2):

```xml
<config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
  <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
    <interface>
      <name>Loopback100</name>
      <description>ACME Corp - service test loopback</description>
      <type xmlns:ianaift="urn:ietf:params:xml:ns:yang:iana-if-type">ianaift:softwareLoopback</type>
      <enabled>true</enabled>
      <ipv4 xmlns="urn:ietf:params:xml:ns:yang:ietf-ip">
        <address><ip>10.100.100.1</ip><netmask>255.255.255.255</netmask></address>
      </ipv4>
    </interface>
  </interfaces>
</config>
```

## Quick start

```bash
git clone https://github.com/mattdozza/l1-netconf-change-automation.git
cd l1-netconf-change-automation
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env    # then fill in device and Webex values
```

```bash
python -m l1change --check                                           # test switch login and Webex, change nothing
python -m l1change --dry-run                                         # show the NETCONF payloads only
python -m l1change                                                   # apply to the switch, notify Webex
python -m l1change --request changes/l1_request_revert.yaml          # undo the changes
python -m l1change --mock samples/running_config.xml --no-alert      # offline, no device needed
```

| Option | Purpose |
| --- | --- |
| `--request FILE` | Change request to apply (default `changes/l1_request.yaml`) |
| `--check` | Test the NETCONF login and the Webex bot; changes nothing and sends nothing |
| `--dry-run` | Print the `<edit-config>` payloads and stop |
| `--mock FILE` | Apply the changes to a saved running-config instead of the device |
| `--save` | Copy running-config to startup-config (`cisco-ia:save-config`) after every change verifies |
| `--no-alert` | Do not post to Webex Teams |
| `--output DIR` | Folder for snapshots and the change report (default `output/`) |

Exit codes: `0` every change verified (or `--check` passed) · `1` a change failed or did not verify · `2` error (bad request file, device unreachable).

## Guardrails

- Only three change types are accepted: `interface_description`, `loopback`, `banner`.
- `GigabitEthernet0/0` (management) and `Loopback0` (router ID) are protected.
- Interface names, IPv4 addresses, description length and banner text are validated before anything is sent.
- If one `<edit-config>` fails, the remaining changes are skipped and the Webex message asks L2 to review.
- If the device advertises a `:candidate` datastore, changes go to the candidate and are committed; otherwise they go to the writable running datastore.

## Webex setup

1. At [developer.webex.com](https://developer.webex.com), create a bot (*My Webex Apps → Create a Bot*) and copy its access token.
2. Create a Webex space for the L1 and L2 SEs and add the bot (`<name>@webex.bot`) to it.
3. Get the room ID: `curl -H "Authorization: Bearer $WEBEX_BOT_TOKEN" https://webexapis.com/v1/rooms`.
4. Put `WEBEX_BOT_TOKEN` and `WEBEX_ROOM_ID` in `.env` (never commit it).

## Demo

Target: DevNet **Catalyst 9300** on-demand sandbox (IOS XE), `10.10.20.181:830` over the sandbox VPN.

0. Connect the sandbox VPN, put the switch login in `.env`, and run `python -m l1change --check` until it prints `Ready for the demo.`
1. `python -m l1change --dry-run` to show the YANG payloads.
2. `python -m l1change` to show the before config, the three edits, the verification, the after config with the diff, and the message in Webex.
3. `python -m l1change --request changes/l1_request_revert.yaml` to put the switch back.

Do not change the sandbox's user accounts, reload the switch or change its software image.

## Tests and CI/CD

```bash
python -m pytest          # unit tests; NETCONF and Webex are mocked
flake8 l1change tests
```

`samples/running_config.xml` and `l1change/mock_device.py` (an in-memory device that applies NETCONF merge and delete rules) let the whole workflow run without the switch. The `Jenkinsfile` runs install → lint → unit tests → mock change workflow on every push, plus an optional live change on `main`.

## Project structure

```
l1change/
  cli.py            the five-step workflow (python -m l1change)
  changes.py        change request → YANG <edit-config> payloads, and verification
  netconf_client.py ncclient session, get-config, edit-config, save-config
  parser.py         NETCONF XML → Python dicts, YANG-style path lookup
  mock_device.py    in-memory device for offline runs and tests
  webex.py          Webex Teams REST API
  report.py         running-config summary
changes/            change requests (YAML)
samples/            saved NETCONF reply for the mock device
tests/              unit tests
Jenkinsfile         CI/CD pipeline
```

## Presentation

See [docs/presentation-outline.md](docs/presentation-outline.md) for the video outline.

## Team

| Member | Role |
| --- | --- |
| Crizza Malang | Scrum Leader / API Integration & QA Engineer |
| Matthew Mendoza | Recorder / Network Automation Developer |

## Limitations

Lab use only: host-key checking is off, credentials come from environment variables rather than a vault, IOS XE and IPv4 only, one device per run, and only the three change types above.
