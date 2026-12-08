# Endpoint OVA staging

**Feature flag:** `ff_endpoint_ova_staging` (seeded automatically, default `true`)

## Problem

Every L1 component deployment runs `govc import.ova` against the endpoint vCenter, streaming the full OVA from the zPodFactory host on **every** deployment. Deploying multiple zPods (or a profile with several nested-ESXi hosts) that share the same template re-uploads the same multi-GB OVA repeatedly — slow and network-intensive.

## Solution

When enabled, each OVA is uploaded to the endpoint vCenter **once**, converted into a **VM template** in a `components-staging` folder, and **cloned** for subsequent L1 deployments. Per-zPod OVF properties and portgroup assignment happen at clone time.

### Scope

- **L1 only** — components with `component_isnested: false` (e.g. `esxi`, `zcore`, `vcfinstaller`, `proxmox`). L2 nested components keep the direct import path. `vcsa` uses its own deployer and is excluded.
- **Templates are never powered on** — booting a template would consume one-shot OVF customization and break later clones.
- **Fallback** — if staging or cloning fails, the engine falls back to the direct `govc import.ova` path.
- **Network** — the template is imported on a network the vCenter account holds `Network.Assign` on, `VM Network` first if it can.

### Inventory layout

Under the endpoint's configured `vmfolder`:

```
/<datacenter>/vm/<vmfolder>/
└── components-staging/
    ├── esxi-8.0u3g        (VM Template)
    ├── zcore-13.7         (VM Template)
    └── vcfinstaller-...   (VM Template)
```

Template names match the component UID. Cloned VMs land in the zPod vApp with the usual FQDN name.

## Enable / disable

Staging is on by default. Toggle it with `update`:

```bash
# Disable (reverts immediately to direct import)
zcli setting update ff_endpoint_ova_staging -v false

# Enable again
zcli setting update ff_endpoint_ova_staging -v true
```

Deleting the row disables staging only until the next API restart, which re-creates it with the default `true`. See [Feature flags](feature-flags.md#seeded-at-startup).

Existing staged templates are harmless and are reused if the flag is re-enabled.

## Operating notes

### Inspect staged templates

```bash
govc ls '/<datacenter>/vm/<vmfolder>/components-staging'
govc object.collect -s '/.../components-staging/esxi-8.0u3g' customValue
```

A template is ready when it exists and its `zpodfactory_staging_status` custom attribute is `staged`.

### Template cleanup

Disabling a component removes its template from every endpoint vCenter, whatever the flag says now, so it stops using datastore space and a later enable stages the new file. The `component_template_remove` engine flow does it in the background:

- it visits each vCenter and VM folder once, even when endpoints share them;
- it leaves a template that a deploy is staging right now, and a vCenter with an endpoint [in maintenance](endpoints.md#maintenance);
- it ends **Failed**, naming each vCenter it could not clean, and can be run again.

The disable never waits for it. zPod VMs are full clones and don't depend on the template.

### Stale lock rows

Staging uses atomic claim rows named `_ova_staging_lock_<endpoint_id>_<uid>` in the settings table. A leftover lock after a crash can be cleared manually:

```bash
zcli setting list | grep _ova_staging_lock_
zcli setting delete _ova_staging_lock_<endpoint_id>_<component_uid>
```
