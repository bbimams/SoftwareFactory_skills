# Before & After Examples

Calibration pairs showing how far to cut without inventing facts or breaking accessibility.

## Hero with eyebrow & slogan (`U1`, `U3`, `U8`, `W3`, `W14`)

```html
<!-- Before -->
<p class="text-xs uppercase tracking-widest text-indigo-500">Introducing Ledger</p>
<h1>Finance. Simplified. Finally.</h1>
<p>The all-in-one platform that helps modern teams seamlessly manage their money — without the hassle.</p>

<!-- After -->
<h1>Manage your team's money</h1>
```
Eyebrow deleted (`U1`), slogan replaced with the one real claim from the subtitle (`U8`), filler subtitle deleted (`U3`). Never invent features not in source.

## Decorative numbering & botsplaining (`U2`, `U4`, `U5`)

```jsx
// Before
<span className="font-mono text-sm">01 //</span>
<h3>Smart sync</h3>
<p>Our smart sync feature automatically keeps your files in sync across all of your devices (updates in real time).</p>

// After
<h3>Smart sync</h3>
<p>Your files stay in sync across your devices.</p>
```
Unordered feature number cut (`U2`); parenthetical cut (`U5`); repeated title phrase trimmed while keeping the real fact ("files", "across devices"). Delete now-unused imports/wrappers.

## Status line & dots (`U6`, `U10`)

```jsx
// Before (no live connection in code)
<div className="flex items-center gap-2 text-xs">
  <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
  Live · 3 agents · Synced · v2.4.1 · Updated just now
</div>

// After
<p className="text-xs">3 agents</p>
```
If the dot is bound to real websocket state, keep it with `role="status"` + `aria-label` (or `sr-only`) and drop the word `"Live"`.

## Badges: real state vs fixed (`U9`)

```jsx
<h3>Exports <Badge>New</Badge></h3>          {/* Fixed decoration -> delete */}
{plan.isBeta && <Badge>Beta</Badge>}         {/* Bound to state -> keep & report */}
```

## KPI tile (`U11`, `U15`, `W1`)

```jsx
// Before
<Tile>
  <span>💰 Total revenue</span>
  <strong>$48,200</strong>
  <span className="text-green-600">▲ 12% up</span>
  <p>Revenue grew 12% compared to last month, showing strong momentum.</p>
</Tile>

// After
<Tile>
  <span>Revenue</span>
  <strong>$48,200</strong>
  <span className="text-green-600">▲ 12% vs last month</span>
</Tile>
```

## Charts: header, scaffolding, direct labels (`U13`, `U14`, `U16`, `U17`)

```js
// Before
title: { text: 'Line chart of weekly active users' },
subtitle: { text: 'Each point represents one week. Hover for exact values.' },
plugins: { legend: { display: true, position: 'bottom' } },
scales: { y: { grid: { color: '#9ca3af', lineWidth: 2 }, border: { display: true, width: 2 } } }

// After
title: { text: 'Weekly active users' },
plugins: {
  legend: { display: false },
  datalabels: { display: (ctx) => ctx.dataIndex === ctx.dataset.data.length - 1, formatter: (v, ctx) => `${ctx.dataset.label} ${v}` },
},
scales: { y: { grid: { color: '#eeeeee', lineWidth: 1 }, border: { display: false } } }
```

## Form fields (`U7`)

```html
<!-- Before -->
<label>Email address</label>
<input placeholder="Enter your email address" />
<small>We'll use this email address to contact you.</small>

<!-- After -->
<label for="email">Email</label>
<input id="email" type="email" />
```
Keep visible `<label>` bound to input; cut redundant placeholders/helper text; keep non-obvious constraints (`"At least 12 characters"`).

## Empty state (`U4`)

```jsx
// Before
<EmptyState title="Oops! Nothing here yet 👀" description="It looks like you haven't created any projects yet. Get started by creating your very first project!" />

// After
<EmptyState title="No projects" description="Create a project to see it here." />
```

## Arrows & generic links (`U19`, `U20`)

```jsx
// Before
<a href="/pricing">Learn more →</a>
<Button>Get started <ArrowRight className="size-4" /></Button>
<a href="/docs/api">Click here</a>
<button aria-label="Next slide"><ArrowRight /></button>
<a href="https://status.example.com">Status ↗</a>

// After
<a href="/pricing">Pricing</a>
<Button>Get started</Button>
<a href="/docs/api">API docs</a>
<button aria-label="Next slide"><ArrowRight /></button>
<a href="https://status.example.com">Status ↗</a>
```

## Edge accent stripe (`U12`)

```jsx
// Before
<div className="rounded-lg border-l-4 border-indigo-500 bg-white p-4 shadow-sm">...</div>
<div role="alert" className="border-l-4 border-red-500 bg-red-50 p-4">Payment failed</div>

// After
<div className="rounded-lg border border-black/10 bg-white p-4 shadow-sm">...</div>
<div role="alert" className="border-l-4 border-red-500 bg-red-50 p-4">Payment failed</div>
```

## Report-only items (Unverified claims & `U18`)

Never delete unverified social proof (`"Trusted by 10,000+ teams"`, testimonials) or redesign equal stat-card grids (`U18`). Log them under Tasks:

```markdown
- [ ] landing.html:31  "Trusted by 10,000+ teams": confirm number or remove
- [ ] src/Overview.tsx  U18 equal stat cards: emphasize Revenue if it is the primary metric
```
