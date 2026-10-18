# Exhaustive Submission Portal Walkthrough

**Target Journal:** *The Computer Journal* (Oxford University Press / British Computer Society)  
**Section:** Section A: Computer Science Theory, Methods and Tools  
**Submission Portal:** ScholarOne Manuscripts  
**Portal URL:** [https://mc.manuscriptcentral.com/compj](https://mc.manuscriptcentral.com/compj)  
**Article Type:** Original Article / Regular Paper  

---

## Overview of the ScholarOne Submission Workflow

The ScholarOne submission process consists of six sequential steps. Below is the field-by-field walkthrough detailing exact labels, mandatory/optional status, prepared values, and explicit placeholders.

---

### Step 1: Type, Title, & Abstract

#### 1.1 Manuscript Type
- **Field Label:** `Manuscript Type`
- **Field Status:** Mandatory
- **Prepared Value:** Select **`Regular Paper`** (or `Original Article`).
- **Validation Note:** Do NOT select "Special Issue" unless invited by a Guest Editor.

#### 1.2 Section Selection
- **Field Label:** `Section`
- **Field Status:** Mandatory
- **Prepared Value:** Select **`Section A: Computer Science Theory, Methods and Tools`**.

#### 1.3 Title
- **Field Label:** `Title`
- **Field Status:** Mandatory
- **Prepared Value:**
  ```text
  Guarded Dual-Threshold Eviction for Online Removable Knapsack: Tight Consistency-Robustness Pareto Frontiers under Calibrated Advice and Revocation Penalties
  ```

#### 1.4 Running Head / Short Title
- **Field Label:** `Running Head` (Short Title)
- **Field Status:** Optional / Conditional (Max 50 characters)
- **Prepared Value:**
  ```text
  Guarded Dual-Threshold Eviction for Online Knapsack
  ```

#### 1.5 Abstract
- **Field Label:** `Abstract`
- **Field Status:** Mandatory (Word limit: max 200 words on ScholarOne portal)
- **Prepared Value (Exactly 198 Words):**
  ```text
  The online knapsack problem with revocable commitments (removability) is fundamental to cloud spot-instance scheduling, line-rate packet buffering, and dynamic auction design. While machine learning advice has emerged as a powerful paradigm to bypass classical worst-case competitive barriers, existing frameworks either assume irrevocable commitments (scaling with Theta(ln U)) or rely on error-free advice bits from omniscient oracles. In this paper, we formulate and resolve the learning-augmented online removable knapsack problem under continuous, untrusted clearing-density predictions and revocation penalties gamma in [0, 1). We prove an adversarial lower bound showing that any deterministic algorithm achieving consistency C in [1, phi) must satisfy robustness R >= phi / (1 - (phi - 1)(C - 1)), where phi = (1 + sqrt(5))/2 approx 1.618. We then introduce Guarded Dual-Threshold Eviction (GDTE), a deterministic algorithm maintaining an optimistic threshold for predicted-optimal items and a state-dependent conservative guard. GDTE achieves 1 + w_max/B consistency under accurate predictions, guarantees worst-case robustness R <= mu(gamma) = (1 + sqrt(5 + 4*gamma))/2 under adversarial corruption, and degrades smoothly as 1 + (mu(gamma) - 1)*eta. Extensive benchmarks across Uniform, Pareto, and Bimodal workloads confirm near-optimal competitive ratios (1.008 to 1.099) and sub-15 microsecond per-item servicing latency.
  ```

---

### Step 2: File Upload

#### 2.1 File Upload Table
Upload the following files in the designated order:

| File Order | File Name | File Designation in Portal | Status | Purpose |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `paper/main.pdf` | **Main Document** | Mandatory | Complete manuscript with embedded figures and references. |
| **2** | `submission/cover_letter.md` | **Cover Letter** | Mandatory (or paste in Step 5) | Formal editorial cover letter. |
| **3** | `figures/fig1_pareto_frontier.png` | **Figure** | Optional / High-Res | Figure 1 (Pareto Frontier). |
| **4** | `figures/fig2_error_degradation.png` | **Figure** | Optional / High-Res | Figure 2 (Error Degradation). |
| **5** | `figures/fig3_workload_comparison.png` | **Figure** | Optional / High-Res | Figure 3 (Workload Comparison). |
| **6** | `figures/fig4_revocation_penalty.png` | **Figure** | Optional / High-Res | Figure 4 (Revocation Penalty). |
| **7** | `figures/fig5_latency_cdf.png` | **Figure** | Optional / High-Res | Figure 5 (Latency Profile). |

---

### Step 3: Attributes (Keywords)

#### 3.1 Keywords Input
- **Field Label:** `Keywords`
- **Field Status:** Mandatory (Enter each keyword and click `Add`)
- **Prepared Values:**
  1. `Online Knapsack`
  2. `Algorithms with Predictions`
  3. `Learning-Augmented Algorithms`
  4. `Competitive Analysis`
  5. `Item Removability`
  6. `Revocation Penalties`
  7. `Cloud Resource Allocation`

#### 3.2 Subject Categories / CCS Classification
If the portal prompts for **Subject Categories**, **Disciplinary Areas**, or **ACM CCS Classification**:

- **ACM CCS (2012) Hierarchy (Primary):**
  - **Theory of computation $\to$ Design and analysis of algorithms $\to$ Online algorithms**
  - **Theory of computation $\to$ Design and analysis of algorithms $\to$ Competitive analysis**
  - **Theory of computation $\to$ Design and analysis of algorithms $\to$ Packing and covering problems**
  - **Theory of computation $\to$ Mathematical optimization $\to$ Discrete optimization**
  - **Computing methodologies $\to$ Machine learning $\to$ Machine learning approaches $\to$ Online learning settings**

- **ACM Computing Reviews (1998) Classification (Legacy Dropdown):**
  - `F.2.2 Nonnumerical Algorithms and Problems` (Computations on discrete structures, Complexity of higher-level problems)
  - `G.1.6 Optimization` (Integer programming, Constrained optimization)
  - `C.2.4 Distributed Systems` (Cloud resource allocation)

---

### Step 4: Authors & Institutions

#### 4.1 Author Verification
- **Field Label:** `Author 1`
  - **First / Given Name:** `Rajveersinh`
  - **Middle Name:** `Vishal`
  - **Last / Family Name:** `Pardeshi`
  - **Email:** `[AUTHOR INPUT REQUIRED: confirm primary contact email, e.g., rajveer28dec@gmail.com]`
  - **ORCID iD:** `[AUTHOR INPUT REQUIRED: authorize ORCID link or confirm https://orcid.org/0009-0004-7838-4064]`
  - **Institution / Affiliation:** `Independent Researcher`
  - **City / Country:** `[AUTHOR INPUT REQUIRED: specify home city, country/region]`
  - **Role:** Corresponding Author (check `Yes`).

---

### Step 5: Details & Comments

#### 5.1 Cover Letter Box
- **Field Label:** `Write Cover Letter` (or `Upload Cover Letter`)
- **Prepared Action:** Copy and paste the full plain-text letter from `submission/cover_letter.md` into the text box.

#### 5.2 Special Issue Confirmation
- **Field Label:** `Is this manuscript for a special issue?`
- **Prepared Value:** Select **`No`**.

#### 5.3 Publishing Model / Open Access
- **Field Label:** `Open Access / Publishing Model Choice`
- **Prepared Action:** Select **`Standard Subscription Publication Route`** (ensures **$0.00 / Zero APC**).
- **Validation Note:** Do NOT select "Open Access" unless the author wishes to pay an optional APC.

#### 5.4 Funding Information
- **Field Label:** `Funding / Grants`
- **Prepared Value:** Select **`No external funding received`** (or enter "None").

#### 5.5 Conflict of Interest Declaration
- **Field Label:** `Conflict of Interest`
- **Prepared Value:** Select/enter **`The author declares that they have no competing interests.`**

#### 5.6 Dual Submission Confirmation
- **Field Label:** `Confirmations`
- **Prepared Action:** Check all boxes affirming:
  1. *This manuscript is an original work that has not been published previously.*
  2. *The manuscript is not currently under consideration for publication elsewhere.*
  3. *All data and code are accurately reported.*

---

### Step 6: Review & Submit

#### 6.1 PDF Inspection and Approval
- **Portal Action:** ScholarOne compiles an inspection PDF proof.
- **Author Action Required:** Click `View HTML Proof` or `View PDF Proof`.
- **Mandatory Author Verification:** Inspect the generated proof to verify formatting, equations, figures, and author details.
- **FINAL SUBMISSION:** Once verified and approved, click **`Submit`**.
- **Agent Restriction:** The agent CANNOT and WILL NOT click the final submit button. The author must execute this step personally.
