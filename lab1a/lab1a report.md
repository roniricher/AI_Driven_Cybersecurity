# Laboratory 1a Report: Raw Security Logs → Rule-Based Detection → MITRE ATT&CK → SOC Dashboard

---

## 1. Docker Verification & Dashboard Screenshot

### Docker Environment Verification
* **Client:** Docker `29.9.3` (`windows/amd64`, Context: `desktop-linux`)
* **Server:** Docker Desktop `4.100.1` (`247138`), Engine `29.9.3`
* **Configuration & Containers (`docker compose ps`):**
  * `lab1a-dashboard` (`lab1a-mitre-soc-dashboard`) — Status: **Up**, Ports: `0.0.0.0:8000->8000/tcp`
  * `mitre-log-detector` (`lab1a-mitre-soc-detector`) — Status: **Up** (`FAILED_PASSWORD_THRESHOLD=3`, `SCAN_INTERVAL_SECONDS=5`)

### SOC Dashboard — Clean Baseline (`http://localhost:8000`)
* **STIX Status:** `Loaded` (`enterprise-attack-mini.json`, 2 techniques loaded)
* **Total Findings:** `2` (`High severity: 1`, `Medium severity: 1`)

![Clean Baseline SOC Dashboard]![alt text](image.png)

---

## 2. Initial Clean-Baseline Finding Count

* **Total findings:** **2** (High severity: **1**, Medium severity: **1**)
  1. **T1046 — Network Service Discovery** from `172.18.0.7` (`Severity: Medium`, `STIX lookup: Resolved from STIX`)
  2. **T1110 — Brute Force** from `172.18.0.5` (`Severity: High`, `STIX lookup: Resolved from STIX`)

---

## 3. Final Finding Count Before Simulator Use

* **Total findings:** **3** (High severity: **1**, Medium severity: **2**)
  1. **T1046 — Network Service Discovery** from `172.18.0.7` (`Severity: Medium`)
  2. **T1046 — Network Service Discovery** from `192.0.2.77` (`Severity: Medium`)
  3. **T1110 — Brute Force** from `192.0.2.55` (`Severity: High`)

![Final SOC Dashboard Before Simulator Use (After C4)](image_e29f4c.png)

---

## 4. Evidence → Rule → Technique → Tactic → Uncertainty Table

| Evidence | Rule | Technique | Tactic | Uncertainty |
| :--- | :--- | :--- | :--- | :--- |
| **Line 5:** `2026-07-11T09:04:20 INFO Network scan detected from 172.18.0.7 against ports 22,80,443,3306` | Any log line containing the substring `Network scan detected` triggers a Medium-severity candidate finding. | **T1046** — Network Service Discovery (`attack-pattern--lab1a-t1046`) | Discovery | A static substring match confirms a scan event was logged from `172.18.0.7`, but does not verify malicious intent, unauthorized origin, or whether any targeted ports/services responded. |
| **Lines 2–4:** Three `WARN Failed password for root from 172.18.0.5` records (ports `44231`, `44232`, `44233`). | Counting 3 or more lines containing `Failed password` from the same source IP (`FAILED_PASSWORD_THRESHOLD=3`, no time window) triggers a High-severity candidate finding. | **T1110** — Brute Force (`attack-pattern--lab1a-t1110`) | Credential Access | Three failed logins from a single IP indicate repeated authentication failures, but do not establish attacker identity, brute-force intent, compromise success, or rule out user typos or misconfigured automation. |

---

## 5. Activity C Results (C1–C4 Controlled Changes)

> **Pre-experiment setup:** `logs/security.log` was backed up to `logs/security.log.bak` and the `simulator` service was confirmed stopped throughout C1–C4.

### C1 — Below threshold
* **Changed lines:** Removed one of the three `Failed password for root from 172.18.0.5` lines (leaving 2 failed password records for `172.18.0.5`).
* **Predicted result:** `T1110` for `172.18.0.5` disappears; `T1046` for `172.18.0.7` remains; total findings = `1` (`0` High, `1` Medium).
* **Actual result:** Total findings dropped to `1` (`0` High, `1` Medium); only `T1046` from `172.18.0.7` remained displayed on the dashboard.
* **Explanation:** The detector aggregates `Failed password` lines per source IP against `FAILED_PASSWORD_THRESHOLD=3`. Reducing `172.18.0.5` from 3 to 2 events placed it below the threshold, so no `T1110` finding was generated.

![Activity C1 Dashboard Result](image_e29444.png)

---

### C2 — Three failures from three different IPs
* **Changed lines:** Appended three `Failed password` lines originating from three distinct source IPs:
  ```text
  2026-10-22T10:00:00Z WARN Failed password for test from 192.0.2.51 port 40001 ssh2
  2026-10-22T10:00:02Z WARN Failed password for test from 192.0.2.52 port 40002 ssh2
  2026-10-22T10:00:04Z WARN Failed password for test from 192.0.2.53 port 40003 ssh2
  ```
* **Predicted result:** No new `T1110` finding is created; total findings remain `1`.
* **Actual result:** Total findings remained `1` (`0` High, `1` Medium); no `T1110` alert appeared for `192.0.2.51`, `192.0.2.52`, or `192.0.2.53`.
* **Explanation:** Because the rule counts failed password attempts per individual source IP rather than globally across all log entries, each of the three new IPs had a count of `1` (`< 3`) and did not trigger `T1110`.

![Activity C2 Dashboard Result](image_e29842.png)

---

### C3 — Threshold crossing
* **Changed lines:** Appended three `Failed password` lines from the same source IP (`192.0.2.55`):
  ```text
  2026-10-22T10:01:00Z WARN Failed password for test from 192.0.2.55 port 40001 ssh2
  2026-10-22T10:01:02Z WARN Failed password for test from 192.0.2.55 port 40002 ssh2
  2026-10-22T10:01:04Z WARN Failed password for test from 192.0.2.55 port 40003 ssh2
  ```
* **Predicted result:** A new High-severity `T1110` finding appears for `192.0.2.55`; total findings increase to `2` (`1` High, `1` Medium).
* **Actual result:** Total findings increased to `2` (`1` High, `1` Medium), displaying a new `T1110 - Brute Force` finding for `192.0.2.55` (`"3 failed password events were detected from 192.0.2.55."`).
* **Explanation:** Source IP `192.0.2.55` reached 3 failed password entries, meeting `FAILED_PASSWORD_THRESHOLD=3` (without any time-window restriction) and triggering a candidate `T1110` alert enriched via STIX.

![Activity C3 Dashboard Result](image_e29b8b.png)

---

### C4 — Add another scan
* **Changed lines:** Appended one network scan line:
  ```text
  2026-10-22T10:02:00Z INFO Network scan detected from 192.0.2.77 against ports 22,80,443
  ```
* **Predicted result:** A new Medium-severity `T1046` finding appears for `192.0.2.77`; total findings increase to `3` (`1` High, `2` Medium).
* **Actual result:** Total findings increased to `3` (`1` High, `2` Medium), adding a second `T1046 - Network Service Discovery` finding for `192.0.2.77`.
* **Explanation:** Every single log line containing `Network scan detected` immediately produces a Medium-severity `T1046` candidate finding regardless of prior history or event thresholds.

![Activity C4 Dashboard Result](image_e29f4c.png)

---

## 6. SOC Narrative (100–150 words)

In the clean baseline log, factual records showed three failed SSH password attempts for root from 172.18.0.5 and a logged network scan from 172.18.0.7 across ports 22, 80, 443, and 3306. Using deterministic rules and local STIX data, the detector interpreted the three same-IP failures as candidate Brute Force activity (T1110, Credential Access) and the scan entry as Network Service Discovery (T1046, Discovery). Controlled tests confirmed that counts below three or spread across distinct IPs did not trigger T1110, whereas three failures from 192.0.2.55 and a new scan line from 192.0.2.77 generated additional findings. Nevertheless, uncertainty remains substantial: rule matches reflect text and count patterns without time windows, not verified adversary intent, successful compromise, or operational context such as authorized scanning or misconfiguration. Analysts should corroborate these alerts with additional telemetry before confirming an incident.