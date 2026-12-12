# 🛡️ AegisVE — Hybrid Zero-Trust DevSecOps Cloud (Proxmox VE + Azure)

> Deterministic, zero-LLM kernel containment at the on-premises edge, backed by a 10-service Azure cloud SOC and continuous NIST OSCAL 1.1.2 compliance plane.

![Release](https://img.shields.io/badge/release-v4.0.0-blue)
![Proxmox VE](https://img.shields.io/badge/Proxmox%20VE-SDN%20%2B%20LXC-orange)
![Azure Hybrid](https://img.shields.io/badge/Azure%20Hybrid-10%20Services-0078D4)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC)
![Cilium Tetragon](https://img.shields.io/badge/Cilium%20Tetragon-eBPF%20Enforcement-purple)
![NIST 800-53](https://img.shields.io/badge/NIST%20800--53-OSCAL%201.1.2-brightgreen)

AegisVE turns a Proxmox VE node into a **self-defending hybrid cloud**. It automates on-premises and Azure infrastructure provisioning with **Terraform** and **Ansible**, replaces static credentials with **SPIRE + OpenBao** ephemeral mTLS identities, detects zero-day network anomalies with an anti-poisoning Explainable AI (XAI) Autoencoder, and compiles deterministic **Cilium Tetragon eBPF** policies in milliseconds—killing unauthorized processes in kernel space while preserving critical security workloads, self-healing via TTL rollback, and streaming live telemetry, containment alerts, and **NIST OSCAL 1.1.2** compliance snapshots to **Microsoft Azure**.

---

## ⚡ Why AegisVE?

| Capability | Traditional SIEM / SOAR | LLM-Driven Security Agents | AegisVE (v4 Hybrid) |
| :--- | :--- | :--- | :--- |
| **Response Time** | Minutes (human / playbook) | Seconds (API latency) | **Milliseconds (kernel eBPF)** |
| **Hallucination Risk** | None | High (probabilistic rules) | **Zero (deterministic compiler)** |
| **Explainability** | Static rule IDs | Black-box text summary | **Quantitative XAI feature attribution (%)** |
| **Credential Hygiene** | Static API keys / SSH | Static tokens | **Ephemeral mTLS (SPIRE + OpenBao) & Azure Managed Identity** |
| **Compliance** | Manual point-in-time audits | Unverified | **Automated NIST 800-53 OSCAL 1.1.2 archived to Azure Blob** |
| **Deployment Model** | Siloed on-prem or cloud | Cloud-dependent | **Hybrid: Proxmox eBPF Edge + 10-Service Azure SOC Plane** |

---

## ☁️ Hybrid Cloud Architecture (Proxmox Edge → Azure SOC)

AegisVE splits real-time kernel enforcement from cloud-scale observability and compliance:

* **On-Premises Edge (Proxmox VE):** Runs Cilium Tetragon eBPF enforcement, the PyTorch/NumPy XAI Autoencoder IDS (`dl_xai_ids.py`), local SOAR containment (`0 → 137 → 0`) with TTL policy rollback, LXC workload hardening, and continuous OSCAL 1.1.2 SSP generation.
* **Cloud Compliance & SOC Plane (Microsoft Azure):** Provisioned entirely via **Terraform (`hashicorp/azurerm`)** in `southcentralus`, ingesting live anomaly telemetry, XAI feature attributions, high-severity containment events, and versioned compliance archives.

### Azure 10-Service Stack

| # | Azure Service | Category | Role in AegisVE |
| :--- | :--- | :--- | :--- |
| 1 | **Virtual Network (VNet) + NSG** | Core — Networking | Isolated `10.20.0.0/16` cloud network with strict inbound SSH/HTTPS security rules |
| 2 | **Azure Virtual Machine** | Core — Compute | Hardened Linux relay node (`aegisve-relay-vm`) for cloud-side testing and Ansible management |
| 3 | **Azure Blob Storage (Versioned)** | Core — Storage | Tamper-resistant archive (`oscal-ssp-archive`) receiving automated OSCAL 1.1.2 SSP snapshots every 15 minutes |
| 4 | **Entra ID & Managed Identity** | Core — Identity | User-Assigned Managed Identity (`aegisve-identity`) for zero-trust RBAC without hardcoded keys |
| 5 | **Azure Monitor & Log Analytics** | Core — Observability | Centralized cloud SIEM workspace ingesting Container App logs and hybrid telemetry |
| 6 | **Azure Container Registry (ACR)** | Managed — Immutable | Hosts versioned Docker/Podman images (`aegisve-dashboard:v1`) of the cloud SOC receiver |
| 7 | **Azure Container Apps** | Managed — Serverless | Runs the containerized AegisVE Hybrid Cloud SOC dashboard over public HTTPS with scale-to-zero |
| 8 | **Azure Key Vault** | Managed — Security | RBAC-enabled vault storing cloud integration secrets and encryption keys |
| 9 | **Azure Logic Apps** | Managed — Serverless SOAR | Cloud-side SOAR playbook engine triggered by high-severity containment alerts |
| 10 | **Azure Event Grid** | Managed — Eventing | Decoupled event bus receiving `score >= 30.0` containment triggers (`AegisVE.ContainmentTriggered`) from Proxmox |

### Hybrid Telemetry & Compliance Flow

```text
[Proxmox VE Edge]
  ├── Cilium Tetragon + XAI-IDS (/var/log/xai-ebpf-synth.jsonl)
  ├── SOAR Responder (/var/log/soar-responder.jsonl)
  │     └──▶ aegis-azure-bridge (systemd)
  │            ├──▶ Azure Container Apps (Live Hybrid SOC Dashboard + Log Analytics)
  │            └──▶ Azure Event Grid (score >= 30.0) ──▶ Azure Logic Apps (Cloud SOAR)
  └── OSCAL 1.1.2 SSP (/var/log/proxmox-oscal-ssp.json)
        └──▶ sync_oscal_azure.sh (cron, 15m) ──▶ Azure Blob Storage (oscal-ssp-archive)
