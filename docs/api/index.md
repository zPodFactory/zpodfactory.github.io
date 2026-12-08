# API & SDK

## API

zPodFactory exposes its own API through [FastAPI](https://fastapi.tiangolo.com/) which leverages open standards:

- [OpenAPI](https://github.com/OAI/OpenAPI-Specification)
- [JSON Schema](https://json-schema.org/)

On your zPodFactory instance:

- OpenAPI JSON: `http://zpodfactory.domain.lab:8000/openapi.json`
- Swagger UI: `http://zpodfactory.domain.lab:8000/docs`
- ReDoc: `http://zpodfactory.domain.lab:8000/redoc`

zpodweb's **About** page links all three.

The API is usually consumed through the SDK or CLI rather than directly.

### Notable endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /zpods/{id}/permissions/mine` | Returns the caller's effective permission level (`ADMIN`, `OWNER`, or `USER`) on a zPod — useful for UIs |
| zPod create with `features` | Pass `config-scripts` and other feature flags when creating a zPod (not yet exposed on `zcli zpod create`) |
| `/zpods/{id}/networks` | User VLAN networks on zcore: add, remove, enable/disable, masquerade, and NSX fabric routing (`PUT /zpods/{id}/networks/{name}/routing`, superadmin). See [Networks](../guide/user/networks.md#api) |
| `/zpods/{id}/disks` | Virtual disks of the zcore VM: add, grow, remove. Changes run as zPod Engine flows; follow them at `GET /zpods/{id}/disks/runs/{flow_run_id}` |
| `/zpods/{id}/storages` | zcore filesystems under `/FILER`: create, adopt, grow, delete, folders |
| `/zpods/{id}/nfs` | NFS exports and their clients, and the server status. See [Storage and NFS](../guide/user/storage.md#api) |
| `/zpods/{id}/events` | A zPod's activity log: `after_id` to poll, `before_id` to page back, `kind`, `action`; `/events/{event_id}` for one operation with its steps, `/events/log` as syslog-style lines. See [Activity log](../guide/user/zpods.md#activity-log) |
| `/zpods/{id}/usage` | A zPod's VMs as last collected (`refresh=true` reads vCenter now); `/usage/history` for their series. See [Usage](../guide/user/zpods.md#usage) |
| `/stats/*` | Instance, library, engine and endpoint statistics, the attention inbox and versions. See [Metrics & usage](../guide/admin/metrics.md#api) |
| `GET /settings/registry`, `GET /settings/retention` | Every setting zPodFactory knows with its type and default; what each retention setting keeps and would delete |
| `PATCH /endpoints/{id}` with `status` | `MAINTENANCE` or `ACTIVE` (superadmin). See [Maintenance](../guide/admin/endpoints.md#maintenance) |
| `PATCH /users/{id}` with `max_zpods` | A user's own zPod quota (superadmin). See [Per-user zPod quota](../guide/admin/users.md#per-user-zpod-quota) |

SDK and CLI updates are published to PyPI. Regenerating the SDK from a running instance means fetching the current OpenAPI spec and rebuilding `zpodsdk` — a multi-step workflow that also has to run in the right container context.

The zpodcore repo is a **monorepo** (`zpodapi`, `zpodengine`, `zpodcli`, `zpodsdk`). Day-to-day development involves a lot of repetitive commands: start/stop Docker Compose, exec into a service, run tests with the right `PYTHONPATH`, regenerate OpenAPI, invoke `zcli` through `uv`, and so on. Rather than documenting long shell one-liners in README fragments, those workflows live as named **recipes** in the root [`justfile`](https://github.com/zPodFactory/zpodcore/blob/main/justfile).

[just](https://just.systems/man/en/) is the command runner behind that — a small `Makefile` alternative with readable recipes, parameters, and `just --list` for discovery. If you contribute to zpodcore or need to refresh the SDK after API changes, you will use `just` more than raw `docker`/`uv` commands:

![just command runner — justfile recipes and `just -l` output](https://raw.githubusercontent.com/casey/just/master/etc/screenshot.png)

```bash
just zpodsdk-update
```

### just commands

```bash
❯ just --list
Available recipes:
    alembic *args                      # Run alembic command in zpodapi container
    alembic-downgrade rev="-1"         # Downgrade database schema -1
    alembic-revision message='update'  # Generate alembic revision
    alembic-upgrade rev="head"         # Upgrade database schema to head
    zcli *args                         # Run zcli command
    zcore-transition                   # Migrate all profiles from zbox-* to the new zcore component
    zpod-release version *args         # Cut a release: changelog heading, version markers, pretest, commit, tag, push
    zpod-release-check                 # What a cut checks between releases
    zpod-runtests                      # Run all subproject unit tests locally (no docker)
    zpod-skill-commands                # Regenerate the agent skill's zcli command reference (skills/zpodfactory/references/commands.md)
    zpod-update target="main" force="" # Update the stack to main, a release (0.99.0) or any git ref; force: even with deploys running
    zpodapi-coverage                   # Generate coverage docs
    zpodapi-exec *args="bash"          # Connect to zpodapi container and run command
    zpodapi-generate-openapi           # Generate openapi json
    zpodapi-pytest *args               # Run pytest in zpodapi
    zpodcore-db-dump                   # Dump the whole database to ./zpodcore-db-<UTC timestamp>.sql (holds secrets)
    zpodcore-db-restore file           # Replace the database with a dump from zpodcore-db-dump
    zpodcore-logs-dump since=""        # Bundle the stack's logs for a support request (since: 24h, 2026-10-28, ...)
    zpodcore-start                     # Start Docker Environment
    zpodcore-start-background          # Start Docker Environment in background
    zpodcore-stop                      # Stop Docker Environment
    zpodengine-backfill                # Start the activity-log and component-sizing backfills (safe to re-run)
    zpodengine-cmd *args               # Manually Run Command
    zpodengine-deploy-all              # Deploy all Flows
    zpodengine-prefect *args           # Manually Run Prefect Command
    zpodengine-run *args="bash"        # Run command using zpodengine container
    zpodsdk-update                     # Update zpodsdk
```

The zpodcore repository also has a live end-to-end suite, [`e2e/`](https://github.com/zPodFactory/zpodcore/tree/main/e2e), that drives `zcli` against a running stack and checks the zPods it deploys. Its zPods and users are named `e2e-`, which the statistics leave out by default.

## SDK

The SDK is on PyPI as [zpodsdk](https://pypi.org/project/zpodsdk/). Add it to a [uv](https://docs.astral.sh/uv/) project:

``` { data-copy="uv add zpodsdk"}
❯ uv add zpodsdk
```

## CLI

The CLI is on PyPI as [zpodcli](https://pypi.org/project/zpodcli/). Install it with [uv](https://docs.astral.sh/uv/):

``` { data-copy="uv tool install zpodcli"}
❯ uv tool install zpodcli
```

Its version must match the API's `major.minor`. See [Set up the zPod CLI (zcli)](../guide/zcli.md) to connect it to your factory.

## Development setup

The zpodcore monorepo uses [uv](https://docs.astral.sh/uv/) (not Poetry) for dependency management. Each subproject (`zpodapi`, `zpodengine`, `zpodcli`, `zpodsdk`) has its own `pyproject.toml` and `uv.lock`. See the [zpodcore README](https://github.com/zPodFactory/zpodcore/blob/main/README.md) for setup instructions.
