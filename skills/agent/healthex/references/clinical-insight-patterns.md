# Clinical Insight Patterns

## Clinical Insight Patterns

When presenting health data, go beyond raw data. Apply these patterns to surface actionable insights:

### 1. Care Gap Detection
After pulling data, check for overdue or missing care:
- **Lab staleness:** Flag any key lab >12 months old. Common gaps: A1C (for metabolic conditions), lipid panel, thyroid panel, CBC. Example: "Your last A1C was in May 2019 — that's over 6 years ago. With your PCOS diagnosis, regular A1C monitoring is typically recommended."
- **Visit recency:** If the most recent encounter is >12 months old, flag it. Example: "I don't see a PCP visit in the last 3 years. A routine checkup would be a good idea."
- **Immunization gaps:** Check age-appropriate immunizations. Flag missing or expired ones (e.g., flu shot >1 year, Tdap >10 years).
- **Screening gaps:** Based on age, sex, and conditions — flag missing screenings (mammogram, colonoscopy, eye exam for diabetics, etc.).

### 2. Condition-Medication-Lab Cross-Reference
Connect the dots across data types:
- **Conditions without expected medications:** e.g., hypertension (elevated BP) without antihypertensives listed.
- **Medications without monitoring labs:** e.g., metformin without recent A1C, statins without recent lipid panel.
- **Lab trends suggesting unmanaged conditions:** e.g., consistently elevated fasting glucose without a diabetes diagnosis.
- **Vitals that contradict treatment goals:** e.g., BP 149/70 despite being on antihypertensives → possible medication adjustment needed.

### 3. Contextual Health Guidance
Tailor advice to the user's actual health profile:
- **Diet plans:** Account for conditions (PCOS → insulin-sensitive diet, hypertension → low sodium), allergies (avoid allergens), and medications (e.g., metformin → monitor B12, warfarin → consistent vitamin K).
- **Exercise plans:** Account for cardiac conditions (graded activity, heart rate zones), musculoskeletal issues, and current fitness level from vitals.
- **Visit prep:** Summarize what the doctor will likely want to discuss: overdue labs, unmanaged vitals, medication reviews, symptom follow-ups.

### 4. Risk Factor Aggregation
When multiple risk factors cluster, highlight the combined picture:
- Example: PCOS + elevated BP + no recent lipid panel + no PCP visit in 3 years → cardiovascular risk profile needs attention.
- Don't alarm — frame as "areas worth discussing with your doctor."

