# zPods

zPods are the nested environments name in the zPodFactory framework.

## List zPods

``` {data-copy="zcli zpod list"}
❯ zcli zpod list
```

![img](../../img/zcli_zpod_list.svg)

In the [Web UI](web-ui.md#zpods), the zPods page has a **Table** and a **List** view, status tiles that filter, and each zPod's footprint and age.

## Create zPods

To create a zPod you will need to provide a few parameters:

- `name`: The name of the zPod (must start with a letter; emoji characters are rejected). Non-superadmin users may be required to prefix names with their username when `ff_restrict_zpod_with_username_prefix` is enabled.
- `profile`: The profile to use (use `zcli profile list`). If `ff_zpod_default_profile` is set, `--profile` can be omitted.
- `endpoint`: The endpoint to deploy onto (use `zcli endpoint list`). If only one endpoint exists, it is selected automatically.

A name can only be used by one live zPod at a time: a zPod still `DELETING` or in `DESTROY_FAILED` holds its name until it is `DELETED`. A user who isn't a superadmin can own a limited number of zPods, set per user or for everyone by an administrator (see [Per-user zPod quota](../admin/users.md#per-user-zpod-quota)).

Additional options:

```bash
zcli zpod create <name> -p <profile> -e <endpoint> \
  --description "My lab" \
  --domain custom.domain.lab \   # optional domain override
  --enet <enet_name> \           # optional ENET override
  --wait                         # wait until deploy completes
```

``` {data-copy="zcli zpod create name -p profile -e endpoint"}
❯ zcli zpod create name -p profile -e endpoint
```

For example:

``` {data-copy="zcli zpod create test -p base -e sddc-lab"}
❯ zcli zpod create test -p base -e sddc-lab
```

This will create a zPod with the following attributes:

- `name`: `test` — concatenated with `zpodfactory_default_domain` for the zPod FQDN (`test.zpodfactory.domain`). The core appliance is at `zcore.test.zpodfactory.domain`.

!!! info
    The base domain is configured by the `zpodfactory_default_domain` setting and **should not be changed** after initial setup.
    Check [Settings & feature flags](../admin/feature-flags.md) for more information.

    Every component FQDN is built the same way, `<hostname>.<zPod name>.<default domain>`:

    ![zPod component FQDN](../../img/zpod_component_fqdn.svg)

- `profile`: `base` — deploys the components defined in that profile. A typical `base` profile includes:

    - `zcore-13.7` (mandatory core: DNS/DHCP, NFS, guest VLAN routing)
    - `esxi-8.0u3i` (Host Id: 11, CPU: 4, Mem: 48GB)
    - `esxi-8.0u3i` (Host Id: 12, CPU: 4, Mem: 48GB)
    - `vcsa-8.0u3i`

!!! info
    The `base` profile is a profile that can ONLY be configured by an Administrator.
    Check [Profiles](../admin/profiles.md) for more information.

- `endpoint`: `sddc-lab` will reference the endpoint to use to deploy the zPod. In this case it will be the `sddc-lab` endpoint that is configured by an Administrator, and should link to the physical environment that will host this zPod nested environment.

!!! info
    The `sddc-lab` endpoint is an endpoint that can ONLY be configured by an Administrator.
    Check [Endpoints](../admin/endpoints.md) for more information.


## Accessing the zPod

Once deployed, inspect connection details with:

``` {data-copy="zcli zpod info test"}
❯ zcli zpod info test
```

This shows networking, component URLs, credentials, and Proxmox UI links where applicable. Use `-j` for JSON or `-f` to pick panels: `b` Basic, `n` Networking, `c` Components, `s` Storage, `d` DNS (for example `-f bnc`).

For vCenter:

- `username`: `administrator@name.zpodfactory.domain`
- `password`: Each zPod has a generated password — fetch it from `zcli zpod list` or `zcli zpod info`.

For other components, `zcli zpod info` and `zcli zpod component list` show the login user: the product's administrator account (`root`, `admin`, etc.; `administrator` for VCD), or the image's own user for cloud images (`ubuntu` for Ubuntu, `zadmin` for zbox, `core` for Red Hat CoreOS, with the factory's SSH key). Talos has no SSH: `zcli zpod info` shows the `talosctl` command to reach its API. The password is **always** the zPod password.


## Usage

The engine reads every zPod's VMs from vCenter every 5 minutes. `zcli zpod usage` lists them as last collected: what each VM was given (vCPU, memory, NICs, disks, provisioned storage) and what it uses now.

``` {data-copy="zcli zpod usage name"}
❯ zcli zpod usage name
```

![zcli zpod usage](../../img/zcli_zpod_usage.svg)

`--refresh` reads the zPod's vApp from vCenter right away (at most every 30 seconds), and `--json` adds the per-VM detail: CPU demand and ceiling, and the memory the host reclaimed (ballooned, compressed, swapped). On vSAN, provisioned storage follows the storage policy, so a mirrored disk counts twice.

The zPod's **Usage** tab in the [Web UI](web-ui.md#the-zpod-page) shows the same with its history over 24 hours to 12 months. See [Metrics & usage](../admin/metrics.md) for how it is collected.

## Activity log

Every zPod keeps a log of what happened to it:

- **actions**: changes made through the API, such as a DNS record, a network, a storage, an NFS export or a permission, with who made them;
- **operations**: what the engine ran (deploy, destroy, component add and remove, routing, disks), with their duration and outcome: `COMPLETED`, `FAILED`, or `CANCELLED` when a destroy stopped it;
- **steps**: one per engine task of an operation;
- every status change.

``` {data-copy="zcli zpod events name --kind operation"}
❯ zcli zpod events name --kind operation
```

![zcli zpod events --kind operation](../../img/zcli_zpod_events.svg)

``` {data-copy="zcli zpod events name --kind action"}
❯ zcli zpod events name --kind action
```

![zcli zpod events --kind action](../../img/zcli_zpod_events_action.svg)

| Option | What it does |
| --- | --- |
| `--kind`, `-k` | `action`, `operation` or `step` |
| `--action`, `-a` | an action prefix, such as `network` or `disk.add` |
| `--limit`, `-n` | how many of the latest events to show (default 50) |
| `--follow`, `-f` | keep printing new events, like `tail -f`; handy during a deploy |
| `--json`, `-j` | raw events |

Anyone who can see a zPod sees its log, with secrets in event details masked. In the Web UI, the zPod's **Activity** tab draws each operation as a timeline of its steps, one row per component.

The API is `GET /zpods/{id}/events` (`after_id` to poll, `before_id` to page back, `kind`, `action`, `limit`), `GET /zpods/{id}/events/{event_id}` for one operation with its steps, and `GET /zpods/{id}/events/log` for one syslog-style line per event. How long events are kept is set by [`zpodfactory_events_keep_days` and `zpodfactory_events_keep_step_days`](../admin/feature-flags.md#metrics-and-activity-log).

## Destroy zPods

``` {data-copy="zcli zpod destroy name"}
❯ zcli zpod destroy name
```

!!! warning
    This will destroy the zPod and all its components without confirmation, and will not be recoverable.

A destroy first cancels the engine runs still working on the zPod (its deploy, a component add or remove, a disk or routing change) and waits until they are over, then sets the zPod `DELETING`. A run that ignores the cancel for five minutes is forced to `CANCELLED`; if it is still active after that, the destroy fails (`DESTROY_FAILED`) and names the run.

On a busy cluster, DRS may be moving the zPod's VMs when the destroy starts. The destroy powers the VMs off one at a time, comes back every 10 seconds for those being moved, and fails only if the vApp is still busy after 15 minutes.
