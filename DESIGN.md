---
name: Student Study Habits Analysis System
description: Light research interface for approved findings and the researcher workspace at ACLC College of Tacloban.
colors:
  deep-navy: "#172B3A"
  muted-teal: "#286B68"
  sage-green: "#A9C5B5"
  muted-amber: "#D69A50"
  canvas: "#F5F6F2"
  surface: "#FFFFFF"
  surface-muted: "#EEF1F6"
  text: "#263746"
  text-secondary: "#56667A"
  divider: "#DCE5E2"
  control-border: "#66786F"
  selection-bg: "#D8ECEA"
  selection-text: "#00201F"
  positive: "#1F6E58"
  positive-bg: "#E6F4EF"
  warning-text: "#663E00"
  warning-bg: "#FFEEDF"
  error: "#BA1A1A"
  error-bg: "#FFEDEA"
  info: "#2B5B84"
  info-bg: "#E6F2FF"
  amber-outline: "#9A6E39"
  chart-indigo: "#5B6ABF"
  chart-brick: "#A8584C"
  chart-blue: "#3D667E"
  chart-plum: "#6D5682"
  chart-olive: "#5F6A38"
typography:
  display:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.22
    letterSpacing: "-0.047rem"
  display-small:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.22
  headline:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.33
  title:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.5
  body:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 600
    lineHeight: 1.38
  metadata:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 600
    lineHeight: 1.45
  identifier:
    fontFamily: "Source Code Pro, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.33
rounded:
  control: "6px"
  panel: "8px"
  overlay: "12px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  section: "40px"
components:
  button-primary:
    backgroundColor: "{colors.muted-teal}"
    textColor: "{colors.surface}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "36px"
  button-primary-hover:
    backgroundColor: "{colors.deep-navy}"
    textColor: "{colors.surface}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.deep-navy}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "36px"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  navigation-selected:
    backgroundColor: "{colors.selection-bg}"
    textColor: "{colors.selection-text}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
  status-info:
    backgroundColor: "{colors.info-bg}"
    textColor: "{colors.info}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "4px 8px"
  panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "{spacing.lg}"
---

# Design System for Student Study Habits Analysis

## Overview

An academic research interface with a warm off-white canvas, flat white panels, a deep navy frame and muted teal controls. The visual source is the approved design board recorded as `draft.md` in Git revision `f4c3db7`. This document translates its tokens and component examples into a specification for the web application. Use the study name and the institution name in text while school branding is undecided.

**Key Characteristics**

- Flat surfaces with fine dividers and a compact spacing rhythm.
- Instrument Sans for reading and controls, with tabular figures for comparisons.
- Restrained status colors, with visible words for every state that affects the task.

## Colors

- **Primary and secondary.** Deep navy frames the interface and anchors headings. Muted teal marks the primary action, active controls and focus. Teal-tinted selection surfaces use their dark text token.
- **Supporting color.** Sage green works as a tint or secondary graphic. Muted amber remains a fill or accent. Amber chart marks use the darker outline against white and have a directly readable label or value.
- **Neutral surfaces.** Use the off-white canvas behind white panels. `text-secondary` replaces the board's original slate gray for secondary text. Its contrast is **5.41:1** on the canvas and **5.87:1** on white. `divider` serves quiet separators. Use `control-border` where an outline is needed to recognize an input or control. It measures **4.32:1** on the canvas and **4.69:1** on white.
- **State colors.** Pair each status foreground with its matching background. Use positive for successful validation or approval, warning for review or an inconclusive outcome, error for failed actions, and info for progress or mock-data labels.
- **Chart series.** The ordered colors are navy, teal, amber, indigo, brick, blue, plum and olive. Use as many as the approved report requires. Keep a group’s color stable across program filters within that report. Use labels and adjacent tables so identity remains readable through color changes and in grayscale. A suppressed value has no numeric mark and shows the label **Suppressed** where applicable.

The contrast target is WCAG 2.2 AA. Use at least 4.5:1 for ordinary text, 3:1 for qualifying large text, and 3:1 for boundaries, focus indicators or graphics where they convey essential information. [Text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [Non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

## Typography

- **Instrument Sans** carries headings, buttons, labels, tables and chart text. Use system UI sans-serif as the fallback. **Source Code Pro** is reserved for short version references and identifiers.
- Use `display` for the dashboard's lead number and title on wide screens, `display-small` on phones, and `headline` and `title` for sections and cards. Keep import and analysis tables compact with `body` and use at least the 16 px title size for panel-facing chart labels and figure values in the defense view.
- Use tabular numerals and right-align comparable numbers in tables. Reserve the smallest metadata size for secondary details. Keep program names, denominators, chart axes and privacy notices at the normal reading scale or larger.

## Layout

Use the board's 1,280 px maximum content width and 24 px desktop page gutters. Reduce the gutter to 16 px on narrow screens. The researcher workspace may use the board's 232 px navigation rail on desktop. At narrow widths, replace the fixed rail with compact top navigation. Keep the findings dashboard's title, scope and report controls visible before the main findings. The [surface brief](docs/design-brief.md) sets the exact dashboard reading order.

Use a single reading column on phones. Wrap filter and export controls above the content they affect. Give wide tables their own labeled scroll region so the page itself stays within the viewport. Check the first viewport on a phone and on the display used for the defense.

## Elevation & Depth

At rest, panels are flat. Group content with the canvas color, surface color, divider and spacing rather than heavy shadows. Focus uses a visible outline instead of an elevation change.

## Shapes

Use 6 px corners on controls and status labels, 8 px on panels and up to 12 px on true overlays. Use 1 px borders for divisions and a visible 2 px focus outline with a 2 px offset. A control on a dark surface uses a light outline with the same offset. Keep the board's compact 36 px desktop control height and provide at least 44 px targets for primary actions and filters on touch layouts.

## Components

| Component | Required treatment |
| --- | --- |
| Buttons | Teal with white text for the primary action, navy on hover. Secondary actions use a white fill, navy text and the strong control border. Keep a visible focus outline. Pending actions carry a text status and prevent duplicate submission. Disabled actions use restrained styling and an explanation when the reason matters. |
| Fields and program selector | Visible labels, strong borders, and a focus outline. Use native inputs and selects. Associate error messages with their fields. Retain submitted values after validation errors, except passwords. |
| Navigation | Teal-tinted active destination with dark text and `aria-current`. Use clear text labels and collapse the rail on narrow screens. Keep report navigation separate from researcher actions. |
| Status and feedback | Use a brief text label with the role color. Make blocking errors and results discoverable to keyboard and screen-reader users. Display **Mock data** on the test dashboard and **Draft** in analysis review before approval. |
| Panels, charts and tables | White surfaces, subtle dividers, text labels and an adjacent data table. Pair counts with their scope and unit. Carry the server-provided suppressed state through all views. |

Use the board's 120 ms color transitions for feedback. If a surface needs a transition, use the board's 200 ms entrance and 150 ms exit. Honor reduced motion and keep charts readable without animation.

### Dashboard and report states

| State | What the panelist or researcher sees |
| --- | --- |
| Approved report | Show the dataset reference, approval date, selected program and valid-response count. Lead with descriptive findings, then the approved groups. Use **Mean study hours/day** and **Median study hours/day** for time studied outside scheduled classes, based on the past seven days. Use the denominator from the selected scope for percentages and keep the overall group assignments when filtering. |
| No approved report | Show **No approved report yet.** Keep charts and counts out until a snapshot exists. A signed-in researcher can open the workspace. |
| Inconclusive clustering | Show **No clear study-habit groups were found** and the approved explanation. Keep the descriptive statistics and approved aggregate export available. |
| Suppressed category or scope | Use **Suppressed** or **This breakdown is hidden to protect respondents.** Follow the server-provided counts, percentages and export availability. Display null protected figures as unavailable values rather than zero. |
| Analysis running or failed | Show progress or a retry action in the researcher workspace. Keep the current approved report visible while a replacement is worked on. |

The study evaluates candidate counts from 2 to 8 within the limits of the data. Read the selected group count from the approved report. Use neutral names supported by measured responses and show overall evaluation metrics in a secondary section. Use the export link supplied for the approved scope to keep downloads aligned with the displayed figures. [Handoff contract](docs/frontend-backend-contract.md)

## Do's and Don'ts

- Do use the approved report as the basis for dashboard figures and exports.
- Do keep the selected program and its valid-response count beside the comparison it scopes.
- Do pair chart colors with labels and tables, and label all mock reports clearly.
- Don't hard-code a cluster count, assign a noise group, or infer retention risk or time of day from the study data.
- Don't use a color swatch in place of a status label or a zero in place of a suppressed value.
