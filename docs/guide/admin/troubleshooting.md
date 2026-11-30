# Troubleshooting

When something goes wrong with a zPod, start with its activity log. For the factory itself, look at the logs of the stack and the flow engine UI.

## A zPod's activity log

Every zPod records what was done to it and what the engine ran, with each operation's steps, duration and outcome (see [Activity log](../user/zpods.md#activity-log)):

``` { data-copy="zcli zpod events name --kind operation" }
❯ zcli zpod events name --kind operation
❯ zcli zpod events name --follow       # follow a deploy as it runs
```

In the Web UI, the zPod's **Activity** tab draws each operation as a timeline, one row per component, so the step that failed or took long stands out. Superadmins get an **Open in Prefect** link on each operation, straight to its flow run and logs.

## Logs

On the appliance, from the zpodcore directory:

``` { data-copy="cd ~/git/zpodcore && docker compose logs -f" }
❯ cd ~/git/zpodcore
❯ docker compose logs -f
```

To start from a clean slate before reproducing a problem, recreate the stack: `docker compose down` removes the containers and their logs (the database and the flow engine's data stay, in their volumes), and the new containers start with empty logs. Bundle the old logs first if they might matter (see [Getting help](#getting-help)).

``` { data-copy="just zpodcore-stop && just zpodcore-start-background" }
❯ just zpodcore-stop
❯ just zpodcore-start-background
```

Set [`zpodfactory_debug_level`](feature-flags.md#zpodfactory_debug_level) to `DEBUG` for more detail, including every API request and response. It takes effect without a restart.

## Flow engine UI

Deploys, destroys, component adds, disk changes and network routing all run as flows in the zPod Engine (Prefect). The Prefect UI shows each run, its logs and its artifacts:

- `http://<appliance-ip>:8060`

zcli and the Web UI print the name of the run they start, so you can find it there. Runs started for a zPod carry the tags `zpod:<id>`, `profile:<name>` and `endpoint:<id>`, so Prefect can filter them per zPod even when a name is reused. The metrics runs are named after their schedule, such as `collection-run-15:05-UTC`.

The Web UI's **Metrics › Engine (Prefect)** tab lists the latest failures across all flows, and a superadmin dismisses them once handled. For day-to-day administration, use the [Web UI](../user/web-ui.md) on port **8500** instead.

## Common issues

| Symptom | Likely cause |
| --- | --- |
| `usage_collect` fails every 5 minutes, and the endpoint shows **down** | Its vCenter is unreachable. The run fails in about 30 seconds and names it: `usage_collect: 1 of 2 vCenter failed: <endpoint> (<vCenter>)`. The other endpoints are still collected |
| An endpoint is **partly read** (amber vCenter dot) | One section of the vCenter read failed (hosts, datastore, VM or vApp list); its hover card names it. Only that section's figures are missing |
| Usage figures don't move | [`ff_usage_collect`](feature-flags.md#ff_usage_collect) is off, or the `zpodenginemetrics` container isn't running (`docker compose ps`) |
| A component download ends in `FAILED_AUTHENTICATION` | The Broadcom token is missing, invalid or not entitled. See [Download status](components.md#download-status) |
| A component can't be disabled (`409`) | A profile names it or a live zPod holds it; the answer names them. See [Disable a component](components.md#disable-a-component) |
| A zPod name is refused although its zPod was destroyed | The old zPod is still `DELETING` or `DESTROY_FAILED`, and holds its name until it is `DELETED` |
| A destroy ends in `DESTROY_FAILED` naming a run | A run on the zPod ignored the cancel; check it in Prefect, then destroy again |

## Getting help

Open a [GitHub issue](https://github.com/zPodFactory/zpodcore/issues) with as much detail as you can: the command or action, its output, and the flow run's log.

Attach a log bundle from the appliance, from the zpodcore directory:

``` { data-copy="just zpodcore-logs-dump 24h" }
❯ just zpodcore-logs-dump 24h
```

It writes `zpodcore-logs-<UTC timestamp>.tar.gz`: the log of every stack service, plus the zpodcore release and the containers' state. Leave out the time window (`24h`) for the full logs. Logs can hold tokens or passwords: check the bundle before you share it.
