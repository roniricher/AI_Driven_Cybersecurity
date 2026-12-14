# Laboratory Summary Report — Morpheus Lite Laboratory v1.0

**Student Name & ID:** `[To be completed: Full Name & Student ID]`

**Selected Alert ID (`alert_id`):** `alert-0-137`

**Correlation ID (`correlation_id`):** `31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5`

## 1. Infrastructure & Startup Verification (Checkpoints 1–5)

| Checkpoint | Component / Stage | Verification Status | Details / Notes | 
| ----- | ----- | ----- | ----- | 
| **CP 1** | Redpanda & Redpanda Console (`http://localhost:8080`) | Completed | `redpanda` and `redpanda-console` containers are running | 
| **CP 2** | Telemetry Generator (`telemetry_generator.py`) | Completed | Synthetic security events produced continuously without connection errors | 
| **CP 3** | Anomaly Detector (`morpheus_lite_detector.py`) | Completed | Telemetry analyzed and alerts published to `morpheus.alerts` | 
| **CP 4** | Agent Orchestrator (`agent_orchestrator.py`) | Completed | Case processed and moved to `awaiting_human_decision` (`alert-0-137`) | 
| **CP 5** | Streamlit Dashboard (`http://localhost:8501`) | Completed | **Morpheus Lite Agentic SOC Dashboard** active and synchronized | 

## 2. Case Selection & Dashboard Synchronization (Checkpoint 6)

Verified that `alert-0-137` (`correlation_id`: `31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5`) appears consistently and remains synchronized across all dashboard panels (**All Cases**, **Active alert**, **Human Decision Queue**, and **Case Details**).

| Field | Value | 
| ----- | ----- | 
| `alert_id` | `alert-0-137` | 
| `correlation_id` | `31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5` | 
| Risk score | `80` | 
| User | `alice` | 
| Host | `db-01` | 
| Event type | `file_access` | 
| Fingerprint deviation | `67.9338` | 
| Inference provider | `deterministic` | 
| RAI approval required | `false` | 
| Current human decision | `pending` (System recommendation: `approve` for `increase_monitoring`) | 

## 3. Event Traceability Across Kafka / Redpanda Console (Checkpoint 7)

Trace of `alert-0-137` / `31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5` in Redpanda Console (`http://localhost:8080`):

| Topic | Observed Record Details (Complete from Redpanda Console) | 
| ----- | ----- | 
| `raw.logs` | `[To be completed: Raw synthetic telemetry record for user alice on db-01 (file_access) linked to 31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5]` | 
| `morpheus.alerts` | `[To be completed: Detector alert payload for alert-0-137 / 31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5]` | 
| `agent.investigations` | `[To be completed: Aggregated investigation record for alert-0-137 / 31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5]` | 
| `agent.explanations` | `Risk score 80. Strongest evidence: user-specific fingerprint deviation z=67.9338. Recommended next step: increase_monitoring.` | 
| `audit.rai` | `allowed: true`, `recommended_action: increase_monitoring`, `human_approval_required: false`, `policy_evidence_count: 1` | 
| `agent.meta_ai` | `approved: true`, `disposition: approve`, `uncertainty: 0.2`, `issues: []` | 
| `human.decisions` | `[To be completed after clicking Record decision: recorded approve decision and justification]` | 

### Reflection Question (Checkpoint 7): Why is `alert_id` useful for the dashboard, while `correlation_id` is useful for tracing activity across backend services?

* **`alert_id` (Dashboard & Analyst-Level Identifier):** Provides a human-readable, stable primary key (`alert-0-137`) for a security case inside the dashboard UI. It keeps all dashboard views (**All Cases**, **Active alert**, **Human Decision Queue**, and **Case Details**) synchronized so the analyst reviews evidence and records a decision for the exact same case.

* **`correlation_id` (Backend & Pipeline-Level Identifier):** Links distributed processing steps (`31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5`) across decoupled backend services and Kafka topics (`raw.logs` $\rightarrow$ `morpheus.alerts` $\rightarrow$ `agent.*` $\rightarrow$ `audit.rai` $\rightarrow$ `human.decisions`). It enables end-to-end observability, debugging, auditing, and message lineage reconstruction across the pipeline.

## 4. Four-Stage Case Analysis (Section 6)

### 4.1 Detection and Evidence

* **Strongest evidence:**

  An extreme user-specific behavioral deviation (`user-specific fingerprint deviation z=67.9338`) associated with a `file_access` event on host `db-01` by user `alice`, paired with a high risk score of `80`.

* **Missing or weak evidence:**

  The case relies on a single evidence item (`policy_evidence_count: 1`). Corroborating operational context is missing, such as the exact file paths or database tables accessed on `db-01`, data volume read or transferred, source IP/geolocation, timestamp context, authentication history, or independent Isolation Forest anomaly indicators.

### 4.2 XAI Explanation

1. **What triggered the alert?**

   A high user-specific fingerprint deviation (`z=67.9338`) during a `file_access` event on `db-01` by user `alice`, yielding a risk score of `80` and a recommended next step of `increase_monitoring`.

2. **Does the explanation match the displayed evidence?**

   Yes. The XAI summary (`Risk score 80. Strongest evidence: user-specific fingerprint deviation z=67.9338. Recommended next step: increase_monitoring.`) accurately reflects the evidence array (`0: "user-specific fingerprint deviation z=67.9338"`) and the RAI policy recommendation.

3. **Does it clearly distinguish observed evidence from interpretation?**

   Partially. It reports the observed quantitative metric (`z=67.9338`) and explicitly notes that human review remains authoritative (`Human review remains authoritative`), but it does not explain which underlying behavioral features deviated or why accessing files on `db-01` implies malicious intent.

4. **Does it overstate certainty?**

   It avoids claiming confirmed malicious activity and preserves human authority, though presenting a single metric (`z=67.9338`) without broader context can make the signal appear more conclusive than a single evidence item warrants.

5. **What additional evidence would improve confidence?**

   Application or database audit logs showing which specific files were accessed on `db-01`, bytes transferred, source IP/process lineage, and verification of whether `alice` had an authorized maintenance or analytical task.

### 4.3 RAI Decision

* **RAI interpretation:**

  The `RAI Policy Agent` permits (`allowed: true`) the recommended action `increase_monitoring` while enforcing that automated destructive actions are blocked (`Automated destructive actions are blocked`). Because `increase_monitoring` is a non-disruptive observational measure rather than an intrusive containment action, mandatory prior human approval is not required (`human_approval_required: false`), even when based on a single piece of evidence (`policy_evidence_count: 1`).

### 4.4 Meta-AI Review

* **Meta-AI interpretation:**

  The `Meta-AI Supervisory Agent` approved the recommendation (`approved: true`, `disposition: "approve"`) with a low uncertainty score (`uncertainty: 0.2`) and no flagged issues or follow-up questions (`issues: []`, `questions_or_requests: []`), stating that the decision is sufficiently supported for governed continuation (`Decision is sufficiently supported for governed continuation.`). In practice, the Meta-AI review endorsed continuation rather than critically challenging the reliance on a single evidence item, reinforcing the need for independent human judgment.

## 5. Human Decision & Evidence-Based Justification (Section 7)

* **Chosen decision:** `approve` (approving the recommended `increase_monitoring` action)

* **Written justification (for the Dashboard Justification field):**

> Decision: approve (increasing monitoring for user alice on db-01). The alert is supported by a high risk score of 80 and a pronounced user-specific fingerprint deviation (z=67.9338) on a file_access event, which the XAI explanation links to the recommended increase_monitoring step. While the signal is strong, it relies on a single evidence item (policy_evidence_count=1) without full file-level or session context, and Meta-AI notes an uncertainty of 0.2. Under the RAI policy, destructive automated actions are blocked and increase_monitoring is permitted without mandatory prior human approval. Increasing monitoring is proportionate because it gathers corroborating evidence with minimal operational disruption while keeping human review authoritative.

## 6. Decision Verification & Research Data Export (Checkpoints 8–9)

### Checkpoint 8 — Decision Recording Verification

| Verification | Result (`Pass` / `Fail`) | 
| ----- | ----- | 
| Same `alert_id` (`alert-0-137`) visible in dashboard | `[To be completed: Pass]` | 
| `human_decision` changed from `pending` | `[To be completed: Pass]` | 
| Pending-review count updated | `[To be completed: Pass]` | 
| Decision visible in `human.decisions` topic | `[To be completed: Pass]` | 
| Justification preserved completely | `[To be completed: Pass]` | 

### Checkpoint 9 — Research Data Export (`python export_research_data.py`)

| Field | Value (Complete after running export script) | 
| ----- | ----- | 
| Exported record count | `[To be completed from terminal output]` | 
| Export filename | `[To be completed: exports\morpheus_lite_<timestamp>.parquet]` | 
| Export timestamp | `[To be completed from filename / terminal output]` | 

## 7. Final Reflection Questions (Section 10)

1. **Which evidence most influenced your decision?**

   The extreme behavioral deviation for user `alice` (`user-specific fingerprint deviation z=67.9338`) combined with the high risk score (`80`) on a `file_access` event targeting `db-01`.

2. **Did your decision agree with the AI recommendation? Why or why not?**

   Yes, I selected `approve` to authorize `increase_monitoring`. The behavioral anomaly is significant enough to warrant closer observation, while heightened monitoring is proportionate and non-disruptive while additional context is gathered.

3. **Did the RAI policy meaningfully constrain the action?**

   Yes. The RAI policy explicitly blocked automated destructive actions (`Automated destructive actions are blocked`) and restricted the automated recommendation to a safe, reversible monitoring action (`increase_monitoring`).

4. **Did the Meta-AI review identify uncertainty or challenge the recommendation?**

   Meta-AI reported a low uncertainty score (`0.2`), but it approved the recommendation (`disposition: approve`) without raising any issues (`issues: []`) despite the presence of only one evidence item (`policy_evidence_count: 1`). This demonstrates that supervisory AI layers can still exhibit confirmation bias unless humans actively scrutinize the underlying evidence.

5. **What additional evidence would have changed your decision?**

   Corroborating evidence of unauthorized data exfiltration, anomalous source IP/location, or suspicious process execution on `db-01` would have shifted my decision to `escalate`. Conversely, confirmation that `alice` was performing an authorized maintenance or scheduled reporting task would have justified `reject` or `defer`.

6. **At what point in the pipeline should human authority be strongest?**

   Human authority should be strongest before any high-impact, irreversible, or operationally disruptive containment action (such as account lockout, host isolation, or blocking production database access), as well as whenever evidence is sparse or conflicting.

7. **What are the risks of automatically executing the recommended action?**

   Without governance guardrails and human oversight, automated execution can cause false-positive operational disruptions (locking out legitimate users or interrupting critical services), amplify single-signal errors, and erode accountability when an automated response is wrong.

## 8. Laboratory Completion Checklist

* \[x\] Environment activated & dependencies installed

* \[x\] All tests passed (`pytest`)

* \[x\] Redpanda and Redpanda Console started

* \[x\] Telemetry generator, detector, agent orchestrator, and dashboard started

* \[x\] Cases fetched from Kafka & `alert-0-137` selected

* \[x\] `alert_id` synchronized across the dashboard (`correlation_id`: `31dfcdf9-8e0f-4ba4-ab41-da193dc93dd5`)

* \[ \] Kafka topics traced in Redpanda Console (Checkpoint 7)

* \[x\] Detection evidence, XAI explanation, RAI decision, and Meta-AI review evaluated

* \[ \] Human decision recorded in dashboard & verified in `human.decisions` (Checkpoint 8)

* \[ \] Research data exported via `python export_research_data.py` (Checkpoint 9)

* \[x\] Reflection questions completed

* \[ \] Services shut down (`Ctrl+C` & `docker compose down`)