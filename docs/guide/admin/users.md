# Users, groups & permissions

## Users

Users, groups and every grant can also be managed from the **Access** page of [zpodweb](../user/web-ui.md#access): its **Users**, **Groups** and **Grants** tabs, the endpoint and zPod matrices, and an **Access Map** that shows everything a user or a group reaches, and through which group. Endpoint access is also on each endpoint's **Permissions** tab.

List users:

``` {data-copy="zcli user list"}
❯ zcli user list
```

![img](../../img/zcli_user_list.svg)

`user list` includes an **API Token** column: superadmins see every user's token, a user sees their own, and every other row is masked (`—`). Add `-j`/`--json` for machine-readable output (combine with `--no-color` to strip Rich styling), e.g. `zcli user list --json --no-color`.

Create, update, enable/disable, or reset API tokens:

```bash
zcli user add <username> --email user@example.com
zcli user update <username> --email new@example.com
zcli user enable <username>
zcli user disable <username>
zcli user reset_api_token <username>
```

Use `zcli user list --all` to include disabled users.

### Per-user zPod quota

Each user has a `max_zpods` field that caps how many active zPods they can own:

| `max_zpods` | Quota |
| --- | --- |
| unset (`null`) | follows [`ff_max_zpods_per_user`](feature-flags.md#ff_max_zpods_per_user) |
| `0` | no limit |
| `N` | at most `N` zPods |

Superadmins are exempt whatever the value. Only a superadmin can set it (`PATCH /users/{id}` with `max_zpods`):

```bash
zcli user update <username> --max-zpods 10          # -m 10; 0 = no limit
zcli user update <username> --max-zpods-default     # back to ff_max_zpods_per_user
```

`zcli user list` has a **Max zPods** column: `exempt` (superadmin), `default` (follows `ff_max_zpods_per_user`), `no limit`, or the number. In the Web UI, it is the **Max zPods** field on **Access › Users**, which also shows each user's zPods against their quota.

## Groups

Permission groups bundle users for zPod and endpoint access:

```bash
zcli group list
zcli group create <name>
zcli group update <name> --newname <new_name>     # rename
zcli group delete <name>
zcli group user add <group> -u <username>
zcli group user remove <group> -u <username>
```

## Permissions

zPodFactory grants access to zPods and endpoints, to users or to groups. zPods have three permission levels:

| Level | Capabilities |
| --- | --- |
| `OWNER` | Full control including destroy and permission management |
| `ADMIN` | Maintain zPod (components, DNS, permissions); superadmins receive a virtual `ADMIN` on all zPods |
| `USER` | Read access (components, DNS, networks) |

### zPod permissions

```bash
zcli zpod permission list <zpod_name>
zcli zpod permission add <zpod_name> -u alice -p owner
zcli zpod permission add <zpod_name> -g lab-admins -p user
zcli zpod permission remove <zpod_name> -u alice -p owner
```

!!! warning "Last maintainer guard"
    You cannot remove the last `OWNER`/`ADMIN` from a zPod — doing so would orphan it. Reassign ownership first, or use a superadmin account.

The API also exposes `GET /zpods/{id}/permissions/mine` for UIs to discover the caller's effective permission level.

### Endpoint permissions

Endpoints have a single level, `USER`: it lets a user or a group see that endpoint and deploy zPods on it. Only superadmins grant it:

```bash
zcli endpoint permission list <endpoint_name>
zcli endpoint permission add <endpoint_name> -u alice
zcli endpoint permission remove <endpoint_name> -g lab-admins
```
