# User Guide

Once an administrator has set up the factory, you manage your zPods from the **[Web UI](web-ui.md)** (zpodweb, at `http://<appliance-ip>:8500`) or from the **zcli** command line. Both use the same zPod API, so pick whichever suits the task: the Web UI for day-to-day work and a visual view of networks and storage, `zcli` for scripts and automation (see [Set up the zPod CLI (zcli)](../zcli.md)).

| Page | What it covers |
| --- | --- |
| [Web UI](web-ui.md) | zpodweb: what it shows, and how to connect it to a factory |
| [zPods](zpods.md) | List, create, access and destroy zPods; their usage and activity log |
| [Components](components.md) | List the available components, and add them to a zPod |
| [Networks](networks.md) | VLAN networks on a zPod's zcore, masquerade, and routing to the NSX fabric |
| [Storage and NFS](storage.md) | Disks, storages and folders on a zPod's zcore, and their NFS exports |
| [DNS records](dns.md) | Records in a zPod's DNS zone, and how zPod DNS works |

New to zPodFactory? Read [Concepts & architecture](../concepts.md) first.
