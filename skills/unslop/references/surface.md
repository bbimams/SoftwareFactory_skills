# Surface Rules (`--surface`)

Apply only when the user asks for visual cleanup or passes `--surface`. Fix toward existing project tokens (Tailwind theme, CSS variables, design-system tokens) when present. Never change palette, type family, type sizes, radii, layout structure, or section order.

- **U21. Gradients & glows**: Replace multi-hue surface/button/active gradients, gradient text (`bg-clip-text`), colored glows (`shadow-[0_0_20px_...]`, `shadow-purple-500/50`), and blurred background blobs with solid neutral surfaces, solid text, a subtle neutral shadow (`<= 0 1px 2px rgb(0 0 0 / 0.05)`), or a hairline border. Subtle tone shifts inside one neutral may stay.
- **U22. Off-scale spacing**: Snap arbitrary values (`mt-[13px]`, `py-[11px]`, `gap: 7px`) to the nearest scale step: `4, 8, 12, 16, 20, 24, 32, 40, 48, 64` (inside controls, `2, 6, 10, 14` also valid). Matching siblings share the same value. Keep odd values only when required for exact centering.
- **U23. Extra-heavy weights**: Replace `font-extrabold`, `font-black`, and `font-weight: 800/900` with `500` or `600`; let size and contrast carry hierarchy.
- **U24. Decorative motion**: Replace `transition-all`, card `hover:scale-*`, `animate-bounce`, spring overshoot on basic UI, per-section scroll reveals (`whileInView`, `data-aos`), load count-up numbers, and mount-redrawing charts.
  - Transition only animated properties (`transition-colors`, plus `transform` if keeping a `0.97`–`0.98` press scale) at `150ms ease-out`.
  - Render scroll-revealed content and initial values/charts directly in place.
  - Keep user-triggered motion (update paired timeouts if duration changes), value-to-value transitions, and at most one marketing hero entrance.
  - Delete orphaned animation state/handlers (`opacity: 0`, `initial`, `onAnimationEnd`, `onExitComplete`, paired `setTimeout`).
- **U25. Misaligned edges**: Align minority outliers to the line where most items sit. Fix via container padding, gap, or shared spacing variables—never one-off per-item margins (`ml-[3px]`). Use documented project tokens/lines when present.
  - *Text line vs box line*: Labels, values, and bare icons share one leading text line. Boxed controls (buttons, inputs, chips) sit on an inset box line so their inner label lands on the text line (e.g., 16px text line - 8px padding = 8px box line).
  - *Icon column*: Leading icons share one column (all left-aligned on box line, or all centered on one vertical axis). Labels start on one text line after icon + gap. Section headers align to the icon column's leading edge. Nested items indent by one column (child icon starts at parent label line).
  - *Trailing line*: Trailing counts, badges, buttons, and menus share one trailing edge (or one center axis when widths differ).
  - *Bars*: Toolbar, tab strip, and header items share one horizontal center line; first item starts on leading line, last ends on trailing line.
  - *Edge or center*: Never leave elements a few px off-center. Align content, not affordances (e.g., select chevrons); compensate transparent 1px borders with `-1px` margin; account for icon `viewBox` padding at the column/icon-size level.
  - *Shapes*: Keep buttons and fields in one container consistently rounded-rect or consistently pill (mix only for one distinct control).
  - When renderable, check desktop and narrow widths with overlays (menus, selects, dialogs) open.
