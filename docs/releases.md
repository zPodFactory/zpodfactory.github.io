# What's new

These are the highlights of recent zpodcore and zpodweb releases, for people who run or use a factory. The full notes are the GitHub releases and the changelogs of [zpodcore](https://github.com/zPodFactory/zpodcore/blob/main/CHANGELOG.md) and [zpodweb](https://github.com/zPodFactory/zpodweb/blob/main/CHANGELOG.md).

zpodcore ships four packages under one version: the zPod API, the zPod Engine, `zcli` and `zpodsdk`. A `zcli X.Y.*` only works with an API `X.Y.*`, so upgrade the CLI with the factory (`uv tool install zpodcli==<version>`).

## Unreleased

On zpodcore and zpodweb `main`, in the next release.

- **Endpoint maintenance**: a superadmin puts an endpoint in maintenance with `zcli endpoint maintenance on <endpoint>` or from its page in zpodweb, and every new operation on it is refused (`503`) until it ends. `zcli endpoint list` shows each endpoint's status. See [Maintenance](guide/admin/endpoints.md#maintenance).
- **Staged templates are cleaned up**: disabling a component removes its [staged template](guide/admin/endpoint-ova-staging.md#template-cleanup) from every endpoint vCenter. `just zpod-update` registers the new engine flow.
- **OVA staging fix**: staging imports the template on a network the vCenter account can assign, instead of falling back to a full upload on every deploy.
- **Agent skill**: `skills/zpodfactory` in zpodcore lets an AI agent (Claude Code, opencode, pi, or any agent given a generic prompt) operate a factory through the API or zcli, with a warning before anything destructive. See [Use an AI agent](guide/agent-skill.md).
- **zpodweb About** links the API's Swagger UI, ReDoc and `openapi.json`, and refused destroys and creates show the API's reason.

## zpodcore 0.99.0 — 2026-11-30

[Release notes](https://github.com/zPodFactory/zpodcore/releases/tag/v0.99.0) · [Upgrade from 0.9.x](guide/admin/upgrade.md#from-09x-to-099)

The 1.0 candidate: zPodFactory now measures itself, every zPod keeps an activity log, and updating a running stack is one command. One database migration (`7c3f9a2e5b1d` → `5b7e3c9a1d24`).

!!! warning "Breaking"
    - **Per-user quotas moved to `users.max_zpods`.** The upgrade moves every `ff_max_zpods_<username>` setting there and deletes it; creating a new one is refused (`422`). Use `zcli user update <user> --max-zpods N`. See [Per-user zPod quota](guide/admin/users.md#per-user-zpod-quota).
    - **Disabling a component in use is refused** (`409`) while a profile names it or a live zPod holds it, since disabling deletes its file. `zcli component disable --force` disables it anyway.
    - **One live zPod per name**, enforced by the database. The upgrade refuses a database that already holds two live zPods with the same name, and names them.
    - **`ff_endpoint_ova_staging` is on by default**, and the upgrade turns it on where it was `false`. Set it back to `false` to opt out.

**Metrics and usage**: [guide](guide/admin/metrics.md)

- The engine reads every endpoint's vCenter every 5 minutes (cluster, hosts, datastore, VMs) and the appliance itself, on its own `zpodengine-metrics` pool, so it never takes a deploy slot. Samples are rolled up hourly and daily, and kept 14 days, 180 days and 5 years by default.
- `/stats` routes report on zPods, profiles, users, the library, the engine and the endpoints, over `24h` to `12m`: instance counts, lifetimes, profile success, deploy times per component, cluster load, overcommit, TPS savings, contention and per-host balance.
- `zcli stats` shows the instance statistics, and `zcli zpod usage <zpod>` a zPod's VMs with their vCPU, memory, disks and current use (`--refresh` reads vCenter now).
- An attention inbox lists failed deploys, failed downloads, profiles not ready, endpoints down or partly read, a pending reboot and, once [`zpodfactory_zpod_old_days`](guide/admin/feature-flags.md#zpodfactory_zpod_old_days) is set, old zPods.
- Engine failures can be dismissed, one run, one flow's group, or every open one in the range. Test zPods (`e2e-` by default) are left out of every figure.

**Activity log**: [guide](guide/user/zpods.md#activity-log)

- Every zPod records each change made to it and by whom, each engine operation with its steps, duration and outcome, and every status change. `zcli zpod events <zpod>` prints it (`--kind`, `--action`, `--follow`), and `GET /zpods/{id}/events` serves it. Earlier runs are backfilled from Prefect.

**Sizing**: [guide](guide/admin/components.md#default-sizing)

- Each component carries its default sizing (from `component_deploy_sizing` in the library, or its OVA), and each deployed component what its VM really got, so a profile's footprint is known before deploy.
- `vdisks` adds the disks an OVA lacks instead of skipping them, and `vcpu`, `vmem` and `vdisks` now apply to zcore (`vdisks[0]` is the filer disk). See [Disk sizes](guide/admin/profiles.md#disk-sizes-vdisks).

**Operations**: [guide](guide/admin/upgrade.md)

- `just zpod-update` refuses while deploys or destroys run (`force` overrides), dumps the database first, migrates, starts the backfills and prints the way back.
- A host status reporter on the appliance gives the uptime, kernel, pending reboot and upgradable packages to the Factory and About pages. Existing appliances install it once: `sudo zsh appliance/bootstrap/zpodfactory-stack.sh --host-status`.
- New settings: `ff_usage_collect`, `zpodfactory_metrics_keep_*_days`, `zpodfactory_events_keep_days`, `zpodfactory_events_keep_step_days`, `zpodfactory_stats_exclude_prefixes`, `zpodfactory_zpod_old_days`. See [Metrics and activity log](guide/admin/feature-flags.md#metrics-and-activity-log).

**Fixed**

- **Destroy** cancels the runs still working on the zPod and waits for them before deleting it, so a deploy no longer recreates what the destroy deletes. It also waits out DRS vMotions instead of failing on a busy cluster.
- **Concurrent deploys** no longer get the same `/24`, and survive vCenter dropping its connections under load. An unreachable vCenter fails in about 30 seconds instead of 11 minutes.
- **`ff_esxi_hostname_is_fqdn`** set to `false` now really deploys ESXi with its short hostname.
- **Downloads**: a missing Broadcom token ends in `FAILED_AUTHENTICATION` instead of staying `SCHEDULED`, a file the source no longer has ends in `FAILED_NOT_FOUND`, and the token is masked in the logs.
- `ff_unique_zpod_password` is masked like the other secrets, and `license_*` keys are masked for everyone but superadmins.

## zpodweb 0.99.0 — 2026-11-30

[Release notes](https://github.com/zPodFactory/zpodweb/releases/tag/v0.99.0) · [Web UI guide](guide/user/web-ui.md)

Every page reviewed and reworked. Needs zpodcore 0.99.

- **Dashboard**: Me / Factory scope, an attention inbox, capacity per endpoint, and recent zPods with their network, footprint and age.
- **zPods**: a **List** view next to the Table, status tiles that filter, footprint and age, and hover summaries of a zPod's networks and build progress.
- **zPod page in tabs**: Overview, Topology, Components, Networks & DNS, Storage & NFS, **Usage** (the zPod's VMs, CPU, memory and storage, and their history) and **Activity** (its log, with each operation as a timeline of its steps).
- **Metrics**: Overview, zPods, Endpoints and Engine (Prefect) tabs, from 24 hours to 12 months; library storage and reclaimable components; engine failures with Dismiss.
- **Factory** (superadmins): instance statistics, the server's live load, uptime and pending updates.
- **Endpoints**: a page per endpoint with Overview, Networks (the zPod range as a map of `/24`s and the advertised networks), Usage (cluster, contention, hosts and DRS balance) and Permissions.
- **Access** replaces Users and Groups: users with their quota (**Max zPods**), groups, a **Grants** editor, endpoint and zPod matrices, and an **Access Map**.
- **Profiles**: each profile's size and use, ready or missing components, and a **Marketplace** of ready-made profiles from [zPodProfiles](https://github.com/zPodFactory/zPodProfiles) with one-click component enabling.
- **Components** and **Libraries**: download speed and time left, Retry and Upload on a failure with what it means, bulk enable and disable, a library's git state as a commit tree.
- **Settings**, **About** and **Preferences**: grouped and typed settings with retention previews, versions with update badges, and the landing page, default views, ranges and time zone saved per browser.

## zpodweb 0.3.1 — 2026-11-02

[Release notes](https://github.com/zPodFactory/zpodweb/releases/tag/v0.3.1)

- Dependency updates that clear every advisory `npm audit` reported against the shipped app.
- Dialogs that load their fields when opened no longer flash the previous values for a frame.

## zpodcore 0.9.2 — 2026-10-29

[Release notes](https://github.com/zPodFactory/zpodcore/releases/tag/v0.9.2)

!!! warning "Now refused up front"
    These used to be accepted, then failed or deployed misconfigured. They now get a `4xx` with the reason:

    - a `host_id` outside its network (`422`), for example beyond the zPod's `/26` mgmt network;
    - `vnics` on a component deployed nested (`422` on a component add, `400` on a profile);
    - invalid profiles saved through `zcli` or `zpodsdk`, unknown components included: both sent `?force=false`, which the API read as "skip the checks".

**Component placement and network**: [guide](guide/user/components.md#placement-and-network)

- **Nested or on the endpoint**: a component add or a profile item can choose where the component is deployed (`--nested=true|false`, `"nested"`). By default, the library entry decides, as before.
- **Network of a nested component**: an existing portgroup of the zPod's vCenter, and optionally an IP with its prefix, a gateway and a DNS server (`--portgroup`, `--ip`, `--gateway`, `--dns`, `"network"`). The portgroup's VLAN picks the zPod network the address comes from.
- **ESXi on a tagged zPod network**: `--vlan-id 64 --host-id 71` gives the host `10.96.42.71` on VLAN 64, with its management interface tagged.
- `zcli profile list` shows these settings on each item.

**First-boot configuration for stock images**: [guide](guide/admin/components.md#first-boot-configuration-guestinfo)

- A library entry can set `guestinfo.*` keys on the VM before its first power-on (`component_deploy_extra_config`). Stock cloud images then come up with their zPod IP, FQDN, DNS, password and SSH key: cloud-init (Ubuntu, Photon OS), Ignition (Red Hat CoreOS, Fedora CoreOS, Flatcar) and Talos.
- The zPodLibrary has new components that use it: `ubuntu-24.04`, `photon-5.0`, `rhcos-4.22.8` and `talos-1.14.4`. `zbox-13.7.1` joins them as an ordinary component.

**zcli**

- Component credentials show each image's own login user: `ubuntu` and `root` for Ubuntu, `zadmin` and `root` for zbox, `core` for Red Hat CoreOS. Talos has no SSH, so `zcli zpod info` shows the `talosctl` command to reach its API.

## zpodweb 0.3.0 — 2026-10-29

[Release notes](https://github.com/zPodFactory/zpodweb/releases/tag/v0.3.0) · [Web UI guide](guide/user/web-ui.md)

- The **Add component** dialog and each profile item have a folded **Placement & network** section: nested or on the endpoint, a VLAN ID, and, for a nested component, the portgroup, IP/prefix, gateway and DNS. Profile cards show these settings on each component.
- **Host ID** shows, as you type, the address the component will get, or the network's valid range in red (`vlan64 [66–126]`).
- The Network Topology card gives a component on a VLAN network a VLAN badge.
- Talos components show a copyable `talosctl` command, and Ubuntu, zbox and RHCOS show their own login user.
- Saving, importing or copying a profile keeps the new placement and network settings, and refusals show the API's reason.
- The zPod detail page shows the zPod's details, permissions and topology first, above Networks, Storage and Components.

## Older releases

zpodcore 0.9.1 and earlier, and zpodweb 0.2.0 and earlier, are in the changelogs of [zpodcore](https://github.com/zPodFactory/zpodcore/blob/main/CHANGELOG.md) and [zpodweb](https://github.com/zPodFactory/zpodweb/blob/main/CHANGELOG.md).
