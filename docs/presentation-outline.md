# Presentation outline (video)

Project Activity 5: Network Programmability and Automation. Target length: about 10 minutes. Each section lists what to show and which rubric item it covers.

## Before recording

1. Reserve the DevNet Catalyst 9300 sandbox and connect its VPN.
2. Put the switch username and password in `.env`.
3. Run `python -m l1change --check` and wait for `Ready for the demo.`
4. Open the Webex space "Level 1 Support" next to the terminal.
5. If an earlier test left changes on the switch, run the revert request first so the "before" output is clean.

## 1. Introduction (1 min), Crizza

- Team members and roles: Crizza Malang (Scrum Leader / API Integration & QA Engineer) and Matthew Mendoza (Recorder / Network Automation Developer).
- The problem: L1 SEs take customer calls for simple changes but have no management access, so they escalate every change to L2.
- The goal: let L1 trigger safe, pre-approved changes with automation (DevOps: faster and more dependable changes).

## 2. The application and the three changes (1.5 min), Crizza

- Show `changes/l1_request.yaml`: the change request an L1 SE fills in.
- The three changes and why they were chosen:
  1. Interface description on TenGigabitEthernet1/0/1: the most common L1 request, and it never interrupts traffic.
  2. Loopback100 with 10.100.100.1/32: a common service-test request; it is virtual, so it is safe.
  3. MOTD banner with a maintenance notice: shows the Cisco vendor YANG model as well as the IETF models.
- Guardrails: three change types only; management interface and Loopback0 are protected; inputs are validated.

## 3. YANG models (1.5 min), Matthew

- `ietf-interfaces` (RFC 8343): the interface list keyed by name, with description, type and enabled.
- `ietf-ip` (RFC 8344): adds ipv4/address to an interface.
- `Cisco-IOS-XE-native`: native/banner/motd/banner.
- Why: standard IETF models where they exist (vendor-neutral), the native model only for IOS XE settings.
- Run `python -m l1change --dry-run` to show the generated `<edit-config>` XML.

## 4. Application code (2 min), Matthew

- `l1change/cli.py`: the five steps in `_workflow()`.
- `l1change/changes.py`: request → YANG payload, and `verify()`.
- `l1change/netconf_client.py`: ncclient session, `get-config`, `edit-config` (running or candidate + commit).
- `l1change/webex.py`: POST to the Webex `/v1/messages` API.
- Tests and Jenkins: `python -m pytest`, plus the mock device that runs the workflow without the switch.

## 5. Live demo (2.5 min), Matthew runs it, Crizza narrates

- `python -m l1change`
  - Step 1: running-config **before** the changes.
  - Steps 2 and 3: the three edit-config RPCs, then PASS for each change.
  - Step 4: running-config **after** the changes and the before/after diff.
  - Step 5: switch to Webex and show the **message** in the "Level 1 Support" space.
- Optional: SSH to the switch and run `show run interface Loopback100` to prove it on the CLI.
- `python -m l1change --request changes/l1_request_revert.yaml`: undo, to show a safe rollback.

## 6. Reflection (1 min), both

- Issues faced, how you solved them and what you learned (use the rubric answers, in your own words).

## 7. Team activities and reflection (1 min), both

- What worked well, team problems, technical problems, accountability, decision-making, team dynamics and lessons learned (from the rubric).
