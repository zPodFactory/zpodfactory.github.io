# Web UI (zpodweb)

[zpodweb](https://github.com/zPodFactory/zpodweb) is the official web interface for zPodFactory. It connects to the **zPod API** (`zpodapi`) and provides a visual way to manage zPods, endpoints, components, libraries, profiles, and factory settings — without using the CLI for day-to-day operations.

The UI uses a **Catppuccin Mocha** dark theme, responsive sidebar navigation, and an Nginx reverse proxy so the browser never talks directly to the API (no CORS issues).

## Included with the appliance

The [zPodFactory appliance](../install/index.md#deploy-the-appliance) deploys **zpodweb automatically** during first boot. The appliance install script:

1. Clones [zPodFactory/zpodweb](https://github.com/zPodFactory/zpodweb) into `~/git/zpodweb`
2. Pre-configures `.env` with the appliance API URL (`http://<appliance-ip>:8000`) and API token
3. Starts the zpodweb Docker Compose stack

Once the appliance finishes provisioning, open:

```
http://<appliance-ip>:8500
```

If a single target is configured, zpodweb **auto-connects** on page load — you land directly on the dashboard.

!!! info "Ports on the appliance"
    | Service | Default port | Purpose |
    | --- | --- | --- |
    | **zpodweb** | `8500` | Web UI |
    | **zPod API** | `8000` | REST API / OpenAPI docs at `/docs` |
    | **Prefect UI** | `8060` | Flow engine task monitoring |

## First login

### On the appliance (pre-configured)

The appliance writes the superuser API token into zpodweb's `.env` during install. Browse to `http://<appliance-ip>:8500` — no manual token entry is required when defaults are applied correctly.

### Manual or remote access

If you deploy zpodweb yourself, or connect from a workstation to a remote zPodFactory instance:

1. Open the zpodweb login page
2. Enter the **API URL** (e.g. `http://zpodfactory.domain.lab:8000`)
3. Enter your **API token** (from an administrator, or from `~/.config/zcli/.zclirc` on the appliance)

Target configurations are stored in the browser's `localStorage`. With a single saved target, zpodweb auto-connects on the next visit.

## Pages

zpodweb needs the zpodcore release with the same `major.minor` (zpodweb 0.99 needs zpodcore 0.99). The sidebar has:

| Page | What you can do |
| --- | --- |
| **Dashboard** | Your zPods or the whole factory (**Me / Factory**), an attention inbox, zPods by status and profile, capacity per endpoint, and the last 10 zPods with their network, footprint and age ([details](#dashboard)) |
| **zPods** | A **Table** and a **List** view, status tiles that filter, vCPU and memory totals, footprint and age, and hover summaries of each zPod's networks and build progress ([details](#zpods)) |
| **Profiles** | View, edit, import and export profiles with their size and use, and import ready-made ones from the **Marketplace** ([details](#profiles-and-the-marketplace)) |
| **Metrics** | Instance statistics, zPods, endpoints and the engine over 24 hours to 12 months ([details](../admin/metrics.md#in-zpodweb)) |
| **Libraries** | Libraries with their git state as a commit tree, resync, and newer component versions to enable |
| **Components** | Status tiles, versions grouped by name, size and use, download progress with speed and time left, Retry and Upload on a failure, bulk enable and disable ([details](#components)) |
| **Endpoints** | Each endpoint's status and load, and a page per endpoint with **Overview**, **Networks**, **Usage** and **Permissions** tabs ([details](#endpoints)) |
| **Factory** | Superadmins only: instance statistics, the server's live load, uptime and pending updates |
| **Access** | Users, groups and every grant on one page, replacing Users and Groups ([details](#access)) |
| **Settings** | Settings in groups, with search, typed values, **modified** badges with Reset, and what each retention setting keeps |

The header holds the search, the uploads in progress, the factory's status (with what needs attention: a pending reboot, packages, new releases), **About** and **Preferences**.

- **About**: the versions running with update badges, this instance (install date, stack version, uptime, and the API's Swagger UI, ReDoc and `openapi.json`), what's new in the running version, a `zcli` quick start, and **Copy support info**.
- **Preferences**: saved in the browser, in three tabs (General, Pages, Ranges & time). How often pages auto-refresh, the page you land on after connecting, whose zPods the zPods page lists, the view it opens in, whether Components lists Active or All, the range Dashboard and Metrics open on, and how times read ("2h ago" or the date) and in which zone (the browser's or UTC, to line up with engine and vCenter logs).
- **Multi-target**: save several zPodFactory instances; one is active at a time, a single saved target auto-connects, and the tab title names the active target.

Hover cards are used everywhere: rest on a tile, a bar, a chart or a name for the figures behind it. Profile, endpoint and owner names are links that open their page with the item outlined.

## Dashboard

![zpodweb Dashboard](../../img/zpodweb/zpodweb-dashboard.png)

- **Me / Factory**: your own zPods, or the whole factory.
- **Needs attention**: the attention inbox. Failed deploys, failed downloads, profiles missing a component, endpoints down, partly read or in maintenance, a pending reboot, and old zPods once [`zpodfactory_zpod_old_days`](../admin/feature-flags.md#zpodfactory_zpod_old_days) is set.
- **Counts by status and profile**: each opens the zPods page filtered, and lists its zPods on hover.
- **Capacity · where can I deploy**: each endpoint's CPU, memory and zPod datastore against what the cluster has.
- **Recent zPods**: the last 10 with their owners, profile, endpoint, network and age. Rest on the Network cell for the zPod's summary, or on a building zPod's row for its build progress.

## zPods

The zPods page has two views, set in Preferences and switched from the toolbar:

- **Table**: one row per zPod, with columns you pick from the **Columns** menu, including Footprint and Age.
- **List**: each zPod is a row with its status as a coloured bar (striped and moving while it builds or is deleted), its components in their topology colours, its `/24` and the user networks it routes globally, endpoint, owners and age.

![zpodweb zPods page, List view](../../img/zpodweb/zpodweb-zpods-list.png)

In both views, status tiles filter the list, and the toolbar has profile, endpoint and owner filters and a sort menu. Rest on a zPod's networks for a short summary: a small diagram of its trunk, VLANs, NSX T1 and zcore, and each storage's usage. Rest anywhere else on a building zPod's row for its build progress, which moves at each stage (network and vApp, then each component through BUILDING, POST_SCRIPTS and CONFIG_SCRIPTS).

![zpodweb zPods page, a zPod's network summary on hover](../../img/zpodweb/zpodweb-zpods-network-summary.png)

Ages are coloured on a heat scale up to [`zpodfactory_zpod_old_days`](../admin/feature-flags.md#zpodfactory_zpod_old_days), and stay neutral while it is `0`, its default.

## The zPod page

A zPod's page keeps its name, status, profile, endpoint, owners, a **Copy password** pill and **Destroy** in a header, above seven tabs. The tab is in the address (`?tab=activity`), so a link opens on it.

| Tab | What it shows |
| --- | --- |
| **Overview** | A strip with the components (how many active), the vCPU, memory and storage the zPod was given and its last activity, then its details (DNS, endpoint, password, features) and permissions |
| **Topology** | The interactive network diagram: NSX T0/T1, the trunk, zcore's interfaces with live status, static routes and the components |
| **Components** | Add and remove components, with a **Placement & network** section ([details](components.md#placement-and-network)); each component's status, login user and a copyable `ssh` or `talosctl` command |
| **Networks & DNS** | The zPod's networks and DNS records ([details](#zpod-networks)) |
| **Storage & NFS** | zcore's disks, storages, folders and NFS exports ([details](#zpod-storage)) |
| **Usage** | The zPod's VMs as vCenter sees them and their history ([details](#zpod-usage)) |
| **Activity** | The zPod's [activity log](zpods.md#activity-log), with each operation as a timeline ([details](#zpod-activity)) |

![zpodweb zPod page, Overview tab](../../img/zpodweb/zpodweb-zpod-overview.png)

### zPod usage

The **Usage** tab is the web side of [`zcli zpod usage`](zpods.md#usage):

- **Tiles**: vCPU allocated (one square per vCPU, greyed when its VM is powered off), CPU used with the last 3 hours as small bars, memory allocated, and storage used against provisioned.
- **VM table**: each VM's vCPU, memory, NICs, disks, provisioned and committed disk, CPU used against its ceiling with demand faintly beyond, and host memory (active and consumed against allocated). A VM resized in vCenter since the deploy is flagged.
- **Memory breakdown**: consumed, active and reclaimed (ballooned, compressed, swapped) per VM.
- **History**: CPU, memory and storage over 24 hours (every 5 minutes) to 12 months, with gaps where vCenter could not be read.
- **Refresh** reads the zPod's VMs from vCenter right away.

![zpodweb zPod Usage tab](../../img/zpodweb/zpodweb-zpod-usage.png)

### zPod activity

The **Activity** tab lists what people changed (networks, DNS, storage, components, permissions) and what the engine ran (deploys, destroys, disk and routing operations), newest first, with filters by area. While the zPod builds or is deleted, it follows it live every 5 seconds.

An operation opens into a timeline of its steps, one row per component (prep, deploy, postscripts, config scripts). Rest on a row for its steps in order, with their duration and when each started. A change opens into its details. The **Log** view shows the same as syslog-style lines. Superadmins get an **Open in Prefect** link on each operation.

![zpodweb zPod Activity tab, a deploy's timeline](../../img/zpodweb/zpodweb-zpod-activity.png)

## zPod networks

The zPod's **Networks & DNS** tab is the web side of [`zcli zpod network`](networks.md).

![zpodweb Networks & DNS tab, the Networks card's Topology view](../../img/zpodweb/zpodweb-networks-topology-tab.png)

More screenshots are in [Networks › In zpodweb](networks.md#in-zpodweb).

- **List**: every network on zcore with its live status, grouped by kind: zPod networks (routed globally), zcore networks (local) and user networks. You can fold the groups, and zpodweb remembers which ones are folded between visits.
- **Add**: a maintainer adds a VLAN network. The dialog derives the subnet from the gateway and shows the usable range and the number of IPs. Before it sends the request, it catches reserved VLANs, duplicates and overlaps.
- **Change**: enable or disable a network, turn masquerade on or off, or remove it. On a zPod whose zcore is older than 13.7, masquerade and enable/disable are shown as unavailable.
- **Routing** (superadmin): advertise a network to the NSX fabric or withdraw it, optionally as a dry run of the checks. You can follow the run to its verdict, and the failing check is shown when it fails. After a dry run passes, **Advertise for real** starts the real run at once.
- **Topology**: draws zcore and everything upstream of it, including the T1's interface and address on the zPod segment. Pick a network, and it animates its path to the internet, from the fabric and to the management network, saying why each path works or is blocked. The tab, network and path are in the URL, so you can share a link to the same view.

## zPod storage

The zPod's **Storage & NFS** tab is the web side of [`zcli zpod disk`, `zcli zpod storage` and `zcli zpod nfs`](storage.md). It needs zcore 13.7 on the zPod. On an older zcore, the tab shows a note instead of actions that would fail.

![zpodweb Storage & NFS tab, the Storage card](../../img/zpodweb/zpodweb-storage-card.png)

More screenshots are in [Storage and NFS › In zpodweb](storage.md#in-zpodweb).

- **Storages**: listed with their folders as a tree. Each one has a usage bar colored by how full it is (sizes on hover), its raw or LVM layout, mount, disk and NFS clients.
- **Folders**: a pulsing dot marks a folder that some host has mounted (hover to see which). Its share path (`zcore.<domain>:<path>`) is one click from the clipboard.
- **NFS server**: its state is shown on a line above the storages. Blank and leftover disks, and the system exports outside `/FILER`, are listed below them.
- **Layout**: draws each of zcore's disks with what is on it, and the total space.
- **Maintainer actions**:
    - add a storage on a new disk or a blank one, following the vCenter run, then zcore's steps;
    - grow a storage;
    - add folders, and change their owner and mode;
    - export folders to any host or to chosen clients (the zPod's networks are offered in one click), with ready-to-copy ESXi and Linux mount commands;
    - delete a storage, either keeping its data on the disk or removing the disk too, after typing its name;
    - remove a blank or leftover disk.
- **Protected items** (STORAGE01, NFS-01, the deploy's disks, system exports): shown disabled, with the reason.

## Profiles and the marketplace

The **Profiles** page shows each profile's size (VMs, vCPU, memory and disk, from each component's sizing in the profile or its [default sizing](../admin/components.md#default-sizing)), its use (zPods, deploys, success rate, median deploy time), a **ready** or **missing** badge, and an **unused** tag. A missing component is boxed in red on the profile's diagram. Nested components are listed in the size's hover card but left out of the totals, which count only the VMs the endpoint runs.

![zpodweb Profiles page](../../img/zpodweb/zpodweb-profiles.png)

**Browse Marketplace** opens a gallery of ready-made profiles from the [zPodProfiles](https://github.com/zPodFactory/zPodProfiles) catalog, with search, category and tag filters and a **ready to import** switch. Each profile shows its topology, a description, and where each of its components stands in this factory. Importing enables in one click the components the factory can download, shows their progress, and asks for an upload when it can't fetch one; **Import** unlocks once every component is active.

![zpodweb Profile Marketplace](../../img/zpodweb/zpodweb-profile-marketplace.png)

The catalog is set with `ZPODWEB_PROFILE_MARKETPLACE_URL` (the public zPodProfiles by default), and each browser can point at another one, a private fork for example, from the marketplace's **Catalog source**.

## Components

The **Components** page is the usual starting point for preparing OVA/ISO files before building profiles or zPods:

![zpodweb Components page](../../img/zpodweb/zpodweb-components.png)

- **Browse**: status tiles that filter, a library filter, versions grouped by name, and each component's size, deploys in the last 30 days, the zPods holding it, when it was last used and the profiles that name it. The Status column reads ACTIVE or INACTIVE, and shows the download only while it runs or after it failed.
- **Enable**: triggers the same download engine as `zcli component enable`, with a progress bar giving the GB, speed and time left. VMware products use the factory's [Broadcom download token](../admin/broadcom-download-token.md).
- **Failed download**: the row says what the failure likely means and what to do, with **Retry**, **Upload** and **Dismiss**. See [Download status](../admin/components.md#download-status).
- **Upload**: provide binaries manually when the depot download is unavailable (equivalent to `zcli component upload`); checksum matching enables the correct component automatically.
- **Disable**: refused with the names of the profiles and zPods that use the component; superadmins can tick **Force**. Several components can be enabled or disabled at once.

Set `zpodfactory_broadcom_download_token` under **Settings** in the Web UI (or via CLI) before enabling Broadcom depot components such as NSX or vCenter OVAs.

## Endpoints

The **Endpoints** page shows each endpoint's status with its last vCenter and NSX check, then its load, zPods, hosts, subnets and contention as tiles. An amber vCenter dot means the last collection missed a section (hosts, datastore, VM or vApp list), named in its hover card.

Each endpoint has its own page:

- **Overview**: its vSphere and NSX settings, side by side, and an optional vSphere Distributed Switch.
- **Networks**: **Advertised networks**, the endpoint's zPod range drawn as a map of `/24`s, each zPod's in its status colour, and the user networks the zPods route globally as a tree from the physical network through the T0 to each zPod's T1. A zPod outside the range, or a user network inside it, is flagged.
- **Usage** (superadmins): the cluster's CPU, memory and zPod datastore against capacity, overcommit ratios, memory saved by transparent page sharing and taken back from VMs, contention (CPU ready, CPU and memory latency, disk latency) coloured against rule-of-thumb thresholds, a **Hosts** table with the busiest host and DRS balance, and the hosts over time.
- **Permissions**: the users and groups who can see and deploy on the endpoint.

Superadmins put an endpoint in maintenance, or end it, from its page. Its yellow **MAINTENANCE** status says on hover what it blocks. See [Maintenance](../admin/endpoints.md#maintenance).

![zpodweb Endpoint Networks tab, advertised networks](../../img/zpodweb/zpodweb-endpoint-networks.png)

![zpodweb Endpoint Usage tab](../../img/zpodweb/zpodweb-endpoint-usage.png)

## Access

**Access** replaces the Users and Groups pages (old `/users` links redirect), so who has access, and to what, lives on one page:

| Tab | What it shows |
| --- | --- |
| **Overview** | User and group tiles; a tile opens the Users tab filtered |
| **Users** | Superadmins create, edit, enable, disable and delete users, reset their API token, and set their [Max zPods](../admin/users.md#per-user-zpod-quota); each user's zPods against their quota, footprint and deploys, with stale and never-logged-in tags. Other users see and edit only their own profile |
| **Groups** | Group cards with their grants and members' activity, and a preview of who loses what before a remove or delete |
| **Grants** | Edit access from one user's or group's side: a switch per endpoint and a none / user / admin / owner choice per zPod, with what comes through a group shown beside it |
| **Endpoints matrix**, **zPods matrix** | Every user or group against every endpoint or zPod |
| **Access Map** | Pick a user or a group and see everything it reaches, and through which group |

![zpodweb Access Map](../../img/zpodweb/zpodweb-access-map.png)

These pages match the `zcli user`, `zcli group`, `zcli zpod permission` and `zcli endpoint permission` commands. See [Users, groups & permissions](../admin/users.md).

## Manual deployment

For development or non-appliance installs, zpodweb runs as a Docker container:

```bash
git clone https://github.com/zPodFactory/zpodweb.git
cd zpodweb
cp .env.example .env
# Edit .env — set ZPODWEB_DEFAULT_ZPODFACTORY_API_URL and _API_TOKEN
docker compose up -d --build
```

Open `http://localhost:8500` (or the port set in `ZPODWEB_DEFAULT_UI_PORT`).

The main `.env` variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ZPODWEB_DEFAULT_ZPODFACTORY_NAME` | `zPodFactory` | Target name shown in the login form |
| `ZPODWEB_DEFAULT_ZPODFACTORY_API_URL` | | zPod API URL pre-filled in the login form |
| `ZPODWEB_DEFAULT_ZPODFACTORY_API_TOKEN` | | API token pre-filled in the login form |
| `ZPODWEB_DEFAULT_UI_PORT` | `8500` | Port zpodweb listens on |
| `ZPODWEB_PREFECT_UI_URL` | unset | The engine's Prefect UI, for the **Open in Prefect** links. Unset: the URL the factory reports |
| `ZPODWEB_PROFILE_MARKETPLACE_URL` | the public [zPodProfiles](https://github.com/zPodFactory/zPodProfiles) | The profile marketplace catalog |

Variables are read at build time: rebuild (`docker compose up -d --build`) after changing one. See the [zpodweb README](https://github.com/zPodFactory/zpodweb#production-deployment-docker) for the development setup (`npm run dev`).

## Source repository

- GitHub: [https://github.com/zPodFactory/zpodweb](https://github.com/zPodFactory/zpodweb)
- Stack: React 19, TypeScript, Vite, Tailwind CSS, Radix UI, Zustand, Recharts
