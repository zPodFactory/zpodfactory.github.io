# Upgrading

zpodcore releases are tagged `vX.Y.Z`; [What's new](../../releases.md) summarises each one, and the [changelog](https://github.com/zPodFactory/zpodcore/blob/main/CHANGELOG.md) has every change, with a **Breaking** section when a release has one. Read it before you upgrade.

## Upgrade the stack

On the appliance, from the zpodcore directory, update uv, then run `zpod-update` with the release you want:

``` { data-copy="cd ~/git/zpodcore && uv self update && just zpod-update 0.99.0" }
❯ cd ~/git/zpodcore
❯ uv self update
❯ just zpod-update 0.99.0
```

`zpod-update` follows `main` when you give no version, and also takes any git ref. Coming from 0.9.x, check out the release first: see [From 0.9.x to 0.99](#from-09x-to-099).

From 0.99.0 on, `zpod-update` does the whole upgrade:

1. **Refuses while zPod deploys or destroys run** on `zpodengine-pool`, since the restart would kill them. `just zpod-update 0.99.0 force` goes on anyway. When Prefect can't be reached, it can't check, so make sure nothing is deploying first.
2. **Dumps the database** first, as `just zpodcore-db-dump` does. No dump, no update.
3. Checks out the release (or pulls `main`), rebuilds the images, restarts the stack and waits for the API, which migrates the database on start.
4. Redeploys the flows and starts the activity-log and component-sizing backfills (`just zpodengine-backfill` starts them again by hand; safe to re-run).
5. Prints which versions it crossed, and **the way back**: the database dump to restore and the ref to return to (see [Roll back](#roll-back)).

It ends with a notice if the appliance's [host status reporter](metrics.md#appliance-host-status) isn't installed.

- zpodcore needs uv 0.9.17 or later: older versions fail on `exclude-newer = "30 days"` (the 30-day supply-chain delay) with a TOML parse error. `uv self update` works when uv came from its standalone installer; otherwise update it the way it was installed (`pip`, `brew`, …).
- The checkout must be clean: `git status` should list no modified files. Stash or commit local changes (`git stash`), and move away untracked files a pull would overwrite. Ignored files (`.env`, database dumps) are fine. `zpod-update` refuses to run otherwise.

The dump, `zpodcore-db-<UTC timestamp>.sql` in the zpodcore directory, holds every secret zpodcore knows (API tokens, passwords, endpoint credentials): keep it safe, off the appliance.

Then update `zcli` on every workstation to the API's `major.minor`, since the API refuses any other (see [Set up the zPod CLI (zcli)](../zcli.md#install)):

``` { data-copy="uv tool install zpodcli==0.99.0" }
❯ uv tool install zpodcli==0.99.0
```

### Update zpodweb

zpodweb is released alongside zpodcore, and a zpodweb release needs the matching zpodcore (zpodweb 0.99 needs zpodcore 0.99). On the appliance:

``` { data-copy="cd ~/git/zpodweb && git fetch --tags && git checkout v0.99.0 && docker compose up -d --build" }
❯ cd ~/git/zpodweb
❯ git fetch --tags && git checkout v0.99.0
❯ docker compose up -d --build
```

Its `.env` is kept. The About page shows the versions running and flags newer releases of both.

## Roll back

!!! warning "Last resort"
    A roll back replaces the whole database with the dump: everything done since it was taken is lost from zpodcore, while vSphere and NSX keep it. zPods deployed or destroyed in between, and networks added or removed, no longer match what zpodcore knows. Make sure you understand what you are doing, or [contact a maintainer](troubleshooting.md#getting-help) for additional support before rolling back.

`zpod-update` printed both commands at the end of the upgrade. Restore the dump while the new code is still checked out, then go back to the ref it named:

``` { data-copy="just zpodcore-db-restore zpodcore-db-20261130T190840Z.sql && just zpod-update 0.9.2" }
❯ just zpodcore-db-restore zpodcore-db-20261130T190840Z.sql
❯ just zpod-update 0.9.2
```

`zpodcore-db-restore` asks you to type the database name, dumps the current database first, and leaves the stack stopped so the new code can't migrate the restored database again. Going back to an older release also removes the services it doesn't know, such as `zpodenginemetrics` on 0.9.x.

## From 0.9.x to 0.99

0.99.0 is the 1.0 candidate. Its `zpod-update` has new steps that 0.9.x's lacks, and the recipe that runs is the checked-out one, so check out the release first:

``` { data-copy="cd ~/git/zpodcore && uv self update && git fetch origin tag v0.99.0 --no-tags && git checkout tags/v0.99.0 && just zpod-update 0.99.0" }
❯ cd ~/git/zpodcore
❯ uv self update
❯ git fetch origin tag v0.99.0 --no-tags && git checkout tags/v0.99.0
❯ just zpod-update 0.99.0
❯ sudo zsh appliance/bootstrap/zpodfactory-stack.sh --host-status   # once per appliance
```

Then update [zpodweb](#update-zpodweb) and `zcli` to 0.99.0. What changes:

- **Per-user quotas** move from `ff_max_zpods_<username>` settings to each user's `max_zpods`, and the settings are deleted; creating a new one is refused (`422`). See [Per-user zPod quota](users.md#per-user-zpod-quota).
- **Endpoint OVA staging** is turned on where it was `false`, the value every earlier install was seeded with. To opt out, set [`ff_endpoint_ova_staging`](feature-flags.md#ff_endpoint_ova_staging) back to `false`.
- **One live zPod per name.** The migration adds a unique index on the names of zPods not `DELETED`, and refuses a database that already holds two live zPods with the same name: it names them. Destroy one, or set its status to `DELETED`, then upgrade again.
- **A new service**, `zpodenginemetrics`, runs the [metrics flows](metrics.md#how-it-is-collected) on their own pool. The first collection runs within 5 minutes, and the Metrics pages fill in from there; the activity log starts with what Prefect still holds.
- **Disabling a component** a profile or a live zPod uses is refused (`409`) unless forced. See [Libraries & components](components.md#disable-a-component).
- **`ff_esxi_hostname_is_fqdn`** now honours `false`: before, any value turned it on. If yours reads `false`, new ESXi hosts now get their short hostname; set it to `true` to keep FQDNs.
- **New settings** are seeded for metrics retention, the activity log and statistics: see [Metrics and activity log](feature-flags.md#metrics-and-activity-log).
