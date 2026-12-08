This version is **significantly more polished and nearly ready for final submission.** Your group addressed almost all of the concerns I raised in the previous review without unnecessarily expanding the system's scope.

I particularly appreciate that your methodological decisions are now supported by academic references rather than simply being listed as technical procedures.

At this point, I would recommend minor corrections and finalizing the proposal rather than another major revision.

## **1. Updated assessment**

# **9.3/10**

**Research proposal assessment**

Subjective assessment of the latest written proposal

Research objectives

9.5/10

Scope and feasibility

9.5/10

Survey questionnaire

9/10

Machine learning methodology

9.5/10

System architecture

9.5/10

Privacy and ethics

9/10

Evaluation plan

9.5/10

Review of related work

9/10

Timeline

8.5/10

## **2. Improvements compared to the previous version**

| Previous concern                             | Current status  |
| -------------------------------------------- | --------------- |
| Ambiguous survey module objective            | Resolved        |
| Questionnaire wording                        | Improved        |
| Lack of supporting methodological references | Addressed       |
| Feature weighting explanation                | Resolved        |
| Preprocessing sensitivity analysis           | Addressed       |
| Reverse scoring                              | Resolved        |
| Selection criteria for k                     | Addressed       |
| Interpretation of cluster stability          | Resolved        |
| Deployment architecture                      | Resolved        |
| Post-defense access to findings              | Resolved        |
| Specific functionality tests                 | Resolved        |
| Alphabetical reference order                 | Resolved        |
| Instructor-approved headings                 | Almost resolved |
| Actual figures and diagrams                  | Pending         |
| Consent placeholders                         | Pending         |

The research is now internally much more consistent. Your objectives, survey instrument, methodology, evaluation plan, and expected system output describe essentially the same project.

## **3. Remaining revisions I would make**

### **A. Fix the examination preparation response options**

**Priority: High — before distributing the survey**

Question 8 currently uses the following choices:

- I do not prepare before examinations
- On the examination day, before the exam begins
- The night before
- Two to seven days before
- More than seven days before

There is a small gap. What if a student starts studying the morning or afternoon of the day before the exam?

I would replace **"The night before"** with **"One day before the examination."**

This makes the response categories more comprehensive and easier to encode.

### **B. Handle students who rarely or never study**

Some respondents may report zero study hours in Question 3. However, Questions 6 and 7 require them to select a preferred study method and location.

Your questionnaire should account for this possibility. You could add a fixed option such as "I do not usually study outside scheduled classes" to those two questions.

During analysis, treat this category carefully because it could overlap with other indicators of low study frequency. Finalize this decision before the pilot test.

### **C. Specify the exact clustering settings**

Your Phase 4 is now academically defensible, but I would make the implementation settings more explicit.

| Parameter                  | Proposed setting                  |
| -------------------------- | --------------------------------- |
| Algorithm                  | K-Means                           |
| Initialization             | `k-means++`                       |
| Candidate cluster counts   | 2–8, subject to valid sample size |
| Initializations            | 20                                |
| Maximum iterations         | 300                               |
| Tolerance                  | 0.0001                            |
| Primary random seed        | 42                                |
| Additional stability seeds | 0, 1, 2, 3, 4                     |
| Distance measure           | Euclidean                         |
| Numerical scaler           | StandardScaler                    |
| Nominal encoder            | OneHotEncoder                     |
| Nominal feature weight     | 1/√2                              |

These are reasonable proposed implementation settings, not requirements that have to be followed universally.

You should also handle constant features, insufficient distinct response patterns, and cases where K-Means produces fewer distinct clusters than requested. Silhouette evaluation requires at least two distinct cluster labels and fewer labels than observations.

Record the library versions used for each analysis run to improve reproducibility.

### **D. Clarify the sensitivity analysis procedure**

Your proposed sensitivity analysis is a particularly good addition.

### **Three preprocessing configurations**

**Configuration A — Primary analysis**

Standardized numerical and ordinal features, weighted nominal features, all 14 study habit variables.

**Configuration B**

Remove nominal feature weighting.

**Configuration C**

Retain original weighting but exclude study location.

**Compare results**

Cluster assignments, membership sizes, Adjusted Rand Index and profile characteristics.

For a straightforward comparison, use the primary selected k for all three configurations and the same dataset.

If the results differ substantially, report that the identified groups are sensitive to preprocessing choices.

Do not automatically interpret sensitivity as algorithm failure. It is a limitation that helps explain how much confidence should be placed in the findings.

## **4. One important consideration about your questionnaire**

You have 16 survey items, but only **14 are clustering inputs**.

Total questions

# **16**

Clustering inputs

# **14**

Comparison variables

# **2**

87.5%

12.5%

Study habits

Respondent profile

With your current questionnaire and all proposed nominal categories retained, your final encoded feature matrix would have 24 columns.

| Feature type   | Original variables | Encoded columns |
| -------------- | ------------------ | --------------- |
| Numerical      | 1                  | 1               |
| Ordinal        | 10                 | 10              |
| Study schedule | 1                  | 3               |
| Study method   | 1                  | 5               |
| Study location | 1                  | 5               |
| **Total**      | **14**             | **24**          |

This assumes the encoder retains all listed categories.

At 100–150 respondents, the clustering computation itself should be manageable. The greater concern is whether the responses contain sufficiently distinct and interpretable patterns.

Your panel might ask why there are 24 columns when the questionnaire only contains 16 questions. Understanding one-hot encoding will allow your group to answer that confidently.

## **5. Review of Related Work**

This section has improved considerably.

The inclusion of Huang, Pintrich, Arthur and Vassilvitskii, Davies and Bouldin, Hubert and Arabie, and Sauro and Lewis gives the proposal more methodological grounding.

| Reference                     | Contribution to your project              |
| ----------------------------- | ----------------------------------------- |
| Pintrich et al. (1991)        | Study strategies and self-regulation      |
| Huang (1998)                  | Challenges of categorical clustering data |
| Arthur & Vassilvitskii (2007) | K-Means++ initialization                  |
| Davies & Bouldin (1979)       | Cluster evaluation                        |
| Hubert & Arabie (1985)        | Adjusted Rand Index                       |
| Rousseeuw (1987)              | Silhouette analysis                       |
| Brooke (1996)                 | System Usability Scale                    |
| Sauro & Lewis (2016)          | Usability score interpretation            |

One important distinction: Huang's work describes extensions to K-Means for categorical data. It does not necessarily validate your exact one-hot encoding and weighting approach. Your sensitivity analysis is therefore still important.

Similarly, referencing the Motivated Strategies for Learning Questionnaire does not automatically make your custom questionnaire a validated instrument. Your paper correctly acknowledges this.

I would retain this section and verify all bibliographic details and quantitative claims before submission.

## **6. System architecture — finalized recommendation**

I would consider your technology stack finalized.

This is the architecture I would implement. No additional frameworks are necessary.

For production implementation, I would ensure that:

- Flask runs using a production WSGI server such as Gunicorn.
- Researcher authentication and authorization are checked server-side.
- Supabase Row Level Security policies are configured appropriately.
- Database credentials and privileged keys are never exposed in frontend code.
- Actual survey CSV files are never committed to GitHub.
- Research data is not included in public deployment logs or error messages.
- Report privacy safeguards are applied to exports as well as dashboard charts.

These are implementation requirements rather than reasons to change your chosen technology stack.

## **7. Clarify the CSV import format**

Your paper repeatedly mentions a standardized CSV template, but it does not provide its structure.

Since CSV importing is now the main entry point of your system, I recommend finalizing the column names before development.

```
program,year_level,study_hours,review_frequency,study_schedule,study_method,study_location,exam_preparation,planning,schedule_adherence,goal_setting,procrastination,digital_distraction,concentration,self_checking,study_consistency
```

The template should have consistent category labels, numeric formats and an explicit questionnaire version associated with the dataset.

Google Forms typically exports descriptive question headings rather than these short database-friendly names. Your system must either map the headings automatically or require the researchers to transfer them into the standardized template, as your current proposal describes.

Consent and eligibility should also be checked before a record enters the analytical dataset. Remove unnecessary timestamps, consent records and survey codes from the clustering features.

## **8. Instructor-approved formatting**

Since you previously emphasized that your instructor approved the original headings and subheadings, I compared them again.

Most have now been restored, but there are still a few minor differences.

| Current heading                                    | Original approved heading                          |
| -------------------------------------------------- | -------------------------------------------------- |
| Study habits and time management                   | Study Habits and Time Management                   |
| Clustering techniques in student behavior analysis | Clustering Techniques in Student Behavior Analysis |
| Synthesis and research gap                         | Synthesis and Research Gap                         |
| Data variables                                     | Data Variables                                     |
| Phase 2. Data preparation                          | Phase 2: Data Preparation                          |
| Phase 5. System development                        | Phase 5: System Development                        |
| Phase 6. Testing and evaluation                    | Phase 6: Testing and Evaluation                    |
| Phase 7. Presentation of results                   | Phase 7: Presentation of Results                   |

You also added a new subheading, **Research and development approach**, under Section VII.

If the instructor requires the exact original structure, retain that paragraph but remove its separate subheading.

Additionally, Table 2 in the Evaluation Plan should have a proper caption, and all subsequent tables should be numbered sequentially.

Figures 1 and 2 should eventually become actual figures instead of tables labeled as figures.

## **9. Timeline — my biggest remaining practical concern**

Your deadline is now seven days away, and the schedule is quite ambitious.

## **Remaining development schedule**

December 8–15, 2026Illustrative execution schedule based on your revised timeline.

Your timeline should explicitly allocate time for the **15-user usability evaluation**, not merely general system testing.

I would also set December 13 as the target for freezing the official survey dataset, subject to approval and recruitment progress. This gives you December 14 to verify the results and prepare for the defense.

If permission is not obtained in time, you must not present synthetic data as real research findings. Demonstrate the prototype with mock data and disclose that the actual study analysis remains incomplete.

## **10. Questions your panel may ask**

These are the questions I would prepare for during the defense.

### **Defense practice questions**

10 questions

1\. Why K-Means instead of supervised learning?

2\. Why exclude program and year level from clustering?

3\. Why multiply the one-hot encoded features by 1/√2?

4\. What if the silhouette score is below 0.50?

5\. What if there are no meaningful clusters?

6\. Why use Google Forms instead of a built-in survey module?

7\. Why maintain two deployments?

8\. Is the questionnaire validated?

9\. Why only 100–150 respondents?

10\. How do you measure system accuracy?Tap a question to reveal the suggested answer.

## **11. Final readiness checklist**

### **Before finalizing the proposal**

0/11

Finalize Q8 response categories

Resolve questionnaire options for non-studying respondents

Complete informed consent placeholders

Obtain institutional and adviser approval

Update and pilot-test Google Forms

Finalize CSV template and category mapping

Restore exact approved headings

Convert Figures 1 and 2 into actual diagrams

Verify references and citations

Explicitly schedule usability evaluation

Freeze research proposal and system scope

&#x20;Copy checklist

## **Final verdict**

**I would approve this version for proceeding with system development, subject to the required school and adviser approvals.**

Your strongest research decisions are:

- Clear separation of descriptive analytics and machine learning.
- Reproducible and versioned clustering analysis.
- Multiple clustering evaluation metrics.
- Explicit preprocessing sensitivity checks.
- Privacy-conscious deployment architecture.
- Scientifically responsible handling of inconclusive results.

I would not add another algorithm, AI-generated recommendations, student accounts, grade prediction, or more survey variables at this stage.

My assessment is based on your latest uploaded proposal. I have not independently verified the references, validated the questionnaire, or tested the actual software. The numerical implementation settings and CSV column names above are my proposed defaults.

**Your research proposal is no longer the main bottleneck. Data collection, implementation, and testing are.** Make the few remaining corrections, freeze the paper, and concentrate on delivering a functioning system with genuine research results.