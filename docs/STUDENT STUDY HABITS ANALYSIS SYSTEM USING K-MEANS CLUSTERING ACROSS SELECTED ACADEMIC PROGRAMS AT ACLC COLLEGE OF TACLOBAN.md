**STUDENT STUDY HABITS ANALYSIS SYSTEM USING K-MEANS CLUSTERING ACROSS SELECTED ACADEMIC PROGRAMS AT ACLC COLLEGE OF TACLOBAN**

# **I. Rationale and Background**

College students differ in the time, frequency, strategies and conditions of their study. Some follow regular schedules, while others study when time is available or when examinations approach. At ACLC College – Tacloban Campus, the proposed project addresses the lack of an organized local description of self-reported study habits among students in Information Technology (IT), Computer Science (CS) and Web Application Development (WAD). Such information may assist instructors and guidance personnel in planning academic support.

Theobald (2025) reported associations between study strategies and daily goal achievement. Fu et al. (2025) examined the relationship between time management and study engagement, while Liu et al. (2026) synthesized evidence on time management and learning outcomes. Buscano et al. (2026) applied clustering to student study-related behavior in the Philippines. These studies motivate the collection of information about study routines, planning, review, concentration and distractions.

The proposed system will collect anonymous survey responses, describe study habits, discover groups of respondents with similar reported behaviors through K-Means clustering, and compare the distribution of these groups across the selected programs. Academic program and year level will be used for descriptive comparisons rather than as clustering inputs. The system will not predict academic performance or assess individual ability.

# **II. Statement of the Problem and Objectives**

## **Statement of the Problem**

The selected programs lack a consolidated record of reported study routines and a systematic means of identifying and comparing recurring patterns. The project seeks to determine what patterns can be identified from survey responses, how these patterns are distributed across programs, and how a web-based system can present the findings reliably and usefully.

## **General Objective**

To develop a web-based Student Study Habits Analysis System using K-Means clustering to identify and describe patterns in self-reported study habits across IT, CS and WAD at ACLC College – Tacloban Campus.

## **Specific Objectives**

1\. Design an anonymous study habits questionnaire for external data collection and develop a response-management module for importing, validating and managing responses from standardized CSV files.

2\. Collect at least 100 complete eligible responses, with recruitment across all three programs and actual participation reported.

3\. Prepare behavioral features and apply K-Means using documented encoding, scaling, candidate cluster counts and reproducible settings.

4\. Describe cluster characteristics and compare their distribution across academic programs and, where sample sizes permit, year levels.

5\. Develop an aggregate dashboard with descriptive statistics, cluster profiles, model evaluation and downloadable summaries.

6\. Evaluate functionality, clustering quality and stability, and usability with at least 15 users.

# **III. Scope and Limitations**

The project covers voluntarily participating IT, CS and WAD students at ACLC College – Tacloban Campus during the first semester of AY 2026–2027, subject to institutional permission. The study collects responses through approved online or paper surveys. The prototype imports responses from CSV files and supports validation, descriptive analytics, K-Means analysis, program comparisons and aggregate reports. It excludes grades, intelligence measures, academic records, individual recommendations and students outside the selected programs.

Findings are exploratory and limited by self-report bias, voluntary recruitment, sample size, unequal program participation, missing responses and the assumptions of K-Means. Associations and group differences are descriptive; they do not establish causes or academic effectiveness. Small groups may be suppressed to protect confidentiality. If no meaningful clusters emerge, descriptive findings will still be presented.

# **IV. Significance of the Project**

Instructors and guidance personnel may use aggregate profiles to identify possible topics for academic support, such as planning, review routines and examination preparation. Students may benefit from support informed by reported campus patterns. Researchers may use the documented methods as a basis for future studies, subject to institutional data-sharing approval. The system is a decision-support tool, not an instrument for evaluating individual students.

# **V. Review of Related Work**

## **Study Habits and Time Management**

Theobald (2025) examined study time and strategies in relation to daily goal achievement. Fu et al. (2025) reported a positive relationship between time management and study engagement among college students. Liu et al. (2026) reported a positive association between time management and learning outcomes in a meta-analysis (*r* = .250). Pintrich et al. (1991) described a questionnaire for college students that covers study strategies, time management and self-regulation. These works support considering planning and study routines alongside time spent studying.

## **Clustering Techniques in Student Behavior Analysis**

Buscano et al. (2026) used K-Means to identify three behavioral groups among 415 Information Technology students at a higher education institution in the Philippines. Rizqiati and Fauka (2026) used K-Means, standardization and silhouette analysis to study student learning behavior. Huang (1998) described how clustering methods can account for differences between numerical and categorical data. In this project, the sensitivity checks will show how much the results depend on the way the survey answers are prepared for K-Means.

## **Synthesis and Research Gap**

The proposal addresses a campus-specific need for descriptive and comparative information on reported habits among IT, CS and WAD students. It combines a survey, reproducible clustering workflow and dashboard. The added behavioral items are proposed measures requiring adviser review and pilot testing; they are not presented as a validated psychological scale.

# **VI. Data Plan**

## **Data Source and Collection**

Following school approval, the researchers will obtain aggregate enrollment counts by program and year level and invite eligible students through approved channels. The researchers will collect responses through Google Forms and may use a paper version if approved. Both sources will use the same questionnaire. Researchers will transfer the responses to the standard CSV template for import into the system.

The questionnaire will be reviewed by the adviser and pilot-tested with a small approved group before official collection. Pilot responses will be excluded from the final dataset if the instrument changes. Each official response will use the same questionnaire version. For items 9–16, display all five response labels on each Google Forms item.

## **Data Size**

Recruitment will aim for proportional coverage where feasible, with at least 100 complete responses and a preferred target of 150 if time and participation allow. Actual counts, exclusions and recruitment limitations will be reported.

## **Data Variables**

Table 1\. Proposed survey fields and analytical roles.

| Field / item | Response format | Analytical role |
| :---- | :---- | :---- |
| Program; year level (1–2) | Selected program and enrolled year | Comparison only |
| Study hours (3) | 0–24 hours; average outside class | Continuous feature |
| Review frequency outside class (4) | Five ordered frequency options | Ordinal feature |
| Study schedule (5) | Fixed / flexible / none | Nominal feature |
| Study method; location (6–7) | Most frequent method or location, with a separate option for students who do not usually study outside class | Nominal features |
| Exam preparation (8) | Five ordered lead-time options | Ordinal feature |
| Planning; studying at intended times; goal setting (9–11) | Never to always (1–5) | Ordinal features |
| Procrastination; digital distraction (12–13) | Never to always (1–5) | Ordinal features |
| Concentration; self-checking; consistency (14–16) | Never to always (1–5) | Ordinal features |

## **Target Variable**

K-Means is an unsupervised method. It uses the 14 study-habit responses as inputs and produces group assignments for analysis. Program and year level are used for comparisons after grouping.

## **Known Data Problems**

Check required fields, allowed categories and numerical ranges. Accept study-hours values within 0–24 for validation. With the adviser, define which high values within that range will be flagged for manual review before official collection. Log and review missing, invalid and suspected duplicate records. Identical answers alone are insufficient evidence of duplication.

## **Privacy and Ethics**

Use anonymous single-use codes if approved, without linking codes to names. Collect responses without direct identifiers. Limit access to actual survey responses and analysis settings to authorized researchers. The public test dashboard will use mock data. Researchers will present aggregate results from the collected responses to the panel during the final defense, subject to institutional approval. After the defense, authorized instructors and guidance personnel may receive approved aggregate reports, subject to the same approval. Suppress small breakdowns (proposed threshold: fewer than five respondents) and complementary cells when needed.

Participation is voluntary. Obtain consent before submission, with school-required safeguards for minors. Respondents may stop before they submit. After an anonymous submission, removal may be difficult because the response cannot always be located. The adviser and school will approve data retention and deletion dates before collection.

## **Fallback Plan**

If the sample falls below target, recruitment may continue within the approved period. Report any shortfall. If the results do not support consistent and interpretable clusters, report the descriptive findings from the collected responses.

# **VII. Methodology**

The project uses an exploratory, cross-sectional survey and iterative system development. The survey instrument will be finalized before the production schema and analysis pipeline are fixed. Development may proceed concurrently with data collection using clearly separated synthetic test data.

## **Phase 1: Data Collection**

Confirm the questionnaire, eligibility, consent, recruitment and access requirements. Pilot-test the instrument and collect responses through an approved online or paper survey. Check consent and eligibility before transferring responses to the [standard CSV template](survey-import-template.csv). Match the Google Forms question headings to the 16 template columns, use the category labels in Appendix A, write study hours as a number with a decimal point if needed, and write the responses to items 9–16 as numbers from 1 to 5. Record the questionnaire version with the import. Keep timestamps, consent fields and survey codes out of the analytical CSV.

## **Phase 2: Data Preparation**

Validate required fields and ranges and check that category labels match the questionnaire. Before saving the dataset, show researchers the CSV row number and reason for each issue. Researchers can upload a corrected file or confirm exclusions and record their reasons. Save the accepted responses as a dataset version so each analysis run can use an exact copy. Retain program and year level for comparisons and report the number of valid responses per program.

## **Phase 3: Data Preprocessing**

Assign numbers to answers that follow a natural order. Score frequency answers from 1 for the least frequent choice to 5 for the most frequent. Keep original survey answers in the database. If an analysis summary uses higher scores to represent more positive habits, reverse the scores for procrastination and distraction for every response (reversed score = 6 minus original score). Applying the reversal consistently preserves the distances between responses (Euclidean distance). Use the original response labels in cluster descriptions.

Put study hours and ordered scores on a common scale (`StandardScaler`). For answers with no natural order, give every listed answer its own yes-or-no column (`OneHotEncoder` with all categories kept). Give a difference between two answer choices a distance of 1 within each of these questions (multiply each one-hot column by 1/√2). With all listed answers kept, the three unordered questions expand to 15 columns, for 26 columns across the 14 study-habit inputs before constant columns are removed from clustering. Keep those columns available for descriptive summaries. Treat “I do not usually study outside scheduled classes” as a valid answer for study method and location. Report that these two answers can reinforce other signs of low study frequency and that the scoring treats steps between ordered answers as equal.

For the sensitivity checks, use the same dataset, selected number of groups and primary random seed. Compare the primary analysis with two alternatives. The first keeps all 14 inputs and uses unweighted yes-or-no columns. The second keeps the original weights and leaves out study location. Compare group assignments (adjusted Rand index), sizes and descriptions with the primary result. Report substantial changes as sensitivity to how the answers were prepared. If a comparison cannot produce the selected number of groups, record that outcome.

## **Phase 4: Clustering Process**

Use scikit-learn to test 2 to 8 groups, with the upper limit set by the number of distinct prepared responses and one fewer than the number of valid responses. For each group count, try 20 sets of starting centers (K-Means++ initialization), with 300 maximum iterations, a tolerance of 0.0001, and 42 as the primary random seed. Use Euclidean distance. Arthur and Vassilvitskii (2007) introduced this approach to selecting starting centers. If too few distinct responses remain or a run returns fewer groups than requested, record the reason that result cannot be used for selection. Calculate silhouette only when the run has at least two distinct groups and fewer groups than valid responses.

Compare how closely responses group together (inertia, shown in an elbow plot), how compact and separate the groups are (silhouette score and Davies–Bouldin index), how many students are in each group, and how easily the groups can be explained. Rousseeuw (1987) described the silhouette, and Davies and Bouldin (1979) proposed their index as a clustering measure. Repeat selected runs with five additional random seeds (0, 1, 2, 3 and 4). Compare each run’s assignments with the primary run (adjusted Rand index). Hubert and Arabie (1985) described the adjustment for agreement expected by chance. This check measures the effect of changing the starting centers on the same responses. It takes a different sample to assess whether similar groups appear among other students.

When the scores favor different group counts, review them alongside stability, group sizes and whether the profiles can be explained in terms of study habits. If two solutions perform similarly and are similarly easy to explain, prefer the one with fewer groups. Record why the selected group count was chosen or why none was suitable. If the results do not support groups that are both consistent and easy to explain, report that finding and present the descriptive results.

Describe each group using the average and median study time in hours, how often students chose each ordered answer, and the percentages or most common answers for questions with unordered choices. Give the groups neutral, descriptive names after reviewing their study habits. Use the same groups to compare academic programs. For each program, report the percentage of respondents in each group and the total number of valid responses used to calculate those percentages.

## **Phase 5: System Development**

The prototype will use one Python Flask application hosted on Render and served by Gunicorn. Flask will serve pages built with Jinja templates, CSS, JavaScript and Chart.js and run the analysis with pandas and scikit-learn. Supabase PostgreSQL will store the data, and Supabase Auth will handle researcher sign-in. Both deployments will use one GitHub repository and separate deployment settings and database credentials. Keep database credentials and privileged keys on the server. Check researcher permissions in Flask and restrict access to research tables with database permissions and row-level policies where those tables are exposed through Supabase. Store study CSV files outside the code repository and keep survey responses out of public logs and error messages. Apply the same small-group safeguards to dashboard charts and exports.

The test and restricted research deployments will run the same application with separate Supabase projects. Researchers will use mock data to develop and test the system, including the public test dashboard. Once the school approves the storage and processing arrangements and the collected responses are ready, researchers will import the study CSV into the restricted deployment using the same template and review process. For the final defense, researchers will use that deployment to present the analysis and aggregate reports based on the collected responses.

Figure 1\. Proposed processing and presentation workflow.

```mermaid
flowchart TD
    Import["Import survey CSV"] --> Review["Validate rows and document exclusions"]
    Review --> Dataset["Save dataset version"]
    Dataset --> Describe["Generate descriptive statistics"]
    Dataset --> Fit["Prepare inputs and evaluate K-Means"]
    Fit --> Decision{"Are the groups stable and interpretable?"}
    Decision -->|Yes| Profiles["Summarize groups and compare programs"]
    Decision -->|Inconclusive| Limit["Record why no grouping was selected"]
    Describe --> Approval["Review and approve aggregate report"]
    Profiles --> Approval
    Limit --> Approval
    Approval --> Publish["Display approved dashboard and exports"]
```

## **Phase 6: Testing and Evaluation**

Test CSV validation, exclusion review, storage, researcher permissions, preprocessing, reproducibility and dashboard calculations using mock data. Verify the shared CSV template and public access to the test dashboard. Conduct usability testing with researchers and test dashboard viewers. Correct defects and rerun relevant tests.

## **Phase 7: Presentation of Results**

At the final defense, use the collected survey responses to present the achieved sample, descriptive statistics, evaluation metrics, cluster profiles if supported, program comparisons and limitations. Present and export results at the aggregate level.

# **VIII. Evaluation Plan**

Evaluation will cover functionality, clustering quality and usability. The criteria in Table 2 are project targets and procedures, not claims of completed testing.

Table 2\. Evaluation criteria and procedures.

| Area | Procedure / criterion |
| :---- | :---- |
| Functionality | Test valid and invalid CSV imports, review of flagged rows, permissions, analysis runs, report approval and exports. Critical tests should pass before deployment. |
| Data integrity | Reconcile database totals, exclusions, cluster membership counts, percentages and report values against the frozen dataset. |
| Clustering | Report elbow plot, silhouette scores, Davies–Bouldin index, cluster sizes and stability across seeds. A silhouette score of 0.50 is an aspirational target, not accuracy or a universal pass mark. |
| Usability | At least 15 users complete tasks appropriate to their roles before answering the 10-item System Usability Scale (SUS). Report the mean score out of 100 and feedback by role where feasible. Compare the mean with the proposed benchmark of 68. |
| Privacy and access | Verify public access to approved test reports, restricted access to study responses, researcher permissions for changes, and small-cell suppression. |

Brooke (1996) introduced the System Usability Scale. Subtract 1 from responses to odd-numbered items and subtract responses to even-numbered items from 5. Add the adjusted scores and multiply by 2.5. Sauro and Lewis (2016) reported an average of 68 across combined studies. Use that value as a comparison point for the SUS scale score. Researchers will try tasks such as reviewing an import and approving an aggregate report. Dashboard viewers will try tasks such as finding a program comparison and downloading a report. Obtain the standard instrument and approval for usability testing before use.

Table 3\. Functional tests and expected outcomes.

| Test | Expected outcome |
| :---- | :---- |
| Import a valid CSV | The accepted responses can be saved as a dataset version. |
| Import a CSV with a required column missing | The system rejects the import and identifies the missing column. |
| Import an out-of-range study-hours value or an unknown academic program | The system flags each affected row and explains the issue. |
| Import repeated answer patterns | Identical responses remain available for review. |
| Repeat a run with the same dataset and settings | The assignments and evaluation results can be reproduced. |
| Attempt a CSV import without researcher access | The system denies access. |
| Filter by academic program | The original group assignments are used and the selected program denominator is shown. |
| View a breakdown with fewer than five respondents | The small breakdown and any complementary cells needed to protect it are suppressed. |
| Review an inconclusive clustering result | Descriptive statistics remain available. |
| Complete a run while an earlier report is approved | The dashboard keeps showing the approved report until the new one is approved. |
| Export the approved report | Values match what the dashboard displays. |
| View the public test deployment | The displayed reports use mock data. Requests for study records are denied. |

# **IX. Expected Output**

The expected output is a web prototype that imports anonymous survey responses, runs reproducible study habit analyses and shows aggregate comparisons across academic programs. The system will provide the following modules.

Table 4\. Prototype modules and functionality.

| Module | Core functionality |
| :---- | :---- |
| Response management | CSV import, review of flagged rows, exclusion log, dataset versioning |
| Clustering engine | Preprocessing, candidate k evaluation, analysis history |
| Analytics dashboard | Overview, habit distributions, cluster profiles, program comparisons, model metrics |
| Reports | Researcher approval, aggregate CSV export and printable report |
| Researcher access | Sign-in and permissions for imports, analyses and report approval |

The dashboard will display respondent counts, program distributions, study-hours summaries, habit frequency distributions, cluster composition and evaluation charts. Program filters will preserve the overall clustering solution and show denominators. If clustering is inconclusive, descriptive analytics remain available and the dashboard will clearly state that no defensible solution was selected.

Figure 2\. Proposed dashboard layout.

```mermaid
flowchart TB
    Header["Study Habits Dashboard · Approved report · Dataset version"]
    Filters["Program filter · Valid response count · Export report"]
    Header --> Filters
    Filters --> Overview["Overview<br/>Program and year counts<br/>Study hours and habit frequencies"]
    Filters --> Groups["Group profiles<br/>Group sizes and study habits<br/>Percentages within each program"]
    Filters --> Evaluation["Clustering evaluation<br/>Elbow plot and silhouette<br/>Stability and limitations"]
```

The database will contain imported responses, academic program information, researcher profiles, analysis runs and aggregate reports. Each analysis run will record its dataset and questionnaire versions, settings, library versions and evaluation results. Each dashboard will show its latest approved report. The test dashboard will show results from mock data, and the researchers will use the restricted dashboard to present results from the collected survey responses at the final defense.

# **X. Timeline**

The final defense is scheduled for December 15, 2026. The team will use December 14 for the final readiness check and rehearsal. System development and testing will use mock data and can proceed while the team seeks school approval and collects survey responses.

Table 5\. Development and defense schedule.

| Period | Activities | Expected output |
| :---- | :---- | :---- |
| Dec. 8 | Confirm approval status, finalize the questionnaire and CSV template, and start prototype development | Survey and import materials ready for pilot testing |
| Dec. 9–11 | Pilot and distribute the approved survey. Build and test CSV import, validation, analysis and the dashboard with mock data. | Working import-to-report prototype and survey collection underway, subject to approval |
| Dec. 12–13 | Deploy and test the full workflow. Run the 15-user task-based usability evaluation with mock data. Aim to freeze the official survey dataset on Dec. 13, subject to approval and recruitment progress. | Test and usability records, plus a versioned study dataset if collection is ready |
| Dec. 14 | Review the study analysis, verify access and the approved report, and rehearse the defense. | Verified presentation and aggregate study report |
| Dec. 15 | Present the prototype and findings from the collected responses at the final defense. | Final defense presentation |

If approval or collection delays prevent analysis of the collected responses, researchers will disclose that the study analysis is incomplete. Any prototype walkthrough in that circumstance will use clearly labeled mock data.

# **XI. References**

Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. In *Proceedings of the eighteenth annual ACM-SIAM symposium on discrete algorithms* (pp. 1027–1035). Society for Industrial and Applied Mathematics. [Author's copy](https://theory.stanford.edu/~sergei/papers/kMeansPP-soda.pdf)

Brooke, J. (1996). SUS: A quick and dirty usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis. [Public chapter copy](https://hci-studies.org/methods-and-measures/downloads/SUS_Brooke1996.pdf)

Buscano, R. A. P., Donato, J. D. A., Duran, T. J. G., Hernandez, A. A., Lalata, J. A. P., & Rivera, V. S. (2026). Clustering analysis of digital distraction as a study aid: The case of higher education institution in National Capital Region, Philippines. *2026 17th International Conference on E-Education, E-Business, E-Management and E-Learning (IC4e)*, 253–258. <https://doi.org/10.1109/IC4e69618.2026.11631520>

Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE Transactions on Pattern Analysis and Machine Intelligence, PAMI-1*(2), 224–227. [https://doi.org/10.1109/TPAMI.1979.4766909](https://doi.org/10.1109/TPAMI.1979.4766909)

Fu, Y., Wang, Q., Wang, X., Zhong, H., Chen, J., Fei, H., Yao, Y., Xiao, Y., Li, W., & Li, N. (2025). Unlocking academic success: The impact of time management on college students' study engagement. *BMC Psychology, 13*, Article 323. <https://doi.org/10.1186/s40359-025-02619-x>

Huang, Z. (1998). Extensions to the k-means algorithm for clustering large data sets with categorical values. *Data Mining and Knowledge Discovery, 2*(3), 283–304. [https://doi.org/10.1023/A:1009769707641](https://doi.org/10.1023/A:1009769707641)

Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*, 193–218. [https://doi.org/10.1007/BF01908075](https://doi.org/10.1007/BF01908075)

Liu, B., Ma, P., & Jia, F. (2026). Systematic review and meta-analysis of the impact of time management on college students' learning outcomes. *Frontiers in Psychology, 17*, Article 1700298. <https://doi.org/10.3389/fpsyg.2026.1700298>

Pintrich, P. R., Smith, D. A. F., Garcia, T., & McKeachie, W. J. (1991). *A manual for the use of the Motivated Strategies for Learning Questionnaire (MSLQ)* (Report No. NCRIPTAL-91-B-004). National Center for Research to Improve Postsecondary Teaching and Learning. [ERIC record](https://eric.ed.gov/?id=ED338122)

Rizqiati, F., & Fauka, A. (2026). Identifying student learning behavior patterns using K-Means clustering: A case study at STMIK Mardira Indonesia. *Jurnal Computech & Bisnis, 20*(1), 21–28. <https://doi.org/10.56447/jcb.v20i1.02>

Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65. <https://doi.org/10.1016/0377-0427(87)90125-7>

Sauro, J., & Lewis, J. R. (2016). *Quantifying the user experience: Practical statistics for user research* (2nd ed.). Morgan Kaufmann. [Publisher's edition](https://www.sciencedirect.com/book/monograph/9780128023082/quantifying-the-user-experience)

Theobald, M. (2025). Study longer or study effectively? Better study strategies can compensate for less study time and predict goal achievement and lower negative affect. *British Journal of Educational Psychology, 95*(2), 405–420. <https://doi.org/10.1111/bjep.12725>

**Appendix A. Draft Survey Questionnaire**

Instructions: Answer based on your usual study habits during the past four weeks, unless another period is specified. Select one option per question. Do not include your name or identifying details. Participation is voluntary.

## **Part A. Respondent information**

1\. Academic program:  IT / CS / WAD

2\. Current year level:  1st / 2nd / 3rd / 4th / Other enrolled year (as applicable)

## **Part B. Study routines**

3\. During the past seven days, how many hours per day on average did you study outside scheduled classes? \_\_\_\_ hours (0–24; decimals allowed).

4\. In a typical school week, how often do you review lessons outside scheduled classes? Never / Less than weekly / Once a week / Several days a week / Daily or almost daily.

5\. Which best describes your study schedule? Fixed regular schedule / Flexible schedule planned around availability / No regular or planned schedule.

6\. Which study method do you use most frequently outside scheduled classes? Reading notes or textbooks / Watching instructional videos / Practice exercises or coding / Group study / Other / I do not usually study outside scheduled classes.

7\. Where do you study most frequently outside scheduled classes? Home / Dormitory or boarding house / Library / Other campus space / Other / I do not usually study outside scheduled classes.

8\. When do you usually begin preparing for examinations? I do not prepare before examinations / On the examination day, before the exam begins / One day before the examination / Two to seven days before / More than seven days before.

## **Part C. Study behaviors**

For items 9–16, select one frequency: 1 \= Never; 2 \= Rarely; 3 \= Sometimes; 4 \= Often; 5 \= Always.

| Statement | 1 (Never) | 2 (Rarely) | 3 (Sometimes) | 4 (Often) | 5 (Always) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 9\. I plan my study tasks in advance. | □ | □ | □ | □ | □ |
| 10\. I study at the times I intend to study. | □ | □ | □ | □ | □ |
| 11\. I set specific goals before studying. | □ | □ | □ | □ | □ |
| 12\. I postpone studying until deadlines are near. | □ | □ | □ | □ | □ |
| 13\. I get distracted by non-study-related digital activities while studying. | □ | □ | □ | □ | □ |
| 14\. I maintain concentration during study sessions. | □ | □ | □ | □ | □ |
| 15\. I test my understanding of lessons after studying. | □ | □ | □ | □ | □ |
| 16\. I study consistently throughout the school week. | □ | □ | □ | □ | □ |

# **Appendix B. Informed Consent Statement**

You are invited to participate in the study “Student Study Habits Analysis System Using K-Means Clustering Across Selected Academic Programs at ACLC College of Tacloban.” The study seeks to describe reported study habits and identify group-level patterns. The questionnaire contains 16 items and takes approximately 5–10 minutes (to be confirmed during pilot testing).

Participation is voluntary. You may decline or stop before submission without penalty. No name, student number or direct identifier will be requested. Because submissions are anonymous, it may not be possible to locate and withdraw an individual response after submission. Responses will be used only for the approved research purpose and accessible in raw form only to authorized researchers. Aggregate results will be shared with authorized school personnel. Data will be retained and deleted according to the school-approved schedule: \[insert retention period and deletion date\].

If you are under 18, the school-approved consent and assent process must be completed before participation. Questions or concerns may be directed to \[researcher/adviser name and contact details\].

Consent:  □ I have read the information above and voluntarily agree to participate.  □ I do not agree (do not proceed).

# **Appendix C. Letter of Request to the School Administration**

\[Name of School Administrator or Dean\]  
 \[Position\], ACLC College – Tacloban Campus  
 \[Date\]

Dear \[Title and Surname\]:

The undersigned students respectfully request permission to conduct a survey for the proposed project entitled “Student Study Habits Analysis System Using K-Means Clustering Across Selected Academic Programs at ACLC College of Tacloban.” The survey will invite eligible students from IT, CS and WAD during the first semester of AY 2026–2027, within the approved collection period. The final defense is scheduled for December 15, 2026.

The proposed questionnaire contains 16 items covering program, year level and study habits. Participation will be voluntary, direct identifiers will not be collected, and results will be reported in aggregate. We request guidance on recruitment, pilot testing, consent for minors, data retention and approved distribution channels. We will comply with school requirements and provide a summary of findings upon completion.

Thank you for your consideration.

Respectfully yours,  
 \[Names of Researchers / Group Members\]
