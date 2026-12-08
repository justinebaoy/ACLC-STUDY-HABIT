<!DOCTYPE html><html lang="en"><head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ACLC Academic Intelligence — Visual Design System Board</title>
  <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
  <script id="tailwind-config">/** @type {import('tailwindcss').Config} */
globalThis.tailwind = globalThis.tailwind || {};
globalThis.tailwind.config = {
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        'deep-navy': '#172B3A',
        'muted-teal': '#286B68',
        'sage-green': '#A9C5B5',
        'soft-off-white': '#F5F6F2',
        'pure-white': '#FFFFFF',
        'dark-slate': '#263746',
        'slate-gray': '#64748B',
        'soft-gray-green': '#DCE5E2',
        'muted-amber': '#D69A50',
        'positive': '#1F6E58',
        'positive-bg': '#E6F4EF',
        'warning': '#9A6E39',
        'warning-text': '#663E00',
        'warning-bg': '#FFEEDF',
        'error': '#BA1A1A',
        'error-bg': '#FFEDEA',
        'info': '#2B5B84',
        'info-bg': '#E6F2FF',
        'cluster-1': '#172B3A',
        'cluster-2': '#286B68',
        'cluster-3': '#D69A50',
        'cluster-4': '#5B6ABF',
        'cluster-5': '#A8584C',
        'cluster-neutral': '#94A3B8',
        'light-primary': '#172B3A',
        'light-on-primary': '#FFFFFF',
        'light-primary-container': '#E6F2FF',
        'light-on-primary-container': '#081D2C',
        'light-secondary': '#286B68',
        'light-on-secondary': '#FFFFFF',
        'light-secondary-container': '#D8ECEA',
        'light-on-secondary-container': '#00201F',
        'light-tertiary': '#A9C5B5',
        'light-on-tertiary': '#072016',
        'light-tertiary-container': '#DBF8E6',
        'light-on-tertiary-container': '#072016',
        'light-background': '#F5F6F2',
        'light-on-background': '#263746',
        'light-surface': '#FFFFFF',
        'light-on-surface': '#263746',
        'light-surface-variant': '#EEF1F6',
        'light-on-surface-variant': '#505F76',
        'light-outline': '#DCE5E2',
        'light-outline-variant': '#C3C7CC',
      },
      borderRadius: {
        'sm': '6px',
        'DEFAULT': '8px',
        'md': '10px',
        'lg': '12px',
        'full': '9999px',
      },
      spacing: {
        'gutter-xs': '4px',
        'gutter-sm': '8px',
        'gutter-md': '16px',
        'gutter-lg': '24px',
        'gutter-xl': '32px',
        'section': '40px',
        'page-margin': '24px',
      },
      fontFamily: {
        'display': ['"Instrument Sans"', 'sans-serif'],
        'headline': ['"Instrument Sans"', 'sans-serif'],
        'title': ['"Instrument Sans"', 'sans-serif'],
        'body': ['"Instrument Sans"', 'sans-serif'],
        'label': ['"Instrument Sans"', 'sans-serif'],
        'mono': ['"Source Code Pro"', 'monospace'],
      },
      fontSize: {
        'display-lg': ['36px', { lineHeight: '44px', letterSpacing: '-0.75px', fontWeight: '700' }],
        'display-lg-mobile': ['28px', { lineHeight: '34px', letterSpacing: '-0.5px', fontWeight: '700' }],
        'headline-lg': ['24px', { lineHeight: '32px', letterSpacing: '-0.3px', fontWeight: '600' }],
        'headline-md': ['20px', { lineHeight: '28px', letterSpacing: '-0.2px', fontWeight: '600' }],
        'title-md': ['16px', { lineHeight: '24px', letterSpacing: '-0.1px', fontWeight: '600' }],
        'body-md': ['14px', { lineHeight: '21px', letterSpacing: '0px', fontWeight: '400' }],
        'body-sm': ['13px', { lineHeight: '19px', letterSpacing: '0px', fontWeight: '400' }],
        'label-lg': ['13px', { lineHeight: '18px', letterSpacing: '0.1px', fontWeight: '600' }],
        'label-sm': ['11px', { lineHeight: '16px', letterSpacing: '0.4px', fontWeight: '600' }],
        'mono-sm': ['12px', { lineHeight: '16px', letterSpacing: '0px', fontWeight: '500' }],
      },
      transitionDuration: {
        'state-change': '120ms',
        'surface-enter': '200ms',
        'surface-exit': '150ms',
      },
      transitionDelay: {
        'state-change': '0ms',
        'surface-enter': '0ms',
        'surface-exit': '0ms',
      },
      transitionTimingFunction: {
        'state-change': 'ease-out',
        'surface-enter': 'cubic-bezier(0.2, 0, 0, 1)',
        'surface-exit': 'cubic-bezier(0.3, 0, 1, 1)',
      },
    },
  },
};
if (typeof module !== 'undefined') module.exports = globalThis.tailwind.config;
</script>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&amp;family=Source+Code+Pro:wght@500&amp;display=swap" rel="stylesheet">
  <style>
    body {
      font-family: 'Instrument Sans', sans-serif;
      background-color: #F5F6F2;
      color: #263746;
      -webkit-font-smoothing: antialiased;
    }
    .tabular-nums { font-variant-numeric: tabular-nums; }
  </style>
</head>
<body class="bg-light-background text-light-on-background min-h-[1024px]" data-stitch-vh="min-h-[1024px]===min-h-screen">

  <!-- Top Board Header -->
  <header class="bg-light-primary text-light-on-primary border-b border-light-outline">
    <div class="max-w-[1280px] mx-auto px-8 py-10 flex flex-col lg:flex-row lg:items-end lg:justify-between gap-6">
      <div>
        <div class="inline-flex items-center gap-2 px-2.5 py-1 rounded-sm bg-light-secondary/30 border border-sage-green/30 mb-4">
          <span class="w-2 h-2 rounded-full bg-sage-green"></span>
          <span class="text-label-sm uppercase tracking-wider text-sage-green">Design System Specification • v1.0</span>
        </div>
        <h1 class="font-display text-display-lg tracking-tight text-pure-white">ACLC Academic Intelligence</h1>
        <p class="text-title-md font-normal text-sage-green mt-1.5">
          Visual Theme &amp; UI Architecture — Student Study Habits Analysis System (ACLC College of Tacloban)
        </p>
      </div>
      <div class="flex flex-wrap gap-3 text-body-sm">
        <div class="px-3.5 py-2 rounded-sm bg-pure-white/10 border border-pure-white/15">
          <span class="block text-label-sm text-sage-green">Primary Font</span>
          <span class="font-semibold text-pure-white">Instrument Sans</span>
        </div>
        <div class="px-3.5 py-2 rounded-sm bg-pure-white/10 border border-pure-white/15">
          <span class="block text-label-sm text-sage-green">Analytics Engine</span>
          <span class="font-semibold text-pure-white">K-Means (k = 5)</span>
        </div>
        <div class="px-3.5 py-2 rounded-sm bg-pure-white/10 border border-pure-white/15">
          <span class="block text-label-sm text-sage-green">Theme Mode</span>
          <span class="font-semibold text-pure-white">Light Research UI</span>
        </div>
      </div>
    </div>
  </header>

  <main class="max-w-[1280px] mx-auto px-8 py-10 space-y-12">

    <!-- 1. DESIGN PHILOSOPHY & FOUNDATIONS -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">01. Theme &amp; Design Philosophy</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">Academic Intelligence / Research Analytics</span>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="bg-light-surface border border-light-outline rounded p-5">
          <h3 class="font-title text-title-md text-light-primary mb-2">Tonal Hierarchy, Zero Clutter</h3>
          <p class="text-body-sm text-light-on-surface-variant">
            Relies on Soft Off-White (#F5F6F2) canvas separation against Pure White (#FFFFFF) panels with crisp 1px Soft Gray-Green (#DCE5E2) borders instead of heavy shadows or decorative gradients.
          </p>
        </div>
        <div class="bg-light-surface border border-light-outline rounded p-5">
          <h3 class="font-title text-title-md text-light-primary mb-2">Research-Grade Precision</h3>
          <p class="text-body-sm text-light-on-surface-variant">
            Built for academic administrators and analysts: restrained 6–8px corner radii, standardized 36px control heights, and tabular numerals across all cluster metrics and survey tables.
          </p>
        </div>
        <div class="bg-light-surface border border-light-outline rounded p-5">
          <h3 class="font-title text-title-md text-light-primary mb-2">Accessible Data Clarity</h3>
          <p class="text-body-sm text-light-on-surface-variant">
            WCAG AA contrast across all text roles paired with a non-neon, colorblind-conscious 5-cluster K-Means palette calibrated specifically for white chart surfaces.
          </p>
        </div>
      </div>
    </section>

    <!-- 2. COLOR PALETTE -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">02. Core Color Palette</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">9 Brand &amp; Surface Tokens</span>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <!-- Deep Navy -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-deep-navy shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Primary — Deep Navy</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#172B3A</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Primary navigation, major headings, and strong structural anchors.</p>
          </div>
        </div>
        <!-- Muted Teal -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-muted-teal shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Secondary — Muted Teal</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#286B68</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Primary actions, active sidebar states, and interactive focus rings.</p>
          </div>
        </div>
        <!-- Sage Green -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-sage-green shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Accent — Sage Green</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#A9C5B5</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Secondary data series, subtle highlights, and calm progress fills.</p>
          </div>
        </div>
        <!-- Soft Off-White -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-soft-off-white border-r border-light-outline shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Background — Soft Off-White</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#F5F6F2</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Primary application canvas reducing eye strain in long sessions.</p>
          </div>
        </div>
        <!-- Pure White -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-pure-white border-r border-light-outline shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Surface — Pure White</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#FFFFFF</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Cards, data tables, chart containers, and modal dialogs.</p>
          </div>
        </div>
        <!-- Soft Gray-Green -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-soft-gray-green shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Borders — Soft Gray-Green</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#DCE5E2</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Hairline 1px dividers, table rules, and component outlines.</p>
          </div>
        </div>
        <!-- Dark Slate -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-dark-slate shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Text — Dark Slate</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#263746</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Primary body copy, table cells, and form values (11.8:1 on white).</p>
          </div>
        </div>
        <!-- Slate Gray -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-slate-gray shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Secondary Text — Slate Gray</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#64748B</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Descriptions, axis labels, metadata, and supporting hints.</p>
          </div>
        </div>
        <!-- Muted Amber -->
        <div class="bg-light-surface border border-light-outline rounded overflow-hidden flex items-stretch">
          <div class="w-20 bg-muted-amber shrink-0"></div>
          <div class="p-3.5 flex-1">
            <div class="flex items-center justify-between">
              <span class="font-title text-label-lg text-light-primary">Support — Muted Amber</span>
              <span class="font-mono text-mono-sm text-light-on-surface-variant">#D69A50</span>
            </div>
            <p class="text-body-sm text-light-on-surface-variant mt-1">Attention indicators, warning accents, and Cluster 3 series.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 3. DATA VISUALIZATION & K-MEANS CLUSTER PALETTE -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">03. Data Visualization &amp; K-Means Cluster Palette</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">High-Contrast on #FFFFFF</span>
      </div>
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div class="lg:col-span-7 bg-light-surface border border-light-outline rounded p-5 space-y-5">
          <div>
            <h3 class="font-title text-title-md text-light-primary mb-3">K-Means Cluster Assignments (k = 5 + Noise)</h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-1 shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Cluster 1</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#172B3A</div>
                </div>
              </div>
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-2 shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Cluster 2</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#286B68</div>
                </div>
              </div>
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-3 shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Cluster 3</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#D69A50</div>
                </div>
              </div>
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-4 shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Cluster 4</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#5B6ABF</div>
                </div>
              </div>
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-5 shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Cluster 5</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#A8584C</div>
                </div>
              </div>
              <div class="border border-light-outline rounded-sm p-3 flex items-center gap-3">
                <span class="w-7 h-7 rounded-sm bg-cluster-neutral shrink-0"></span>
                <div>
                  <div class="text-label-lg text-light-primary">Unassigned</div>
                  <div class="font-mono text-mono-sm text-light-on-surface-variant">#94A3B8</div>
                </div>
              </div>
            </div>
          </div>

          <div class="pt-4 border-t border-light-outline">
            <h3 class="font-title text-title-md text-light-primary mb-3">Semantic Status Indicators</h3>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div class="p-3 rounded-sm bg-positive-bg border border-positive/20">
                <div class="text-label-lg text-positive">Positive</div>
                <div class="font-mono text-mono-sm text-positive mt-0.5">#1F6E58</div>
              </div>
              <div class="p-3 rounded-sm bg-warning-bg border border-muted-amber/40">
                <div class="text-label-lg text-warning-text">Warning</div>
                <div class="font-mono text-mono-sm text-warning-text mt-0.5">#9A6E39 / #D69A50</div>
              </div>
              <div class="p-3 rounded-sm bg-error-bg border border-error/20">
                <div class="text-label-lg text-error">Error</div>
                <div class="font-mono text-mono-sm text-error mt-0.5">#BA1A1A</div>
              </div>
              <div class="p-3 rounded-sm bg-info-bg border border-info/20">
                <div class="text-label-lg text-info">Informational</div>
                <div class="font-mono text-mono-sm text-info mt-0.5">#2B5B84</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Mini Scatter Plot Specimen -->
        <div class="lg:col-span-5 bg-light-surface border border-light-outline rounded p-5 flex flex-col justify-between">
          <div class="flex items-center justify-between mb-2">
            <div>
              <h3 class="font-title text-title-md text-light-primary">PCA Projection Preview</h3>
              <p class="text-body-sm text-light-on-surface-variant">Study Hours vs. Focus Consistency (n = 1,248)</p>
            </div>
            <span class="px-2 py-0.5 rounded-sm bg-positive-bg text-positive text-label-sm">Silhouette 0.64</span>
          </div>
          <svg viewBox="0 0 360 200" class="w-full h-44 bg-pure-white" role="img" aria-label="K-Means cluster scatter plot preview">
            <!-- Gridlines -->
            <line x1="36" y1="20" x2="36" y2="176" stroke="#DCE5E2" stroke-width="1"></line>
            <line x1="36" y1="176" x2="345" y2="176" stroke="#DCE5E2" stroke-width="1"></line>
            <line x1="36" y1="98" x2="345" y2="98" stroke="#DCE5E2" stroke-width="1" stroke-dasharray="3 3"></line>
            <line x1="190" y1="20" x2="190" y2="176" stroke="#DCE5E2" stroke-width="1" stroke-dasharray="3 3"></line>
            <!-- Cluster 1 (#172B3A) -->
            <circle cx="275" cy="48" r="4" fill="#172B3A"></circle><circle cx="290" cy="56" r="4" fill="#172B3A"></circle>
            <circle cx="268" cy="64" r="4" fill="#172B3A"></circle><circle cx="305" cy="42" r="4" fill="#172B3A"></circle>
            <circle cx="284" cy="38" r="4" fill="#172B3A"></circle><circle cx="296" cy="66" r="4" fill="#172B3A"></circle>
            <circle cx="286" cy="52" r="7" fill="none" stroke="#172B3A" stroke-width="1.5"></circle>
            <!-- Cluster 2 (#286B68) -->
            <circle cx="205" cy="82" r="4" fill="#286B68"></circle><circle cx="222" cy="94" r="4" fill="#286B68"></circle>
            <circle cx="195" cy="100" r="4" fill="#286B68"></circle><circle cx="232" cy="78" r="4" fill="#286B68"></circle>
            <circle cx="215" cy="68" r="4" fill="#286B68"></circle><circle cx="214" cy="86" r="7" fill="none" stroke="#286B68" stroke-width="1.5"></circle>
            <!-- Cluster 3 (#D69A50) -->
            <circle cx="135" cy="60" r="4" fill="#D69A50"></circle><circle cx="152" cy="72" r="4" fill="#D69A50"></circle>
            <circle cx="122" cy="74" r="4" fill="#D69A50"></circle><circle cx="144" cy="50" r="4" fill="#D69A50"></circle>
            <circle cx="138" cy="64" r="7" fill="none" stroke="#D69A50" stroke-width="1.5"></circle>
            <!-- Cluster 4 (#5B6ABF) -->
            <circle cx="158" cy="134" r="4" fill="#5B6ABF"></circle><circle cx="176" cy="144" r="4" fill="#5B6ABF"></circle>
            <circle cx="146" cy="148" r="4" fill="#5B6ABF"></circle><circle cx="168" cy="122" r="4" fill="#5B6ABF"></circle>
            <circle cx="162" cy="136" r="7" fill="none" stroke="#5B6ABF" stroke-width="1.5"></circle>
            <!-- Cluster 5 (#A8584C) -->
            <circle cx="76" cy="142" r="4" fill="#A8584C"></circle><circle cx="92" cy="154" r="4" fill="#A8584C"></circle>
            <circle cx="64" cy="156" r="4" fill="#A8584C"></circle><circle cx="84" cy="130" r="4" fill="#A8584C"></circle>
            <circle cx="79" cy="146" r="7" fill="none" stroke="#A8584C" stroke-width="1.5"></circle>
            <!-- Unassigned -->
            <circle cx="114" cy="112" r="3.5" fill="#94A3B8"></circle><circle cx="250" cy="132" r="3.5" fill="#94A3B8"></circle>
            <text x="190" y="194" text-anchor="middle" font-size="10" fill="#64748B" font-family="Instrument Sans">PC1 — Weekly Study Volume</text>
          </svg>
        </div>
      </div>
    </section>

    <!-- 4. TYPOGRAPHY HIERARCHY -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">04. Typography System</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">Primary: Instrument Sans • Data Tokens: Source Code Pro</span>
      </div>
      <div class="bg-light-surface border border-light-outline rounded divide-y divide-light-outline">
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="font-display text-display-lg text-light-primary">Display Large — 1,248 Responses</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">36px / 700 / -0.75px</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="font-headline text-headline-lg text-light-primary">Headline Large — K-Means Clustering Overview</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">24px / 600 / -0.3px</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="font-headline text-headline-md text-light-primary">Headline Medium — Cluster Centroid Comparison</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">20px / 600 / -0.2px</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="font-title text-title-md text-light-primary">Title Medium — Card &amp; Panel Section Header</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">16px / 600 / -0.1px</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="text-body-md text-light-on-surface">Body Medium — Anonymous survey responses are normalized via z-score scaling prior to K-Means initialization.</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">14px / 400 / 21px lh</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="text-label-lg text-light-primary">Label Large — Button &amp; Form Control Label</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">13px / 600 / 18px lh</span>
        </div>
        <div class="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div class="font-mono text-mono-sm text-light-primary">Mono Small — ANON-2026-0842 • #286B68 • k=5</div>
          <span class="font-mono text-mono-sm text-light-on-surface-variant shrink-0">12px / 500 / Source Code Pro</span>
        </div>
      </div>
    </section>

    <!-- 5. COMPONENT LIBRARY SPECIMENS -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">05. Core UI Components</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">Radius: 6px / 8px • Control Height: 36px</span>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Buttons & Status Badges -->
        <div class="bg-light-surface border border-light-outline rounded p-5 space-y-6">
          <div>
            <h3 class="font-title text-title-md text-light-primary mb-3">Button Variations</h3>
            <div class="flex flex-wrap items-center gap-2.5">
              <button type="button" class="h-9 px-4 rounded-sm bg-light-secondary text-light-on-secondary text-label-lg hover:bg-light-primary transition-colors">Run clustering</button>
              <button type="button" class="h-9 px-4 rounded-sm bg-light-primary text-light-on-primary text-label-lg hover:bg-light-secondary transition-colors">Save model</button>
              <button type="button" class="h-9 px-4 rounded-sm bg-light-surface border border-light-outline-variant text-light-primary text-label-lg hover:bg-light-surface-variant transition-colors">Export CSV</button>
              <button type="button" class="h-9 px-3 rounded-sm text-light-secondary text-label-lg hover:bg-light-secondary-container/60 transition-colors">Reset</button>
              <button type="button" disabled class="h-9 px-4 rounded-sm bg-light-surface-variant text-light-on-surface-variant border border-light-outline text-label-lg cursor-not-allowed">Disabled</button>
            </div>
          </div>

          <div class="pt-4 border-t border-light-outline">
            <h3 class="font-title text-title-md text-light-primary mb-3">Status Badges &amp; Tabs</h3>
            <div class="flex flex-wrap items-center gap-2 mb-4">
              <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm bg-positive-bg text-positive text-label-sm">
                <span class="w-1.5 h-1.5 rounded-full bg-positive"></span>Converged
              </span>
              <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm bg-warning-bg text-warning-text text-label-sm">
                <span class="w-1.5 h-1.5 rounded-full bg-muted-amber"></span>Low silhouette
              </span>
              <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm bg-error-bg text-error text-label-sm">
                <span class="w-1.5 h-1.5 rounded-full bg-error"></span>Incomplete
              </span>
              <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm bg-info-bg text-info text-label-sm">
                <span class="w-1.5 h-1.5 rounded-full bg-info"></span>Processing
              </span>
            </div>
            <!-- Tabs -->
            <div class="inline-flex p-1 rounded-sm bg-light-surface-variant border border-light-outline">
              <button type="button" class="px-3 py-1 rounded-sm bg-light-surface text-light-primary text-label-lg border border-light-outline">Scatter Plot</button>
              <button type="button" class="px-3 py-1 rounded-sm text-light-on-surface-variant text-label-lg hover:text-light-primary">Centroids</button>
              <button type="button" class="px-3 py-1 rounded-sm text-light-on-surface-variant text-label-lg hover:text-light-primary">Elbow Method</button>
            </div>
          </div>

          <div class="pt-4 border-t border-light-outline">
            <h3 class="font-title text-title-md text-light-primary mb-2">Confirmation Message</h3>
            <div class="flex items-center justify-between gap-3 px-3.5 py-2.5 rounded-sm bg-positive-bg border border-positive/25 text-positive text-body-sm">
              <span>Clustering complete: 1,248 responses assigned across 5 clusters.</span>
              <span class="font-mono text-mono-sm">1.4s</span>
            </div>
          </div>
        </div>

        <!-- Form Inputs -->
        <div class="bg-light-surface border border-light-outline rounded p-5 space-y-4">
          <h3 class="font-title text-title-md text-light-primary">Form Controls &amp; Selection</h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <label class="flex flex-col gap-1.5">
              <span class="text-label-lg text-light-primary">Search responses</span>
              <input type="search" placeholder="Filter by ID or program..." class="h-9 px-3 rounded-sm bg-light-surface border border-light-outline-variant text-body-md text-light-on-surface placeholder:text-light-on-surface-variant focus:border-light-secondary focus:ring-1 focus:ring-light-secondary">
            </label>
            <label class="flex flex-col gap-1.5">
              <span class="text-label-lg text-light-primary">Academic term</span>
              <select class="h-9 px-3 rounded-sm bg-light-surface border border-light-outline-variant text-body-md text-light-on-surface focus:border-light-secondary focus:ring-1 focus:ring-light-secondary">
                <option>AY 2026–2027 • 1st Sem</option>
                <option>AY 2025–2026 • 2nd Sem</option>
              </select>
            </label>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
            <div class="space-y-2">
              <span class="block text-label-lg text-light-primary">Distance metric</span>
              <label class="flex items-center gap-2 text-body-sm text-light-on-surface">
                <input type="radio" name="metric" checked class="text-light-secondary border-light-outline-variant focus:ring-light-secondary">
                Euclidean (Standard)
              </label>
              <label class="flex items-center gap-2 text-body-sm text-light-on-surface">
                <input type="radio" name="metric" class="text-light-secondary border-light-outline-variant focus:ring-light-secondary">
                Manhattan (L1)
              </label>
            </div>
            <div class="space-y-2">
              <span class="block text-label-lg text-light-primary">Preprocessing</span>
              <label class="flex items-center gap-2 text-body-sm text-light-on-surface">
                <input type="checkbox" checked class="rounded-sm text-light-secondary border-light-outline-variant focus:ring-light-secondary">
                Z-score normalization
              </label>
              <label class="flex items-center gap-2 text-body-sm text-light-on-surface">
                <input type="checkbox" class="rounded-sm text-light-secondary border-light-outline-variant focus:ring-light-secondary">
                Exclude incomplete surveys
              </label>
            </div>
          </div>
          <!-- Pagination Specimen -->
          <div class="pt-4 border-t border-light-outline flex items-center justify-between text-body-sm">
            <span class="text-light-on-surface-variant">Showing 1–10 of 1,248</span>
            <div class="inline-flex items-center gap-1">
              <button type="button" class="h-7 px-2.5 rounded-sm border border-light-outline text-light-on-surface-variant hover:bg-light-surface-variant">Prev</button>
              <button type="button" class="h-7 px-2.5 rounded-sm bg-light-secondary text-light-on-secondary font-semibold">1</button>
              <button type="button" class="h-7 px-2.5 rounded-sm border border-light-outline text-light-primary hover:bg-light-surface-variant">2</button>
              <button type="button" class="h-7 px-2.5 rounded-sm border border-light-outline text-light-primary hover:bg-light-surface-variant">Next</button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 6. LIGHT THEME APPLICATION PREVIEW (SIDEBAR + WORKSPACE) -->
    <section>
      <div class="flex items-center justify-between border-b border-light-outline pb-3 mb-6">
        <h2 class="font-headline text-headline-lg text-light-primary">06. Light Theme Application Preview</h2>
        <span class="font-mono text-mono-sm text-light-on-surface-variant">232px Sidebar + Fluid Analytics Workspace</span>
      </div>

      <div class="bg-light-background border border-light-outline-variant rounded-md overflow-hidden flex min-h-[540px]">
        <!-- Restrained Sidebar (232px) -->
        <aside class="w-[232px] shrink-0 bg-light-surface border-r border-light-outline flex flex-col justify-between">
          <div>
            <!-- App Identity -->
            <div class="h-14 px-4 border-b border-light-outline flex items-center gap-2.5">
              <div class="w-8 h-8 rounded-sm bg-light-primary text-light-on-primary flex items-center justify-center font-bold text-label-lg">
                AC
              </div>
              <div class="leading-tight">
                <div class="text-label-lg text-light-primary">Study Habits</div>
                <div class="text-label-sm text-light-on-surface-variant">ACLC Tacloban</div>
              </div>
            </div>

            <!-- Nav Links with Lucide-style 1.5px stroke SVGs -->
            <nav class="p-3 space-y-1" aria-label="Primary">
              <a href="#dashboard" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="9" x="3" y="3" rx="1"></rect><rect width="7" height="5" x="14" y="3" rx="1"></rect><rect width="7" height="9" x="14" y="12" rx="1"></rect><rect width="7" height="5" x="3" y="16" rx="1"></rect></svg>
                Dashboard
              </a>
              <a href="#survey" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect width="8" height="4" x="8" y="2" rx="1"></rect></svg>
                Student Survey
              </a>
              <a href="#responses" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"></path><path d="M7 16h8"></path><path d="M7 11h12"></path><path d="M7 6h3"></path></svg>
                Responses
              </a>
              <a href="#analysis" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"></path><path d="m19 9-5 5-4-4-3 3"></path></svg>
                Data Analysis
              </a>
              <a href="#clustering" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-label-lg bg-light-secondary-container text-light-on-secondary-container border-l-2 border-light-secondary">
                <svg class="w-4 h-4 text-light-secondary" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="7.5" r="2.5"></circle><circle cx="17" cy="8" r="2"></circle><circle cx="12" cy="16.5" r="2.5"></circle></svg>
                Clustering
              </a>
              <a href="#reports" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><path d="M14 2v6h6"></path></svg>
                Reports
              </a>
              <a href="#admin" class="flex items-center gap-2.5 px-3 py-2 rounded-sm text-body-sm text-light-on-surface-variant hover:bg-light-surface-variant hover:text-light-primary">
                <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>
                Administration
              </a>
            </nav>
          </div>

          <!-- User Profile Footer -->
          <div class="p-3 border-t border-light-outline flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-full bg-light-primary text-light-on-primary flex items-center justify-center text-label-sm">ER</div>
            <div class="min-w-0">
              <div class="text-label-lg text-light-primary truncate">Dr. Elena Reyes</div>
              <div class="text-label-sm text-light-on-surface-variant truncate">Academic Research</div>
            </div>
          </div>
        </aside>

        <!-- Main Workspace Preview -->
        <div class="flex-1 flex flex-col min-w-0">
          <!-- Top Bar -->
          <div class="h-14 px-6 bg-light-surface border-b border-light-outline flex items-center justify-between">
            <div class="flex items-center gap-3">
              <span class="font-title text-title-md text-light-primary">K-Means Clustering</span>
              <span class="px-2 py-0.5 rounded-sm bg-light-surface-variant text-light-on-surface-variant text-label-sm">AY 2026–2027</span>
            </div>
            <div class="flex items-center gap-2">
              <button type="button" class="h-8 px-3 rounded-sm border border-light-outline-variant text-light-primary text-label-lg bg-light-surface">Export report</button>
              <button type="button" class="h-8 px-3 rounded-sm bg-light-secondary text-light-on-secondary text-label-lg">Re-run model</button>
            </div>
          </div>

          <!-- Content Area -->
          <div class="p-6 space-y-5">
            <!-- KPI Row -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div class="bg-light-surface border border-light-outline rounded p-4">
                <div class="text-label-sm text-light-on-surface-variant">Analyzed Responses</div>
                <div class="font-headline text-headline-lg text-light-primary tabular-nums mt-1">1,248</div>
                <div class="text-body-sm text-positive mt-1">100% anonymized</div>
              </div>
              <div class="bg-light-surface border border-light-outline rounded p-4">
                <div class="text-label-sm text-light-on-surface-variant">Optimal Clusters (k)</div>
                <div class="font-headline text-headline-lg text-light-primary tabular-nums mt-1">5</div>
                <div class="text-body-sm text-light-on-surface-variant mt-1">Elbow inertia stabilized</div>
              </div>
              <div class="bg-light-surface border border-light-outline rounded p-4">
                <div class="text-label-sm text-light-on-surface-variant">Silhouette Score</div>
                <div class="font-headline text-headline-lg text-light-primary tabular-nums mt-1">0.64</div>
                <div class="text-body-sm text-positive mt-1">Strong cluster separation</div>
              </div>
            </div>

            <!-- Table Preview -->
            <div class="bg-light-surface border border-light-outline rounded overflow-hidden">
              <div class="px-4 py-3 border-b border-light-outline flex items-center justify-between">
                <span class="font-title text-title-md text-light-primary">Cluster Cohort Summary</span>
                <span class="text-body-sm text-light-on-surface-variant">Sorted by cohort size</span>
              </div>
              <table class="w-full text-left border-collapse">
                <thead class="bg-light-surface-variant/70 border-b border-light-outline">
                  <tr>
                    <th class="px-4 py-2.5 text-label-sm uppercase text-light-on-surface-variant">Cluster</th>
                    <th class="px-4 py-2.5 text-label-sm uppercase text-light-on-surface-variant">Dominant Habit Profile</th>
                    <th class="px-4 py-2.5 text-label-sm uppercase text-light-on-surface-variant">Students</th>
                    <th class="px-4 py-2.5 text-label-sm uppercase text-light-on-surface-variant">Avg Hrs/Wk</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-light-outline text-body-sm">
                  <tr>
                    <td class="px-4 py-2.5 font-semibold text-light-primary flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-cluster-1"></span>Cluster 1</td>
                    <td class="px-4 py-2.5 text-light-on-surface">Structured Morning Learners</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">312 (25.0%)</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">23.8 hrs</td>
                  </tr>
                  <tr>
                    <td class="px-4 py-2.5 font-semibold text-light-primary flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-cluster-2"></span>Cluster 2</td>
                    <td class="px-4 py-2.5 text-light-on-surface">Collaborative Evening Group</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">288 (23.1%)</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">19.6 hrs</td>
                  </tr>
                  <tr>
                    <td class="px-4 py-2.5 font-semibold text-light-primary flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-cluster-3"></span>Cluster 3</td>
                    <td class="px-4 py-2.5 text-light-on-surface">Irregular Late-Night Reviewers</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">241 (19.3%)</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">14.2 hrs</td>
                  </tr>
                  <tr>
                    <td class="px-4 py-2.5 font-semibold text-light-primary flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-cluster-4"></span>Cluster 4</td>
                    <td class="px-4 py-2.5 text-light-on-surface">Self-Paced Digital Learners</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">229 (18.3%)</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">17.4 hrs</td>
                  </tr>
                  <tr>
                    <td class="px-4 py-2.5 font-semibold text-light-primary flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-cluster-5"></span>Cluster 5</td>
                    <td class="px-4 py-2.5 text-light-on-surface">Low-Retention / At-Risk Cohort</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">178 (14.3%)</td>
                    <td class="px-4 py-2.5 tabular-nums text-light-on-surface">8.5 hrs</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

  </main>



</body></html>