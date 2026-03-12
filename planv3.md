# 🎨 COSTUME RENTAL SYSTEM — FRONTEND DEVELOPMENT PLAN

## Version 3.0 | Ground Truth Edition | February 2026

---

## 📌 HOW TO USE THIS DOCUMENT

This is your single source of truth. Every completed item reflects the
actual state of the codebase as of the last review session. Every planned
item reflects exactly what the backend API can support. Do not use the
old v1/v2 plan files — they are outdated.

**Key rule:** Before building any view, ask: "Does the backend API endpoint
exist for this?" If yes, wire it up. If no, use local sample data and put
a `# TODO: wire to API` comment.

---

## ✅ WHAT IS ALREADY BUILT & REVIEWED

The following files exist and have been fully code-reviewed and fixed.
Do NOT re-create these — they are done.

### Core Widget Library (`ui/widgets/`)

| File                     | Status  | Notes                                                                                                         |
| ------------------------ | ------- | ------------------------------------------------------------------------------------------------------------- |
| `style.qss`              | ✅ Done | All invalid CSS removed, hover states fixed, scrollbar rules added, inventory menu + category tab rules added |
| `action_buttons.py`      | ✅ Done | Stylesheet cache added, factory functions accept `parent=`, icon spacing hack removed                         |
| `status_badge.py`        | ✅ Done | In-place update (no teardown/rebuild), fixed height conflict                                                  |
| `data_table.py`          | ✅ Done | `hex_to_rgb` removed, O(1) row counter, inline styles removed, hover fixed                                    |
| `confirmation_dialog.py` | ✅ Done | Module-level import, `SetFixedSize` constraint replaces `adjustSize()`                                        |
| `empty_state.py`         | ✅ Done | In-place state update, no more flicker                                                                        |
| `nav_button.py`          | ✅ Done | `Optional[str]` type hint, Python 3.8/3.9 compatible                                                          |
| `sidebar.py`             | ✅ Done | `Path(__file__)` logo path, dead `apply_styles()` removed                                                     |
| `top_bar.py`             | ✅ Done | `_ClickableWidget` helper, integer counter, `99+` formatting                                                  |

### Inventory Module (`ui/views/inventory/`)

| File                 | Status  | Notes                                                                                                     |
| -------------------- | ------- | --------------------------------------------------------------------------------------------------------- |
| `inventory_view.py`  | ✅ Done | Dead signals removed, header rebuilt only on tab change, `_next_id()` collision-safe, QMenu moved to QSS  |
| `inventory_forms.py` | ✅ Done | Module-level `qta`, `_validate_required()` base helper, `SetFixedSize` constraint, letter-spacing removed |

### What This Means For You

The widget library is **complete and stable**. You should import from it,
not duplicate it. In particular:

- Use `Btn(label, icon, style, size)` and the factory functions
  (`btn_add_client()`, etc.) from `action_buttons.py` — never create raw `QPushButton` for primary actions.
- Use `DataTable` + `add_row()` for every list view — never build tables from scratch.
- Use `StatusBadge` for every colored status pill.
- Use `confirm_delete()` for every destructive action.
- Use `EmptyState` for every empty/search-no-results state.
- Use `_BaseFormDialog` as the parent for every add/edit dialog you write.

---

## 🏗️ CURRENT FILE STRUCTURE

```text
ui/
├── widgets/                    ← DONE (do not touch)
│   ├── style.qss
│   ├── action_buttons.py
│   ├── status_badge.py
│   ├── data_table.py
│   ├── confirmation_dialog.py
│   ├── empty_state.py
│   ├── nav_button.py
│   ├── sidebar.py
│   └── top_bar.py
├── views/
│   ├── inventory/              ← DONE
│   │   ├── inventory_view.py
│   │   └── inventory_forms.py
│   ├── dashboard/              ← TO BUILD (Phase 1)
│   ├── clients/                ← TO BUILD (Phase 2)
│   ├── reservations/           ← TO BUILD (Phase 3)
│   ├── payments/               ← TO BUILD (Phase 4)
│   ├── cleaning/               ← TO BUILD (Phase 5)
│   ├── reports/                ← TO BUILD (Phase 6)
│   └── settings/               ← TO BUILD (Phase 7)
└── components/
    ├── main_window.py          ← exists, may need routing updates
    └── ...
```

---

## 🎨 DESIGN SYSTEM (USE THESE, NOT THE OLD ONES)

These are the actual values in `style.qss` and the widget files:

```python
# Colors — from style.qss and action_buttons.py BTN_PALETTE
PRIMARY      = "#1C2C55"   # Dark navy — headers, active states, primary buttons
PRIMARY_GRAD = "#2A4070"   # Gradient end for headers
ACCENT       = "#3B6DBF"   # Hover states, links
SUCCESS      = "#28A745"   # Available, paid, success
DANGER       = "#DC3545"   # Error, delete, critical, late returns
WARNING      = "#FFC107"   # Caution (use sparingly)
CLEANING     = "#9C27B0"   # Cleaning status (purple)
DAMAGED      = "#495057"   # Damaged/neutral dark
BORDER       = "#DEE2E6"   # All borders
BG_PAGE      = "#F5F7FA"   # Main background
BG_INPUT     = "#F8F9FA"   # Input fields
TEXT         = "#212529"   # Primary text
MUTED        = "#6C757D"   # Secondary text, placeholders

# Payment status colors
UNPAID       = "#DC3545"   # Red
PARTIAL      = "#FD7E14"   # Orange
PAID         = "#28A745"   # Green

# Reservation status colors
CONFIRMED    = "#17A2B8"   # Teal
PICKED_UP    = "#FD7E14"   # Orange
RETURNED     = "#28A745"   # Green
CANCELLED    = "#6C757D"   # Gray

# Typography — Segoe UI throughout
FONT_TITLE   = QFont("Poppins", 20, QFont.Weight.Bold)   # Page titles
FONT_SECTION = QFont("Poppins", 10, QFont.Weight.Bold)   # Card section headers (UPPERCASED)
FONT_LABEL   = QFont("Poppins", 11, QFont.Weight.Medium) # Field labels
FONT_BODY    = QFont("Poppins", 13)                       # Body / table text
FONT_SMALL   = QFont("Poppins", 11)                       # Captions, muted text

# Spacing
MARGIN_PAGE  = 24          # Outer page margins
CARD_PADDING = 20          # Inside white cards
SPACING_MD   = 14          # Between fields
SPACING_LG   = 20          # Between cards
ROW_HEIGHT   = 48          # Table row height
INPUT_HEIGHT = 40          # All input fields

# Border radius
RADIUS_CARD  = 10          # White card corners
RADIUS_BTN   = 8           # Button corners
RADIUS_INPUT = 7           # Input field corners
RADIUS_BADGE = 12          # Pill/badge corners
```

**Important:** Do NOT use `#3498db`, `#27ae60`, `#2c3e50` or any other
values from the old v2 plan. The old plan had a completely different color
palette that was never implemented.

---

## 🌐 API REFERENCE (WHAT YOU CALL FROM THE FRONTEND)

Base URL: `http://localhost:8000/api/v1`
All requests/responses: JSON. No auth headers needed (localhost only).

### Clients

```text
GET    /api/v1/clients/search?query={text}  → list of clients (search by name/phone)
GET    /api/v1/clients/{id}                  → full client with reservations + payments
POST   /api/v1/clients                       → create client
PUT    /api/v1/clients/{id}                  → update client
DELETE /api/v1/clients/{id}                  → delete (soft if has reservations)
```

### Inventory

```text
GET    /api/v1/series                        → list of all series
GET    /api/v1/series/{id}                   → series detail + pieces
POST   /api/v1/series         (multipart)    → create series + auto-generate pieces
PUT    /api/v1/series/{id}                   → update series
DELETE /api/v1/series/{id}                   → delete series (cascades pieces)

GET    /api/v1/pieces?series_id={id}        → pieces for a series
GET    /api/v1/pieces/{id}                   → single piece detail
PATCH  /api/v1/pieces/{id}/length           → update pants length
PATCH  /api/v1/pieces/{id}/condition        → update condition (New/Good/Fair/Damaged/Lost)
```

### Reservations

```text
GET    /api/v1/reservations                  → list (with filters: status, date_from, date_to, client_id)
GET    /api/v1/reservations/{id}             → full reservation with items + payments
POST   /api/v1/reservations                  → create reservation
PATCH  /api/v1/reservations/{id}/status     → update status (Confirmed→PickedUp→Returned→Cancelled)
DELETE /api/v1/reservations/{id}             → cancel reservation

GET    /api/v1/availability?start={date}&end={date}&size={n}  → available pieces for date range
```

### Payments

```text
GET    /api/v1/payments?reservation_id={id} → payments for a reservation
POST   /api/v1/payments                      → record a payment
DELETE /api/v1/payments/{id}                 → reverse/refund
```

### Cleaning

```text
GET    /api/v1/cleaning/queue                → active cleaning queue
PATCH  /api/v1/cleaning/{id}/complete       → mark ready early
PATCH  /api/v1/cleaning/{id}/extend         → extend duration
```

### Settings

```text
GET    /api/v1/settings                      → all settings as key-value
PUT    /api/v1/settings                      → update settings
POST   /api/v1/backup                        → trigger manual backup
POST   /api/v1/restore                       → restore from backup file
```

---

## 📅 BUILD PHASES

---

## PHASE 1 — DASHBOARD (Week 1–2)

### Priority: HIGH | Complexity: Medium

The dashboard is the first screen the user sees every day. It must
be fast, clear, and immediately useful.

### Files to Create

```text
ui/views/dashboard/
├── dashboard_view.py       ← main view
└── stat_card.py            ← reusable stat card widget
```

### `stat_card.py`

A simple reusable widget. Build it as a standalone class, then import it
into the dashboard. It has:

- A large number (e.g. "12")
- A label below it (e.g. "Active Reservations")
- A colored left border strip
- An optional icon

```python
class StatCard(QFrame):
    def __init__(self, title, color, icon_name, parent=None): ...
    def set_value(self, n: int | str): ...
```

### `dashboard_view.py`

**Layout (top → bottom):**

```text
┌─────────────────────────────────────────────────────────────┐
│ Dashboard                           [Saturday, 21 Feb 2026] │
├─────────────────────────────────────────────────────────────┤
│  [Pickups Today]  [Returns Today]  [In Cleaning] [Revenue]  │ ← StatCards row
├─────────────────────────────────────────────────────────────┤
│[Quick Actions: New Reservation | Add Client | Check In/Out] │
├──────────────────────────────┬──────────────────────────────┤
│ Today's Reservations         │ Alerts                       │
│  (table: ID / Client /       │  (late returns, overdue      │
│   Pickup / Return / Status)  │   payments — red badges)     │
└──────────────────────────────┴──────────────────────────────┘
```

**Stat cards (4):**

- Pickups Today — blue, `fa5s.arrow-up`
- Returns Due Today — orange, `fa5s.arrow-down`
- Items in Cleaning — purple, `fa5s.soap`
- Month Revenue (DZD) — green, `fa5s.coins`

**Today's Reservations table columns:**

`ID | Client | Pickup Date | Return Date | Status | Payment | Actions`

**Alerts panel (right column):**

- Late returns (days overdue, client name, red badge)
- Overdue payments (outstanding DZD, client name)
- Each item has a quick-action button (View Reservation)
- If none: show a green "All clear" empty state

**API calls on load:**

```python
GET /api/v1/reservations?status=PickedUp        # for late returns check
GET /api/v1/reservations?date_from=today&date_to=today  # today's activity
GET /api/v1/cleaning/queue                       # cleaning count
GET /api/v1/payments?overdue=true               # overdue payments
```

**Auto-refresh:** Use a `QTimer` with 60-second interval. Call `refresh()`
which re-fetches and updates all stat cards and tables without rebuilding
the layout.

**Deliverables:**

- ✅ 4 stat cards showing live data
- ✅ Today's reservations table populated from API
- ✅ Alerts panel showing late returns and overdue payments
- ✅ Auto-refresh every 60 seconds
- ✅ Quick action buttons navigate to correct views

---

## PHASE 2 — CLIENT MANAGEMENT (Week 3–4)

### Priority: HIGH | Complexity: Medium — Clients

### Files to Create — Clients

```text
ui/views/clients/
├── client_list_view.py     ← main list
├── client_form_dialog.py   ← add/edit form (extends _BaseFormDialog)
└── client_detail_view.py   ← client profile page
```

### `client_list_view.py`

**Header:** "Clients" title + `btn_add_client()` on the right.

**Search bar:** Full-width `QLineEdit` with a search icon, debounced 300ms.
On text change: `GET /api/v1/clients/search?query={text}` and reload table.

**Table columns:**

```text
ID | Full Name | Phone | Total Reservations | Last Rental | Status | Actions
```

- Phone displayed with spaces: `+213 5 55 12 34 56`
- Status badge: Active (green) / Inactive (gray)
- Actions: `btn_view()`, `btn_edit()`, `btn_delete()`
- Double-click row → opens client detail view

**Empty state:** "No clients yet" with add button, or "No results for '{query}'" on search.

**On delete:** `confirm_delete(client_name, "This client's history will be preserved.", parent=self)`
Then `DELETE /api/v1/clients/{id}`.

### `client_form_dialog.py`

Extends `_BaseFormDialog`. Title: "New Client" / "Edit Client".
Icon: `fa5s.user-plus`.

**Fields (Card 1 — Basic Info):**

- Full Name (required) — `_line()`
- Phone Number (required) — `_line()` with `+213` prefix hint
  - Validate: regex `^\+213[567][0-9]{8}$` before allowing save
  - Show red border + tooltip "Invalid Algerian phone format" on error

**Fields (Card 2 — Additional):**

- Notes — `_textarea()`

**Phone validation helper:**

```python
import re
_PHONE_RE = re.compile(r"^\+213[567][0-9]{8}$")

def _validate_phone(self) -> bool:
    phone = self._phone.text().strip().replace(" ", "")
    if not _PHONE_RE.match(phone):
        self._phone.setStyleSheet(INPUT_STYLE + "\nQLineEdit { border-color: #DC3545; }")
        self._phone.setToolTip("Format: +213 5/6/7 XX XX XX XX")
        return False
    self._phone.setStyleSheet(INPUT_STYLE)
    return True
```

**On save:** Call `POST /api/v1/clients` or `PUT /api/v1/clients/{id}`.
Handle 409 Conflict (duplicate phone) — show red border with message
"This phone number is already registered".

**`set_data(client_dict)` for edit mode:**
Pre-fill all fields. Phone field: store raw `+213...` format internally,
display with spaces.

### `client_detail_view.py`

Full-page view (replaces center content when user clicks View on a client).

**Layout:**

```text
┌─────────────────────────────────────────────────────────────┐
│ [← Back]  Ahmed Ben Ali  [Edit] [New Reservation]           │
├──────────────────────┬──────────────────────────────────────┤
│  Client Card         │  Reservation History Table           │
│  ─────────────────   │  ─────────────────────────────────── │
│  📞 +213 5 55 12 34  │  ID | Dates | Status | Price | Paid  │
│  ✉ ahmed@...         │                                      │
│                      |                                      │
│  ─────────────────   │                                      │
│  Stats:              │  Payment History Table               │
│  Total Rentals: 7    │  ─────────────────────────────────── │
│  Total Spent: 35000  │  Date | Amount | Method | Type       │
│  Outstanding: 2000   │                                      │
└──────────────────────┴──────────────────────────────────────┘
```

**API call:** `GET /api/v1/clients/{id}` — returns client + embedded reservations + payments.

**Deliverables:**

- ✅ Client list with search
- ✅ Add/Edit client form with Algerian phone validation
- ✅ Client profile page with history
- ✅ Delete (soft-delete if has reservations)

---

## PHASE 3 — RESERVATION SYSTEM (Week 5–8)

### Priority: CRITICAL | Complexity: Very High

This is the most complex module. Take your time. The multi-step wizard
is the core of the entire app.

### Files to Create — Reservations

```text
ui/views/reservations/
├── reservation_list_view.py     ← main list
├── reservation_wizard.py        ← multi-step creation wizard
├── reservation_detail_view.py   ← full detail page
├── piece_selector_dialog.py     ← step 3: pick available pieces
└── payment_step_widget.py       ← step 4: initial payment
```

### `reservation_list_view.py`

**Header:** "Reservations" + `btn_new_reservation()`.

**Filter bar (below header, horizontal):**

- Status dropdown: All / Confirmed / Picked Up / Returned / Cancelled
- Date range: "From" + "To" date pickers
- Search: client name or reservation ID

**Table columns:**

```text
ID | Client | Pickup | Return | Days | Pieces | Total | Paid | Status | Actions
```

- "Days" column: shows duration. If `status == PickedUp` and today > end_date,
  show `+N days late` in red.
- "Paid" column: shows payment badge (Unpaid/Partial/Paid) with color.
- Row background: red tint for late returns, orange tint for due today.
- Actions: `btn_view()`, `btn_edit()` (only for Confirmed), plus status-action button:
  - Confirmed → "Mark Picked Up" button
  - Picked Up → "Mark Returned" button
  - Returned/Cancelled → no status button

**On status change:** `PATCH /api/v1/reservations/{id}/status` with `{status: "PickedUp"}`.
Show `confirm_delete()`-style dialog before marking Returned (irreversible).

### `reservation_wizard.py`

A `QDialog` with a step indicator at the top and `Back`/`Next`/`Save` buttons.
Use a `QStackedWidget` for the 5 steps.

**Step indicator widget:**

```python
class _StepIndicator(QWidget):
    """Shows numbered circles: ① Client → ② Dates → ③ Pieces → ④ Payment → ⑤ Review"""
```

Active step: filled navy circle. Done steps: filled with checkmark. Future: gray outline.

### Step 1: Client Selection

- Large search bar: type name or phone → debounced `GET /api/v1/clients/search?query=`
- Results shown as clickable cards (name + phone + last rental date)
- "Add New Client" button at bottom → opens `ClientFormDialog`, on save returns
  and auto-selects the newly created client
- Selected client shown in a confirmation strip: "✓ Ahmed Ben Ali (+213...)"
- Next button disabled until client selected

### Step 2: Date Selection

- Two `QDateEdit` widgets side by side: Pickup Date | Return Date
- Return Date auto-updates to Pickup + 1 day minimum
- Duration label: "3 days" auto-calculated
- Validation: return >= pickup
- Next button disabled until both dates valid

### Step 3: Piece Selection

This is the most complex step.

**API call:** `GET /api/v1/availability?start={date}&end={date}`
Returns list of available pieces, grouped by series + size.

**Layout:**

```text
┌────────────────────────────────────────────────────────────┐
│ Filter: [All Sizes ▼]  [All Series ▼]  [Type: All ▼]       │
├──────────────────────────────┬─────────────────────────────┤
│  Available Pieces            │  Selected Pieces (cart)     │
│  ─────────────────────────── │  ─────────────────────────  │
│  Series 1 — Classic Navy     │  s1v48  (Vest, size 48)  ✕  │
│    s1v48 ✓Exact  [Add]       │  s1p48  (Pants, 95cm)    ✕  │
│    s1p48 ✓Exact  [Add]       │                             │
│    s1j48 ✓Exact  [Add]       │  Total pieces: 2            │
│  ─────────────────────────── │                             │
│  Series 2 — Luxury Black     │                             │
│    s2v48 ✓Exact  [Add]       │                             │
│    s2p48 ≈Close  [Add]       │                             │
└──────────────────────────────┴─────────────────────────────┘
```

**Pants length matching display:**

- When a pants piece is shown, display its priority tier:
  - `✓ Exact (95cm)` — green
  - `≈ Close (93cm, ±2cm)` — blue
  - `↓ Can shorten (100cm)` — orange
  - `⚠ Unmodified (120cm)` — red
- Sort by priority automatically (Exact first)

**Pants length input:**

A small `QSpinBox` above the piece list: "Client's needed pants length (cm)".
When filled, the matching algorithm re-sorts the pants pieces.

**Next button disabled** until at least 1 piece selected.

### Step 4: Payment

- Summary box: pieces selected, total price field (editable `QDoubleSpinBox`)
- "Record advance payment?" toggle checkbox
- If checked: show amount + method (Cash / Mobile Transfer) fields
- Payment is optional at this step — can skip

### Step 5: Review & Confirm

Full summary read-only view:

- Client name + phone
- Dates + duration
- Pieces (list with IDs)
- Total price
- Payment recorded (or "None")
- "Confirm & Create" button → `POST /api/v1/reservations`

**On success:** Close wizard, navigate to the new reservation's detail view.
Show a success toast/banner: "Reservation #234 created."

### `reservation_detail_view.py`

Full page shown when user clicks View on a reservation.

**Layout:**

```text
┌───────────────────────────────────────────────────────────────┐
│ [← Back] Reservation #234  [Edit] [Print]  Status: Confirmed│
├──────────────────┬────────────────────────────────────────────┤
│ Client           │ Pieces                                     │
│ Ahmed Ben Ali    │ s1v48 — Vest, Size 48    [Condition: Good] │
│ +213 555...      │ s1p48 — Pants, Size 48   [Condition: Good  │
│                  │ s1j48 — Jacket, Size 48  [Condition: Good] │
├──────────────────┼────────────────────────────────────────────┤
│ Dates            │ Payments                                   │
│ Pickup: Mar 10   │ Total:     5,000 DZD                       │
│ Return: Mar 12   │ Paid:      3,000 DZD  (60%)                │
│ Duration: 3 days │ Remaining: 2,000 DZD  [Record Payment]     │
├──────────────────┴────────────────────────────────────────────┤
│ [Mark Picked Up]  [Mark Returned]  [Cancel Reservation]       │
└───────────────────────────────────────────────────────────────┘
```

**Payment section:**

- Show paid amount as a colored progress bar (0–100%)
- Payment status badge: Unpaid (red) / Partial (orange) / Paid (green)
- "Record Payment" button → opens inline payment form

**On "Mark Returned":**
Show confirmation dialog: "This will return all pieces and send them to cleaning."
On confirm: `PATCH /api/v1/reservations/{id}/status` with `Returned`.
The backend auto-creates cleaning queue entries.

**Deliverables:**

- ✅ Reservation list with filters and status color coding
- ✅ 5-step creation wizard
- ✅ Pants length matching display in piece selector
- ✅ Reservation detail view with payment progress
- ✅ Status transitions (Confirmed → Picked Up → Returned)

---

## PHASE 4 — PAYMENTS (Week 9–10)

### Priority: HIGH | Complexity: Medium — Payments

### Files to Create — Payments

```text
ui/views/payments/
├── payment_list_view.py       ← global payment ledger
└── record_payment_dialog.py   ← quick payment dialog
```

### `payment_list_view.py`

**Header:** "Payments" + Export button (later).

**Filters:**

- Date range
- Payment method (All / Cash / Mobile Transfer)
- Payment type (All / Advance / Remaining / Full)

**Table columns:**

```text
ID | Date | Client | Reservation | Amount (DZD) | Method | Type
```

**Summary bar below table:** "Total shown: 125,000 DZD" — recalculates
when filters change.

### `record_payment_dialog.py`

Small focused dialog. Can be opened from:

- Reservation detail view ("Record Payment" button)
- Reservation list view (via action button)

**Fields:**

- Reservation selector (pre-filled if opened from detail)
- Shows: Total / Already Paid / Remaining (auto-calculated, read-only)
- Amount (DZD) — `QDoubleSpinBox`, max = remaining balance
- Payment type: Advance / Remaining / Full (auto-suggested based on balance)
- Payment method: Cash / Mobile Transfer (radio buttons)
- Notes — optional `QLineEdit`

**On save:** `POST /api/v1/payments`. Update the reservation detail view if open.

**Deliverables:**

- ✅ Payment ledger with filters
- ✅ Record payment dialog with balance calculation
- ✅ Payment status (Unpaid/Partial/Paid) visible on reservations

---

## PHASE 5 — CLEANING QUEUE (Week 11)

### Priority: MEDIUM | Complexity: Low

### Files to Create — Cleaning

```text
ui/views/cleaning/
└── cleaning_view.py           ← queue + history tabs
```

### `cleaning_view.py`

Two tabs: "In Progress" and "Completed".

**In Progress tab:**

Table columns:

```text
Piece ID | Series | Size | Type | Started | Expected Ready | Time Left | Status | Actions
```

- "Time Left" column: countdown. If overdue, show "Overdue X hours" in red.
- "Status" column: badge — In Progress (orange) / Ready (green)
- Actions: "Mark Ready" button, "Extend (+Xh)" button, "Mark Damaged" button

**Auto-refresh:** `QTimer` every 60 seconds. Re-fetch `GET /api/v1/cleaning/queue`.

**"Mark Ready Early":** `PATCH /api/v1/cleaning/{id}/complete`
Moves piece from In Progress to Completed tab instantly.

**"Mark Damaged":** Opens a small `QDialog` with a notes field.
Calls `PATCH /api/v1/pieces/{id}/condition` with `{condition: "Damaged", notes: "..."}`.
Removes piece from cleaning queue.

**Completed tab:**

Table of all completed cleanings with date, duration, piece ID.
Filter by date range.

**Deliverables:**

- ✅ Active cleaning queue with time countdown
- ✅ Manual overrides (ready early, extend, damaged)
- ✅ Auto-refresh
- ✅ Cleaning history

---

## PHASE 6 — INVENTORY SERIES DETAIL (Week 12)

### Priority: MEDIUM | Complexity: Medium

The inventory list view is done. This phase adds the drill-down.

### Files to Create — Inventory Detail

```text
ui/views/inventory/
├── series_detail_view.py      ← individual series page
└── piece_detail_dialog.py     ← single piece popup
```

### `series_detail_view.py`

Opened when user clicks "Details" on a series in `InventoryView`.

**Layout:**

```text
┌────────────────────────────────────────────────────────────┐
│ [← Back]  Classic Navy Blue  [Edit] [Delete]               │
├──────────────────────┬─────────────────────────────────────┤
│  [Photo]             │  Type: 3-piece                      │
│                      │  Color: Navy Blue                   │
│                      │  Sizes: 46 → 58                     │
│                      │  Total pieces: 18                   │
│                      │  Available: 12 | Rented: 4 | ...    │
├──────────────────────┴─────────────────────────────────────┤
│  Pieces                                   [Filter by size] │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ s1v46 | Vest | 46 | Good | Available | —            │   │
│  │ s1p46 | Pants | 46 | 95cm | Good | Available | —    │   │
│  │ s1j46 | Jacket | 46 | Good | Rented | Mar 10-12     │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────┘
```

**Piece table columns:**

```text
Display ID | Type | Size | Length (pants only) | Condition | Status | Current Reservation
```

- Status badge: Available / Reserved / Rented / Cleaning / Damaged
- Clicking piece row opens `PieceDetailDialog`
- Pants rows show editable length field (pencil icon → edit inline → `PATCH /api/v1/pieces/{id}/length`)

### `piece_detail_dialog.py`

Small dialog (not full page). Shows:

- Piece ID, type, size, condition
- Current status and if rented: who has it, return date
- For pants: current length with an "Update Length" button
- Condition dropdown (Good / Fair / Damaged / Lost) with Save
- Rental history (last 5 entries)

**Deliverables:**

- ✅ Series detail page with all pieces
- ✅ Pants length editing
- ✅ Piece condition updating
- ✅ Piece rental history

---

## PHASE 7 — REPORTS (Week 13–14)

### Priority: MEDIUM | Complexity: Medium — Reports

### Files to Create — Reports

```text
ui/views/reports/
├── reports_view.py            ← tabbed report container
└── report_widgets.py          ← reusable chart/table components
```

### `reports_view.py`

5 tabs, each a self-contained report. All reports have a "date range" filter
at the top and an "Export to Excel" button.

#### Tab 1 — Revenue Report

- Stat cards: This Month / Last Month / This Year
- Table: Date | Reservations | Revenue | Paid | Outstanding
- Chart: Bar chart of daily revenue (use `matplotlib` embedded in `FigureCanvas`)

#### Tab 2 — Reservations Report

- Filters: Status, date range, client
- Table: Full reservation list (same columns as reservation list view)
- Summary: Count by status

#### Tab 3 — Inventory Utilization

- Table: Series | Total Pieces | Times Rented | Utilization % | Last Rented
- Sort by utilization (highest → lowest shows most popular)
- Most-rented series highlighted

#### Tab 4 — Client Activity

- Table: Client | Total Rentals | Total Spent | Avg Duration | Last Rental | Status
- "Top clients" sorted by revenue

#### Tab 5 — Pants Length Report

- Table: Piece ID | Current Length | Original (120cm) | Times Modified
- Summary: Most common length, count of unmodified pants
- Useful for planning inventory purchases

**Chart implementation:**

```python
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

class RevenueChart(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        fig = Figure(figsize=(8, 3), facecolor="#F5F7FA")
        self.axes = fig.add_subplot(111)
        super().__init__(fig)

    def plot(self, dates: list[str], amounts: list[float]):
        self.axes.clear()
        self.axes.bar(dates, amounts, color="#1C2C55")
        # ... styling
        self.draw()
```

**Export:**

```python
import openpyxl
# Write table data to .xlsx, save to user-chosen path via QFileDialog
```

**Deliverables:**

- ✅ Revenue report with chart
- ✅ Reservation report with filters
- ✅ Inventory utilization ranking
- ✅ Client activity report
- ✅ Pants length distribution
- ✅ Excel export for all reports

---

## PHASE 8 — SETTINGS (Week 15)

### Priority: LOW | Complexity: Low

### Files to Create — Settings

```text
ui/views/settings/
└── settings_view.py           ← settings page
```

### `settings_view.py`

Use a left-tab sidebar + right content panel pattern.

#### Tab 1 — Business

- Business Name (`QLineEdit`)
- Cleaning Duration (hours, `QSpinBox`, default 24)
- Size Ranges: Regular (44–58), Big (58–66) — allow customization

#### Tab 2 — Authentication

- Auth mode: PIN (4-digit) or Password
- Change PIN / Change Password button → small dialog

#### Tab 3 — Backup & Restore

- Last backup date shown
- "Backup Now" button → `POST /api/v1/backup` → saves to user-chosen folder
- "Restore from Backup" button → `QFileDialog` to pick .zip →
  warning dialog: "This will replace all data!" → `POST /api/v1/restore`
- Auto-backup toggle + frequency (Daily / Weekly)

#### Tab 4 — About

- App version, database path, total records count

**All settings saved with `PUT /api/v1/settings`.**

**Deliverables:**

- ✅ Business settings configurable
- ✅ PIN/Password auth configurable
- ✅ Manual backup/restore functional
- ✅ Cleaning duration configurable

---

## 🔔 NOTIFICATION SYSTEM (Built progressively across phases)

This is NOT a separate phase — notifications are wired in as you build each
module. Here is the complete list of what triggers notifications and how to
implement them.

### Architecture

Use a simple `QTimer`-based poller. No external scheduler needed.

```python
# In MainWindow.__init__:
self._notif_timer = QTimer(self)
self._notif_timer.timeout.connect(self._check_notifications)
self._notif_timer.start(60_000)  # every 60 seconds

def _check_notifications(self):
    # Check late returns, overdue payments, cleaning completions
    # Update the notification bell badge count
    pass
```

The `_NotificationBell` in `top_bar.py` already has `set_count(n)` and
`count()` methods — use them.

### What Triggers Notifications

| Trigger          | When                                                | Bell Color | Action             |
| ---------------- | --------------------------------------------------- | ---------- | ------------------ |
| Late return      | `status == PickedUp AND today > end_date`           | Red        | "View Reservation" |
| Overdue payment  | `remaining > 0 AND end_date < today`                | Red        | "Record Payment"   |
| Pickup today     | `status == Confirmed AND start_date == today`       | Orange     | "View Reservation" |
| Return due today | `status == PickedUp AND end_date == today`          | Orange     | "View Reservation" |
| Cleaning ready   | `expected_ready_time <= now AND completed == False` | Blue       | "View Queue"       |

### Notification Dropdown

When user clicks the bell, show a `QMenu`-style popup (or `QDialog`)
listing unread alerts. Each item has the alert text and a quick action button.
Clicking the item navigates to the relevant view and closes the popup.

### Dashboard Alerts Panel

The right column in the dashboard (Phase 1) IS the notification panel.
It shows the same data. No separate notification center page is needed —
the dashboard alerts + the bell badge cover all use cases for an offline
single-user app. The elaborate "Notification Center" page from the old plan
is **deferred** — it adds complexity without proportional value.

---

## 🔗 WIRING VIEWS TO MAIN WINDOW

Every time you build a new view, add it to `main_window.py`'s routing system.
The pattern is:

```python
# In MainWindow (or wherever your central widget stack lives):
def show_view(self, view_name: str, **kwargs):
    match view_name:
        case "dashboard":
            self._stack.setCurrentWidget(self._dashboard)
        case "clients":
            self._stack.setCurrentWidget(self._client_list)
        case "client_detail":
            detail = ClientDetailView(client_id=kwargs["client_id"], parent=self)
            self._stack.addWidget(detail)
            self._stack.setCurrentWidget(detail)
        # etc.
```

**Navigation signals to connect for each module:**

```python
# After building client_list_view:
self._client_list.open_client.connect(
    lambda cid: self.show_view("client_detail", client_id=cid))

# After building reservation_list:
self._reservation_list.open_reservation.connect(
    lambda rid: self.show_view("reservation_detail", reservation_id=rid))

# After building inventory_view (already in place):
self._inventory_view.open_series_details.connect(
    lambda sid: self.show_view("series_detail", series_id=sid))
```

---

## 📦 DEPENDENCIES

Add these to `requirements.txt` (frontend additions only):

```txt
# Already should be present
PyQt6>=6.5.0
qtawesome>=1.2.0
requests>=2.31.0        # For API calls (if not using httpx)

# Add now
matplotlib>=3.8.0       # Charts in reports
openpyxl>=3.1.0         # Excel export
Pillow>=10.0.0          # Image handling for costume photos
python-dateutil>=2.8.2  # Better date parsing/formatting
```

**Do NOT add:** `APScheduler`, `playsound`, `PyQt6-Multimedia`, Twilio.
The `QTimer`-based approach covers all notification needs for an offline
single-user app without these heavyweight dependencies.

---

## 📋 FULL TASK CHECKLIST

### Phase 1 — Dashboard

- [x] `stat_card.py` widget
- [x] `dashboard_view.py` with 4 stat cards
- [x] Today's reservations table
- [x] Alerts panel (late returns, overdue payments)
- [x] Auto-refresh `QTimer`
- [x] Wire to `main_window.py`

### Phase 2 — Clients

- [x] `client_list_view.py` with search
- [x] `client_form_dialog.py` with phone validation
- [x] `client_detail_view.py` with history
- [x] `open_client` signal → navigate to detail
- [x] Connect `btn_add_client()` to form dialog
- [x] Wire to `main_window.py`

### Phase 3 — Reservations

- [ ] `reservation_list_view.py` with status filters + late row coloring
- [ ] `reservation_wizard.py` — Step 1: client search
- [ ] `reservation_wizard.py` — Step 2: date selection
- [ ] `piece_selector_dialog.py` with pants matching display
- [ ] `reservation_wizard.py` — Step 4: payment step
- [ ] `reservation_wizard.py` — Step 5: review + confirm
- [ ] `reservation_detail_view.py` with payment progress bar
- [ ] Status transition buttons (Confirmed → Picked Up → Returned)
- [ ] Wire to `main_window.py`

### Phase 4 — Payments

- [ ] `payment_list_view.py` with filters
- [ ] `record_payment_dialog.py` with balance display
- [ ] Wire "Record Payment" in reservation detail view
- [ ] Wire to `main_window.py`

### Phase 5 — Cleaning

- [ ] `cleaning_view.py` with In Progress / Completed tabs
- [ ] Auto-refresh timer
- [ ] Mark Ready / Extend / Mark Damaged actions
- [ ] Wire to `main_window.py`

### Phase 6 — Inventory Detail

- [ ] `series_detail_view.py` with pieces table
- [ ] Pants length inline editing
- [ ] `piece_detail_dialog.py`
- [ ] Wire `open_series_details` signal (already exists in `InventoryView`)

### Phase 7 — Reports

- [ ] `reports_view.py` container with tabs
- [ ] Revenue chart (matplotlib)
- [ ] Reservations report
- [ ] Inventory utilization report
- [ ] Client activity report
- [ ] Pants length report
- [ ] Excel export

### Phase 8 — Settings

- [ ] `settings_view.py` with tabbed layout
- [ ] Business settings
- [ ] PIN/password change
- [ ] Backup / Restore
- [ ] Wire to `main_window.py`

### Notification System (ongoing)

- [ ] `QTimer` poller in `MainWindow`
- [ ] Late returns check → bell badge
- [ ] Overdue payments check → bell badge
- [ ] Pickup/return reminders → bell badge
- [ ] Cleaning completions check → bell badge
- [ ] Notification dropdown on bell click

---

## ⏱️ REALISTIC TIMELINE

| Phase | Module                  | Weeks |
| ----- | ----------------------- | ----- |
| 1     | Dashboard               | 1–2   |
| 2     | Client Management       | 3–4   |
| 3     | Reservation System      | 5–8   |
| 4     | Payments                | 9–10  |
| 5     | Cleaning Queue          | 11    |
| 6     | Inventory Series Detail | 12    |
| 7     | Reports                 | 13–14 |
| 8     | Settings                | 15    |
| —     | Bug fixes + polish      | 16    |

**Total: 16 weeks** (4 months). The old plan said 23 weeks — that was
inflated by the full notification center page and features that don't
exist in the backend spec. This timeline is realistic for one front-end
developer.

---

## 🏁 DEFINITION OF DONE

A view is **done** when:

1. All table columns are populated from the API (not hardcoded sample data).
2. All forms validate inputs and show field-level errors.
3. All destructive actions go through `confirm_delete()`.
4. The empty state is handled (no blank white space when there's no data).
5. The view is wired to the sidebar navigation and appears when clicked.
6. No inline stylesheets (all styling goes through `style.qss` or the widget library).
7. No `f"id{len(list) + 1}"` ID generation — IDs come from the API response.

---

**Start with Phase 1 (Dashboard). Get it wired to real API data
before moving to Phase 2. A working dashboard with real numbers is
the best motivator to keep going. 🚀**
