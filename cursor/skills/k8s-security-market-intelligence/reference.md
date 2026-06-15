# Reference: taxonomy, competitors, rubric

## Topic taxonomy

Use one primary topic; add secondary tags if needed.

| Topic | Examples | Typical products |
|---|---|---|
| `supply-chain` | SBOM, signing, provenance, attestations, CI/CD gates | TAS, TPA, TSSC, OpenShift, ACS |
| `image-hardening` | base images, trusted images, CVE in images, minimal images | TPA, OpenShift, ACS |
| `library-deps` | npm/maven deps, dependency confusion, polluted code | TPA, TSSC, TAS |
| `vm-security` | VMs on OpenShift, KubeVirt, VM scanning | OpenShift, ACS |
| `runtime` | process anomalies, eBPF, Falco, zero-day, kill chain | ACS, OpenShift |
| `admission-policy` | Kyverno, OPA, Gatekeeper, admission control, guardrails | ACS, OpenShift |
| `network-segmentation` | network policies, microsegmentation, L7 firewall | ACS |
| `compliance` | CIS, STIG, PCI, FedRAMP, audit evidence | ACS, TPA, OpenShift |
| `vuln-mgmt` | scanning, prioritization, alert fatigue, false positives | ACS, TPA |
| `platform-ops` | tool sprawl, golden paths, developer velocity vs security | OpenShift, TSSC |

## Framing patterns

| Frame | Listen for |
|---|---|
| **pain** | alert fatigue, audit panic, breach fear, skills gap, delayed deploys |
| **solution** | consolidate tools, shift left, platform approach, policy-as-code |
| **trust** | verify ingredients, provenance, signed artifacts, tamper evidence |
| **org** | security vs platform team, who owns K8s security, DevSecOps alignment |

## Red Hat product routing

Tag **all** products that apply.

| Signal theme | Tags |
|---|---|
| Cluster runtime, policies, vulns, compliance scans | ACS (+ OpenShift if platform-native) |
| Cryptographic signing, keyless signing, artifact trust | TAS (+ TSSC) |
| SBOM, profiles, dependency analysis, hardening baselines | TPA (+ TSSC) |
| SCCs, built-in operators, compliance operator, platform control plane | OpenShift |
| End-to-end code-to-cloud supply chain narrative | TSSC, TAS, TPA, OpenShift, ACS (as integrated) |

If unclear, add tag `needs-pmm-routing`.

## Competitor & tool watchlist

### Platform / suite (direct RH overlap)

| Vendor | Track | Search aliases |
|---|---|---|
| **SUSE** | SUSE Security, NeuVector, Rancher Security | `SUSE Security`, `NeuVector`, `Rancher Security`, `Rancher Prime security` |
| Wiz | Wiz for Kubernetes | `Wiz`, `Wiz K8s` |
| Palo Alto | Prisma Cloud, Compute | `Prisma Cloud`, `Prisma Compute` |
| Aqua | Aqua Platform | `Aqua Security`, `Aqua Platform` |
| Sysdig | Sysdig Secure | `Sysdig Secure`, `Sysdig` |
| Microsoft | Defender for Containers | `Defender for Containers` |

**SUSE high-value patterns:** evaluate/replace/migrate vs OpenShift or ACS; NeuVector ↔ other runtime tools; Rancher unified security UI; 2026 Trivy scanner + eBPF process enforcer previews; OpenShift → Rancher migration content.

### Point tools & OSS (displacement signals)

Sigstore, Cosign, Trivy, Grype, Falco, Kyverno, OPA, Gatekeeper, Snyk Container, Anchore, Cilium/Tetragon (eBPF runtime).

## Confidence rubric

| Level | Criteria |
|---|---|
| **High** | ≥2 independent sources in window OR review trend (≥3 similar reviews/90d); explicit decision/evaluation language; clear product/tool mapping |
| **Medium** | Single credible source with strong detail, OR multiple weak sources same theme |
| **Low** | Generic complaint, CVE-only, install/help thread, no decision context |

## Alert threshold (interrupt + write alert file)

Alert only when **all** are true:
- Confidence **High**
- Lens includes **messaging** or **displacement** or **competitive**
- Explicit decision language: switching, evaluating, replacing, consolidating, migrating
- Maps to ≥1 RH product pillar

**Do not alert on:** single CVE threads, generic "K8s security is hard", tool name drops without evaluation context.

## Priority tie-breaker

When ranking signals for digest real estate or alert precedence:
1. Messaging deltas
2. Displacement
3. Competitive narrative
4. Content opportunities

## Review site search themes (weekly)

- "Advanced Cluster Security" OR "RHACS" OR "Red Hat ACS"
- "OpenShift" + security
- "NeuVector" OR "SUSE Security"
- "Trusted Artifact Signer" OR "Sigstore" + OpenShift
- "SBOM" + Kubernetes + (compliance OR signing)
- Compare/replace language against Aqua, Prisma, Wiz, Sysdig

## Recommended messaging changes (§4 rubric)

Convert §3 messaging deltas into §4 PMM draft recommendations.

| Priority | When to use |
|---|---|
| **P1** | High confidence + delta type gap, threat, or opportunity with ≥2 sources |
| **P2** | Medium confidence validate/opportunity, or single strong source |

| Change verb | Meaning |
|---|---|
| **Emphasize** | Baseline exists; market momentum supports turning up volume |
| **Add** | Baseline missing a theme the market now expects |
| **De-emphasize** | Message is accurate but mis-timed or over-weighted vs practitioner focus |
| **Retire** | Message conflicts with market reality or competitive narrative |
| **Reframe** | Core truth holds; wording or proof point needs shift |

Always include banner: **PMM review required — draft only.**

## Weekly battle card (§7 rubric)

**Audience:** Account Executives (not SA-deep architecture; enough technical credibility to hold a discovery call).

**Personas** (tag every question and grenade):

| Tag | Role |
|---|---|
| **ITDM** | CIO, VP IT/Infrastructure, CISO (economic buyer) |
| **Platform Architect** | K8s/OpenShift platform owner, principal architect |
| **SRE Leader** | Head of SRE/platform eng, ops director |

**Multi-competitor rule:** Include comparison rows for every watchlist vendor with **Medium+** in-window evidence. Typical set: Wiz/CNAPP graph, SUSE Security/NeuVector bundle, Prisma Cloud, Aqua/Sysdig runtime, OSS DIY (Kyverno/Cosign/Trivy). Skip vendors with no signal — note in method notes if intentionally omitted.

**Grenades** (landmine questions):

- Purpose: surface gaps in competitor or DIY approaches early in the cycle
- Minimum **3** per weekly card, across **≥2** competitor themes
- Must include **Intel basis** URL from current scan (Reddit, review site, vendor blog, news)
- **Listen for:** evasive answers, “we use benchmarks only,” “single pane of glass,” “agentless is enough”
- **RH follow-up:** tie to OpenShift platform, ACS admission/runtime, TAS/TSSC verify-at-deploy

**Discovery questions:**

- 3–5 per persona (9–15 total) OR balanced mix
- Qualify: ownership, enforcement vs visibility, multi-cluster, OpenShift vs upstream K8s

**Standalone file:** Duplicate §7 to `output/battlecards/YYYY-MM-DD-weekly-battlecard.md` with companion digest path in header.
