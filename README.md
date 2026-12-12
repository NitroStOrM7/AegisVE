[live_demo_extended.py](https://github.com/user-attachments/files/36268119/live_demo_extended.py)# 🛡️ AegisVE — Zero-Trust DevSecOps Private Cloud for Proxmox VE

> **Deterministic, zero-LLM kernel containment and continuous OSCAL 1.1.2 compliance for Proxmox VE.**

[![Release](https://img.shields.io/badge/release-v3.0.0-blue.svg)](https://github.com/NitroStOrM7/proxmox-devsecops-private-cloud/releases/tag/v3.0.0)
[![Proxmox VE](https://img.shields.io/badge/Proxmox%20VE-SDN%20%2B%20LXC-E57000.svg)](#architecture)
[![eBPF](https://img.shields.io/badge/Cilium%20Tetragon-eBPF%20Enforcement-purple.svg)](#verified-5-stage-containment-proof-0--137--0)
[![Compliance](https://img.shields.io/badge/NIST%20800--53-OSCAL%201.1.2-brightgreen.svg)](#continuous-oscal-112-compliance)

AegisVE turns a Proxmox VE node into a **self-defending private cloud**. It automates infrastructure provisioning with OpenTofu and Ansible, replaces static credentials with SPIRE + OpenBao ephemeral mTLS identities, detects zero-day network anomalies with an anti-poisoning Explainable AI (XAI) Autoencoder, and compiles deterministic **Cilium Tetragon eBPF** policies in milliseconds—killing unauthorized processes in kernel space while preserving critical security workloads and self-healing automatically via TTL rollback.

---

## ⚡ Why AegisVE?

| Capability | Traditional SIEM / SOAR | LLM-Driven Security Agents | **AegisVE (v3)** |
| :--- | :---: | :---: | :---: |
| **Response Time** | Minutes (human / playbook) | Seconds (API latency) | **Milliseconds (kernel eBPF)** |
| **Hallucination Risk** | None | High (probabilistic rules) | **Zero (deterministic compiler)** |
| **Self-DoS Protection** | Manual | Unpredictable | **45s Auto-TTL + Allowlists** |
| **Poisoning Resistance** | N/A | Vulnerable to prompt/data drift | **Safe-Margin Gate + ±0.15 Clamp** |
| **Compliance Evidence** | Manual audit prep | N/A | **Live OSCAL 1.1.2 SSP** |

---

## 🚀 1-Command CLI Install

Install the unified `aegisctl` CLI on your Proxmox VE host:

```bash
curl -fsSL [https://raw.githubusercontent.com/NitroStOrM7/proxmox-devsecops-private-cloud/main/install.sh](https://raw.githubusercontent.com/NitroStOrM7/proxmox-devsecops-private-cloud/main/install.sh) | sudo bash
