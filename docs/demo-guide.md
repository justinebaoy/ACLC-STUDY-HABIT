# Student Study Habits Analysis System 

**ACLC College of Tacloban · IT, CS, and WAD**

> **Main takeaway.** We built a web system that turns survey responses into an approved, downloadable report. The current report summarizes 139 valid responses. K-means found a repeatable two-group candidate with weak separation, and the approved report records an inconclusive grouping.

## Understand the project

### What problem are we solving?

The project addresses the need for an organized view of self-reported study habits across Information Technology (IT), Computer Science (CS), and Web Application Development (WAD) at ACLC College of Tacloban. The team wanted to describe how respondents study, see whether recurring behavior patterns form meaningful groups, and give instructors and guidance staff aggregate results they can use to identify topics for academic support.

The questionnaire is collected outside the application. It asks for program, year level, and reported study behavior, including hours outside scheduled classes, review frequency, study schedule, study method, study location, exam preparation, planning, schedule adherence, goal setting, procrastination, digital distraction, concentration, self-checking, and consistency. The project covers survey responses from participating students in the selected programs. Its findings are descriptive and exploratory.

### How does the system work?

A researcher prepares the survey CSV in the required format, reviews validation issues, and saves an accepted dataset. The system computes descriptive statistics and evaluates candidate groupings. A researcher reviews the evidence and approves an aggregate report. Viewers can then filter and export the approved findings.

~~~mermaid
flowchart TD
    Survey["Survey collected outside the app"] --> Import["Standardize CSV and review validation"]
    Import --> Dataset["Save a versioned dataset"]
    Dataset --> Stats["Summarize responses and study hours"]
    Dataset --> Prep["Encode and scale study-habit inputs"]
    Prep --> Cluster["Fit and compare K-means candidates"]
    Cluster --> Review{"Does the evidence support clear groups?"}
    Review -->|Yes| Selected["Record selected groups"]
    Review -->|Inconclusive| NoGroups["Record inconclusive clustering"]
    Selected --> Approve["Researcher approves the report"]
    NoGroups --> Approve
    Stats --> Approve
    Approve --> Dashboard["View, filter and export aggregate findings"]
~~~

The Flask application serves the website and runs the analysis in Python with scikit-learn. Supabase Auth handles researcher sign-in, and PostgreSQL stores dataset versions, runs, and approved reports. Chart.js renders charts in the browser. The demo website is hosted on Render.

### What does the machine learning do?

**K-means is unsupervised clustering.** Each accepted response is represented as a point whose coordinates come from that respondent’s study habits. For a chosen number of groups, called `k`, K-means assigns each point to the nearest center, moves each center to the mean of its assigned points, and repeats. For example, imagine four points on a line at 1, 2, 5, and 6. With two groups, one possible result has centers at 1.5 and 5.5. The actual app compares responses across many prepared inputs at once. [scikit-learn clustering guide](https://scikit-learn.org/stable/modules/clustering.html#k-means)

| Questionnaire data | How the app uses it |
| --- | --- |
| Study hours, review frequency, exam-preparation timing, and eight habit-frequency items | The two ordered categories are mapped to ordered numbers. These fields and the numeric items are standardized so differences in units or spread have less influence on distance. |
| Study schedule, method, and location | The app creates a separate yes-or-no column for each category. In the main run, it multiplies these columns by `1/√2` so switching categories within one field contributes one unit of squared distance. |
| Program and year level | These are descriptive fields. The dashboard uses program to filter summaries. The clustering uses the 14 behavior inputs above, so students from different programs can belong to the same candidate group. |

Columns that are constant after preparation are removed. The app tries two through eight groups when enough valid and distinct prepared responses are available. Each fit uses Euclidean distance and K-means++ with 20 initializations and a fixed primary seed. Five alternate seeds check how sensitive the assignments are to initialization. Two additional checks use unweighted category columns or leave out study location.

| What to point at in **Candidate profiles** | How to explain it |
| --- | --- |
| **Inertia** | Total squared distance from responses to their assigned centers. Lower means a tighter fit, and adding groups can lower it even when the extra groups add little meaning. |
| **Silhouette** | Compares how close responses are to their own group versus the next closest group. Higher suggests clearer separation. A score near zero suggests overlap or weak separation. |
| **Davies–Bouldin** | Compares within-group scatter with separation between groups. Lower is better on this measure. |
| **Mean stability (ARI)** | Average agreement between the primary grouping and groupings from alternate starting seeds on the same responses. One means identical assignments up to group labels. |
| **Group sizes and sensitivity checks** | Look for very small groups, review whether profiles are interpretable, and check whether assignments change under the two alternative preparation choices. |

These measures answer different questions. Separation, stability, size, and interpretability all inform the decision. [scikit-learn clustering evaluation guide](https://scikit-learn.org/stable/modules/clustering.html#clustering-performance-evaluation) · [Adjusted Rand index reference](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html)

## Know the results

These figures come from the live aggregate report approved **December 10, 2026**, for questionnaire **v1**. If a newer report is published before your demo, use the figures on screen.

| Report scope | Valid responses | Share of the 139 overall | Mean hours/day | Median hours/day |
| --- | ---: | ---: | ---: | ---: |
| All programs | **139** | 100% | **2.90** | **2.80** |
| IT | 54 | 38.8% | 3.20 | 2.90 |
| CS | 45 | 32.4% | 2.68 | 2.60 |
| WAD | 40 | 28.8% | 2.75 | 2.75 |

The hours measure refers to **self-reported time studying outside scheduled classes per day**, averaged by each respondent over the previous seven days. The mean averages those reports. The median gives the middle reported value. IT had the highest mean in this sample. That observation is descriptive and says nothing about academic performance or statistical significance. [Live approved findings](https://aclc-study-habit.onrender.com/)

### How to interpret the clustering

| Candidate groups | Silhouette ↑ | Davies–Bouldin ↓ | Mean stability (ARI) ↑ |
| ---: | ---: | ---: | ---: |
| **2** | **0.222** | **1.583** | **1.000** |
| 3 | 0.155 | 1.993 | 0.966 |
| 4 | 0.161 | 1.908 | 0.908 |
| 5 | 0.128 | 2.083 | 0.737 |
| 6 | 0.114 | 2.109 | 0.655 |
| 7 | 0.117 | 1.962 | 0.577 |
| 8 | 0.104 | 2.078 | 0.568 |

The **two-group candidate** had the highest silhouette and mean seed stability and the lowest Davies–Bouldin score of the tested candidates. In the researcher preview it split the 139 responses into **72 and 67**. Its silhouette of about **0.22** still suggests weak separation. The repeated starts found the same assignments on this dataset, which answers a different question from how clearly the responses separate. Adding groups reduced inertia, while separation and stability scores remained below the two-group candidate. The approved outcome was **inconclusive**, so use the descriptive results as the finding and discuss the two-group split as an example from the review. The table uses export precision. The researcher screen rounds most of these scores to two decimals. [Live approved findings](https://aclc-study-habit.onrender.com/)

## Present the project

### Before going live

- Open [Approved findings](https://aclc-study-habit.onrender.com/) and [Researcher sign-in](https://aclc-study-habit.onrender.com/login) in separate tabs so the hosted service has time to start. Sign in before sharing your screen with `justine@gmail.com` and the team’s test password.
- In **Recent analysis runs**, open the completed run marked **Approved**. Keep it ready in a tab. Confirm the dashboard still shows the same approval date and scope as the figures in this guide.
- Present from the existing run and report. Use the synthetic screenshots to explain what happens when an import or approval is new. Live **Review import**, **Save dataset**, **Run analysis**, and **Approve report** create or change project records.
- Keep the guide and screenshots open as a backup. The [local rehearsal](#rehearse-locally) shows the sequence if the site or sign-in is unavailable.

### 1. Introduce the problem and show the dashboard · 1 minute

**Show.** Open **Approved findings** with **All programs** selected. Point to the response count, mean, and median. Scroll down to show one chart under **Study-habit distributions** and its table.

**Say.**

> “Good day. Our project is the Student Study Habits Analysis System for IT, CS, and WAD at ACLC College of Tacloban. We wanted to organize how participating students report studying and find out whether there are recurring patterns. This dashboard shows the latest approved report. It summarizes 139 valid responses. Respondents reported an average of 2.90 study hours per day outside scheduled classes, with a median of 2.80 hours.”

![Live dashboard showing all programs, overall study hours, and the clustering outcome](demo-screenshots/01-dashboard.png)

### 2. Show the researcher workflow and CSV review · 1½ minutes

**Show.** Switch to **Researcher workspace**. If needed, open **Researcher sign-in**, enter the team test account, and select **Sign in**. Point to **Questionnaire version**, **CSV file**, and **Review import**. Open the synthetic **Review survey import** screenshot and show the three counts, the issue reasons, and **Confirm this version**.

**Say.**

> “The survey is collected outside the system. We prepare the responses as a standard CSV, enter the questionnaire version, and review the file. This practice example has six responses. Four were accepted and two were excluded, one for out-of-range study hours and one for an unknown program. Before saving, a researcher can correct the source file or acknowledge the exclusions and record the reason. The accepted responses are then saved as a versioned dataset.”

**If asked to show the actual upload.** Use the local rehearsal or an authorized environment with an approved file. The submission archive’s `survey.csv` uses the raw export’s headers. A live import requires the standardized [CSV template](survey-import-template.csv). The file must be UTF-8 and can contain up to 5,000 responses and be up to 1 MiB.

<details>
<summary>Sign-in and upload form screenshots</summary>

![Live researcher sign-in with empty email and password fields](demo-screenshots/02-sign-in.png)

![Synthetic researcher workspace with the upload form and questionnaire version field](demo-screenshots/04-imports.png)

</details>

![Synthetic import review showing six submitted responses, four accepted records, and two exclusions](demo-screenshots/05-import-review.png)

### 3. Show the saved dataset and explain K-means · 2 minutes

**Show.** In the workspace, point to the 139-response row under **Saved datasets** and the **Run analysis** button. Open an existing completed run with **Open run**. Show **Findings before grouping**, then scroll to **Candidate profiles**.

**Say.**

> “A run starts with a saved dataset. First, we summarize the responses. Then we turn the study-habit answers into numbers the model can compare. We standardize numeric and ordered answers and represent categories such as study location as separate yes-or-no columns. Program and year level stay available for description. K-means groups responses by similar habits without predefined labels. It assigns each response to the closest group center, recalculates the centers, and repeats. Here we compared two through eight groups.”

![Live researcher workspace showing the saved dataset and completed runs](demo-screenshots/06-workspace.png)

<details>
<summary>Analysis overview screenshot</summary>

![Live approved analysis review showing its descriptive statistics](demo-screenshots/07-analysis-review.png)

</details>

### 4. Explain the outcome and approval · 2 minutes

**Show.** In **Candidate profiles**, select **k = 2**. Point to the silhouette, mean stability, and group sizes. Scroll to **Sensitivity checks** if asked. Open the synthetic approval screenshot and point to **Report inconclusive clustering** and **Rationale**. Return to **Approved findings** and point to **No clear study-habit groups were found**.

**Say.**

> “The two-group candidate split the responses into 72 and 67. It had a mean stability score of 1.00 across the starting seeds we tested, so those starts produced the same assignments. Its silhouette was only about 0.22, which suggests weak separation. The approved decision was inconclusive. We can still present the study hours and habit distributions, while leaving the proposed groups unpublished.”

**If asked what approval does.** A researcher records a decision and rationale on a completed draft. Approving it publishes that snapshot on the dashboard. Until a new approval succeeds, viewers see the existing report.

![Live candidate table with the two-group candidate selected for preview](demo-screenshots/08-candidate-profile.png)

<details>
<summary>Synthetic draft approval screenshot</summary>

![Synthetic report approval with decision choices, rationale, and the approval button](demo-screenshots/10-approve-report.png)

</details>

### 5. Filter, export, and close · 1½ minutes

**Show.** Set **Program** to **IT**, then select **Apply**. Point to the new scope, 54 responses, and the mean of 3.20 hours. Select **Export aggregate CSV**. If you open the file, point to the program, count, percentage, and value columns. Return to **All programs** afterward.

**Say.**

> “This filter changes which program we summarize. Here, the IT view shows 54 valid responses and an average of 3.20 study hours per day. The filter uses the existing report, so the overall clustering evaluation stays the same. The CSV lets us share aggregate findings for the chosen scope. Our result helps describe reported study habits at the campus and can inform what support topics to explore. The study is exploratory, so the findings apply to the responses we analyzed.”

![Live report filtered to IT with the aggregate CSV export control](demo-screenshots/09-filtered-report.png)

## Likely panel questions

| Question | Answer you can give |
| --- | --- |
| Why K-means? | It gives us a reproducible way to explore similarity in unlabeled survey responses. It depends on how we encode the answers and tends to favor compact groups, so we checked alternative preprocessing and reviewed the evidence before approving an outcome. |
| Why exclude program and year level from clustering? | We wanted grouping to reflect reported behavior. We retained program and year level for description so we could still see the composition of the sample and compare program summaries. |
| Is 1.00 ARI the accuracy? | ARI measures agreement between assignments after different starts on the same data. There were no known correct labels to test classification accuracy. A stable split can have weak separation. |
| Why not choose eight groups if inertia is lowest? | Inertia tends to decrease when we add more centers. In this run, eight groups also had lower silhouette and mean stability than two. The review considers separation, stability, sizes, and whether the groups are meaningful. |
| What does inconclusive mean here? | We evaluated candidate groups, but the approved report does not endorse a distinct grouping. The descriptive measurements and charts still summarize the responses. |
| Does IT study more than the other programs? | Its reported mean was highest in this sample. The numbers describe these respondents. They do not establish a reliable population difference or a cause. |
| What limits the study? | Habits are self-reported, participation is voluntary, and program sample sizes differ. The scope is one campus and three selected programs. K-means results also depend on distance, encoding, and scaling choices. |
| What does the CSV contain? | It contains aggregate statistics and evaluation metrics for an approved report. The export applies small-count protections and can withhold related breakdowns when comparisons could reveal a protected count. |
| How did you test the system? | The local implementation passed 74 automated tests. For this guide, the live dashboard and CSV were checked for the overall view and all three program filters. These checks cover software behavior. Usability feedback and the quality of the clustering are separate evaluation questions. |
| Does the system predict grades or recommend actions for individual students? | It summarizes overall or program-level survey patterns. Grades and individual recommendations are outside the study scope. |
| How should the study be extended? | A follow-up could recruit a new sample, check whether patterns recur, and compare a method designed for mixed data. Stability across seeds here only tests repeated fits on the same responses. |

## Rehearse locally

Run these commands from the project root.

~~~powershell
uv sync --locked
uv run --locked python -m tools.preview
~~~

Open [the local preview](http://127.0.0.1:5001/). Practice the sequence from sign-in to the approval screen. Use the [valid practice CSV](fixtures/survey-valid.csv) for the file picker and the [six-row invalid fixture](fixtures/survey-invalid-rows.csv) to inspect the example structure. The preview simulates form submissions and shows fixed examples, including the six-row review. Live file validation, analysis, and aggregate CSV export use the hosted app.

| If this happens | Do this |
| --- | --- |
| Render is still starting or the site fails to load | Start with the workflow diagram and use the screenshots while the site loads. |
| The test account fails to sign in | Continue with the public dashboard and the workspace and run screenshots. Enter the password off-screen if you retry. |
| The run is still processing or failed | Refresh a running review or open the existing completed run. |
| The current report changes or export is rejected as stale | Reload **Approved findings**, check its approval date, reapply the program filter, and export from the refreshed page. |

## Source notes

- The study background, questionnaire, objectives, and limitations come from the [project proposal](<STUDENT STUDY HABITS ANALYSIS SYSTEM USING K-MEANS CLUSTERING ACROSS SELECTED ACADEMIC PROGRAMS AT ACLC COLLEGE OF TACLOBAN.md>).
- Preprocessing, model settings, and evaluation checks come from the [analysis implementation](../app/analysis.py). Upload limits and input rules come from the [CSV validator](../app/survey_csv.py).
- The result table uses the live approved aggregate exports for the overall, IT, CS, and WAD scopes. The researcher screenshots show the completed run; the import and approval examples are synthetic. [Live approved findings](https://aclc-study-habit.onrender.com/)
