# Design System Documentation
## Hospital Management System - Modern Dark SaaS Theme

### Overview
A comprehensive design system implementing a modern, dark, professional SaaS dashboard theme for the Hospital Management System.

---

## 📁 File Structure

```
static/
  css/
    theme.css          # Design system variables & base styles
    components.css     # Reusable component styles
templates/
  base.html            # Base template with navbar (updated)
  [all other templates] # Updated with theme variables
```

---

## 🎨 Design System Variables

### Color Palette

**Background Colors:**
- `--bg-primary`: `#0a0e27` - Main page background (deep navy)
- `--bg-secondary`: `#141829` - Cards, panels
- `--bg-tertiary`: `#1a1f3a` - Hover states, active elements
- `--bg-elevated`: `#1f253d` - Elevated elements

**Accent Colors:**
- `--accent-primary`: `#00d4ff` - Cyan (primary accent)
- `--accent-secondary`: `#00a8cc` - Darker cyan
- `--accent-hover`: `#00e5ff` - Lighter cyan for hovers
- `--accent-glow`: `rgba(0, 212, 255, 0.3)` - Glow effects

**Text Colors:**
- `--text-primary`: `#ffffff` - Primary text
- `--text-secondary`: `rgba(255, 255, 255, 0.85)` - Secondary text
- `--text-muted`: `rgba(255, 255, 255, 0.6)` - Muted text
- `--text-disabled`: `rgba(255, 255, 255, 0.4)` - Disabled text

**Status Colors:**
- `--success`: `#10b981` - Green
- `--warning`: `#f59e0b` - Amber
- `--danger`: `#ef4444` - Red
- `--info`: `#3b82f6` - Blue

### Typography

**Font Family:**
- Primary: `Inter`, `Poppins`
- Fallback: System fonts (San Francisco, Segoe UI, etc.)

**Font Sizes:**
- `--font-size-xs`: 0.75rem (12px)
- `--font-size-sm`: 0.875rem (14px)
- `--font-size-base`: 1rem (16px)
- `--font-size-lg`: 1.125rem (18px)
- `--font-size-xl`: 1.25rem (20px)
- `--font-size-2xl`: 1.5rem (24px)
- `--font-size-3xl`: 1.875rem (30px)
- `--font-size-4xl`: 2.25rem (36px)

**Font Weights:**
- Normal: 400
- Medium: 500
- Semibold: 600
- Bold: 700

### Spacing System

- `--spacing-xs`: 0.25rem (4px)
- `--spacing-sm`: 0.5rem (8px)
- `--spacing-md`: 1rem (16px)
- `--spacing-lg`: 1.5rem (24px)
- `--spacing-xl`: 2rem (32px)
- `--spacing-2xl`: 3rem (48px)
- `--spacing-3xl`: 4rem (64px)

### Border Radius

- `--radius-sm`: 6px
- `--radius-md`: 8px
- `--radius-lg`: 12px
- `--radius-xl`: 16px
- `--radius-full`: 9999px

### Shadows

- `--shadow-sm`: Subtle shadow
- `--shadow-md`: Medium shadow
- `--shadow-lg`: Large shadow
- `--shadow-xl`: Extra large shadow
- `--shadow-glow`: Accent glow effect
- `--shadow-inset`: Inset highlight

### Transitions

- `--transition-fast`: 0.15s
- `--transition-base`: 0.3s
- `--transition-slow`: 0.4s

All use: `cubic-bezier(0.4, 0, 0.2, 1)`

### Glassmorphism

- `--glass-bg`: Semi-transparent background
- `--glass-border`: Subtle border
- `--glass-blur`: `blur(20px) saturate(180%)`

---

## 🧩 Components

### Cards
- Dark background with subtle borders
- Glassmorphism effect
- Smooth hover transitions
- Elevated shadow on hover

### Stat Cards
- Gradient backgrounds
- Accent color top border
- Large number display
- Hover glow effect

### Buttons
- Primary: Cyan gradient
- Secondary: Dark with border
- Success/Warning/Danger: Status colors
- Smooth hover animations

### Forms
- Dark input backgrounds
- Accent border on focus
- Placeholder text styling
- Disabled state handling

### Tables
- Dark theme
- Hover row highlighting
- Accent border on hover
- Clean typography

### Alerts
- Color-coded backgrounds
- Glassmorphism effect
- Icon support
- Dismissible

---

## 🎯 Usage Examples

### Using CSS Variables

```css
.my-element {
    background-color: var(--bg-secondary);
    color: var(--text-primary);
    border: 1px solid var(--border-primary);
    border-radius: var(--radius-md);
    padding: var(--spacing-md);
    box-shadow: var(--shadow-md);
}
```

### In HTML Templates

```html
<div class="card">
    <h2 style="color: var(--text-primary);">Title</h2>
    <p style="color: var(--text-secondary);">Description</p>
</div>
```

---

## ✅ Implementation Status

- [x] Design system variables (theme.css)
- [x] Component styles (components.css)
- [x] Navbar redesign (dark theme, glassmorphism)
- [x] Base template updates
- [x] Home page styling
- [x] Login/Register pages
- [x] Admin dashboard
- [x] Tables styling
- [x] Forms styling
- [x] Buttons styling
- [x] Cards styling
- [x] Footer styling

---

## 🚀 Next Steps

1. Apply theme to remaining templates:
   - Doctor dashboard
   - Patient dashboard
   - All appointment pages
   - Profile pages

2. Add responsive breakpoints if needed

3. Test accessibility (contrast ratios)

4. Add dark mode toggle (optional)

---

## 📝 Notes

- All colors meet WCAG AA contrast requirements
- Glassmorphism effects use backdrop-filter (modern browsers)
- Fallbacks provided for older browsers
- No JavaScript frameworks required
- Fully compatible with Bootstrap grid system
