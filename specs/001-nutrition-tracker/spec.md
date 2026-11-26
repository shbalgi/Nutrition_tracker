# Feature Specification: Nutrition Tracker

**Feature Directory**: `specs/001-nutrition-tracker`

**Created**: 2026-11-26

**Status**: Draft

**Input**: User description: "Python nutrition tracker web application covering daily targets, dishes, daily logging, a daily gauge dashboard, and history dashboards"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Set Up Daily Targets (Priority: P1)

A new user enters their age, sex, weight, height, and goal (lose, maintain, or gain weight). The app calculates daily targets for Calories, Carbs, Protein, Fats, and Water. The user can review these targets and manually edit any of them later.

**Why this priority**: Every other feature compares consumption against targets, so targets are the foundation of the product.

**Independent Test**: Create a profile with known inputs, verify the displayed targets match the documented rules, then edit one target and verify the edited value is kept.

**Acceptance Scenarios**:

1. **Given** a new user with no targets, **When** they enter a valid weight, height, and goal and save, **Then** the app shows a Calories, Carbs, Protein, Fats, and Water target for the day.
2. **Given** calculated targets are shown, **When** the user changes the Protein target to a new value and saves, **Then** the Protein target shows the new value and it is used in all dashboards.
3. **Given** a user with manually edited targets, **When** they change weight, height, or goal, **Then** the app recalculates the targets and asks whether to replace the manually edited values.
4. **Given** a user enters a weight of 0 or a negative height, **When** they try to save, **Then** the app rejects the entry with a message naming the invalid field and keeps the previous values.

---

### User Story 2 - Manage Dishes (Priority: P2)

A user browses a starter list of preconfigured dishes. The user can also add a custom dish or edit a custom dish. Each dish has Carbs, Protein, and Fats values and a measurement basis: grams, cups, or number of pieces.

**Why this priority**: Dishes are required before any meal can be logged, but the starter list gives value immediately without custom input.

**Independent Test**: Open the dish list, confirm starter dishes are present, add a custom dish, edit it, and confirm the changes appear in the list.

**Acceptance Scenarios**:

1. **Given** a new user, **When** they open the dish list, **Then** at least 15 preconfigured dishes are shown, each with its nutrition values and measurement basis.
2. **Given** the dish form, **When** the user adds a custom dish named "Oatmeal" with 27 g carbs, 5 g protein, and 3 g fats per 1 cup, **Then** the dish appears in the list with those values and unit "cup".
3. **Given** a custom dish, **When** the user edits its protein value, **Then** the new value is saved and future meal entries use it. Existing logged meals keep the values they were logged with.
4. **Given** the dish form, **When** the user leaves the name empty or enters negative carbs, **Then** the form shows a clear error for each invalid field and does not save.

---

### User Story 3 - Log Meals and Water Throughout the Day (Priority: P3)

A user adds, edits, or deletes meal entries and water logs several times a day. A meal entry is a dish, a unit, and a quantity. Nutrition for each entry is calculated automatically.

**Why this priority**: Logging is the daily activity that produces the data shown in dashboards.

**Independent Test**: Log three meals and two water entries for today, edit one meal quantity, delete one water entry, and verify the day's totals.

**Acceptance Scenarios**:

1. **Given** a user on today's log, **When** they add 2 pieces of "Boiled Egg" (a dish with 1 g carbs, 6 g protein, 5 g fats per piece), **Then** the entry shows 2 pieces, 12 g protein, and the correct calories, and today's totals increase accordingly.
2. **Given** an existing meal entry, **When** the user changes the quantity from 1 cup to 2 cups, **Then** the entry's nutrition and today's totals are recalculated.
3. **Given** an existing meal entry, **When** the user deletes it, **Then** it is removed and today's totals decrease by its values.
4. **Given** a user on today's log, **When** they add 250 ml of water twice, **Then** both water logs are listed and today's water total is 500 ml.
5. **Given** a meal entry with a quantity of 0 or a blank quantity, **When** the user saves, **Then** the app rejects it with a message naming the quantity field.

---

### User Story 4 - View Today's Gauge Dashboard (Priority: P4)

A user opens the dashboard and sees gauge meters comparing today's consumed amount with the target for Calories, Carbs, Protein, Fats, and Water. "Today" is based on the user's local timezone.

**Why this priority**: The gauges give the at-a-glance answer to "how am I doing today?"

**Independent Test**: Set known targets, log known amounts, and verify each gauge shows the correct percentage and state.

**Acceptance Scenarios**:

1. **Given** a Protein target of 100 g and 60 g consumed today, **When** the user opens the dashboard, **Then** the Protein gauge shows 60% of target.
2. **Given** a Calories target of 2000 and 2300 consumed, **When** the dashboard is shown, **Then** the Calories gauge shows 115% and is marked as over target.
3. **Given** no entries logged today, **When** the dashboard is shown, **Then** every gauge shows 0% and the consumed values show 0.
4. **Given** a user in a timezone where it is already the next day locally, **When** they log a meal, **Then** that meal counts toward the new local date and not the previous date.

---

### User Story 5 - View Monthly, Quarterly, and Yearly History (Priority: P5)

A user views progress charts that summarize past consumption for Monthly, Quarterly, and Yearly periods.

**Why this priority**: History shows trends over time and is valuable once the daily features are in use.

**Independent Test**: Seed several days of logged data across two months and verify each period view shows the correct summary.

**Acceptance Scenarios**:

1. **Given** logged data for the current month, **When** the user selects Monthly, **Then** a chart shows the daily average of each tracked nutrient for each day of the month that has logs.
2. **Given** logged data across a quarter, **When** the user selects Quarterly, **Then** the page shows five graphs, one per nutrient, each with two shaded lines for each day in that quarter: the daily target and the daily actual intake, drawn together for comparison.
3. **Given** logged data across a year, **When** the user selects Yearly, **Then** the page shows the same five graphs with target and actual shaded lines for each day in that year.
5. **Given** a target was changed on a later date, **When** the user views an earlier period, **Then** each earlier day still shows the target that was in effect on that day.
4. **Given** a period with no logged data, **When** the user views it, **Then** the chart shows an empty-state message instead of zero-value lines.

---

### Edge Cases

- What happens when a user enters a weight or height that is extremely high or low (for example, a height of 1 in or a weight of 1000 lb)? The app rejects values outside a documented plausible range with a clear message.
- How does the app handle a day where total Calories exceed the target by more than 100%? The gauge shows the true percentage and the over-target state; it does not cap the value.
- What happens when a target is set to 0 for a nutrient? Its gauge shows "no target set" instead of dividing by zero.
- How are logs handled when the user changes timezone (for example, while traveling)? Each log keeps the local date it was recorded on; "today" follows the timezone currently set on the user's profile.
- What happens when a dish used in past meal entries is edited or deleted? Past entries keep their recorded nutrition values; deleting a dish archives it and hides it from new selection.
- What happens when a quantity in cups or pieces is entered as a fraction (for example, 0.5 cup)? Fractional quantities are accepted for cups and grams; pieces must be whole numbers greater than 0 unless the dish defines fractional pieces.
- What happens when the user logs many entries in one day (for example, 30 or more)? All entries remain visible and totals stay accurate.
- What happens when a user opens history with no data at all? The app shows the empty-state message for each period.
- What happens when two users use the same device? Each user sees only their own targets, dishes, logs, and history.

## Requirements *(mandatory)*

### Functional Requirements

**Account and Access**

- **FR-001**: Users MUST sign in with an email address and password before viewing or changing any targets, dishes, logs, or history. Passwords MUST be stored only as salted hashes.
- **FR-002**: Users MUST only see and change their own targets, custom dishes, logs, and history. Requests for another user's data MUST show a "not found" result.

**Targets**

- **FR-003**: The app MUST calculate daily targets for Calories, Carbs, Protein, Fats, and Water from the user's age, sex, weight, height, and goal (lose, maintain, or gain weight). For lose weight, the calorie target MUST be the maintenance estimate minus 500 kcal per day. For gain weight, it MUST be the maintenance estimate plus 500 kcal per day. For maintain, it MUST equal the maintenance estimate.
- **FR-004**: The app MUST allow users to manually edit any calculated target, and the edited value MUST be used everywhere targets appear.
- **FR-005**: The app MUST accept weight in pounds (lb) and height in inches (in). It MUST reject values that are empty, non-numeric, zero, negative, or outside a documented plausible range, and MUST name the invalid field in the message.
- **FR-005a**: The app MUST accept age as a whole number of years and sex from the options the app offers. It MUST reject a missing or implausible age and MUST name the invalid field in the message.
- **FR-006**: The app MUST show a user-facing message and keep existing values when a target update fails validation.

**Dishes**

- **FR-007**: The app MUST provide a starter list of at least 15 preconfigured dishes, each with Carbs, Protein, Fats, and a measurement basis.
- **FR-008**: Users MUST be able to add, edit, and remove custom dishes. Each dish MUST have a name, Carbs, Protein, Fats, and a measurement basis of grams, cups, or number of pieces.
- **FR-009**: The app MUST reject a dish with an empty name, a missing nutrient value, or a negative nutrient value, and MUST show an error for each invalid field.
- **FR-010**: Editing a dish MUST NOT change nutrition values of meal entries already logged. Deleting a custom dish MUST archive it: it is hidden from new meal entries, and existing entries keep their recorded values.

**Daily Logging**

- **FR-011**: Users MUST be able to add a meal entry by choosing a dish, a unit, and a quantity. The unit MUST be one of the dish's allowed measurement bases.
- **FR-012**: Users MUST be able to edit and delete meal entries for any day they own.
- **FR-013**: The app MUST calculate each meal entry's Calories, Carbs, Protein, and Fats automatically from the dish values and quantity.
- **FR-014**: Calories MUST be calculated as 4 kcal per gram of Carbs, 4 kcal per gram of Protein, and 9 kcal per gram of Fats.
- **FR-015**: Users MUST be able to add, edit, and delete water logs in milliliters, with multiple logs per day.
- **FR-016**: The app MUST reject quantities that are empty, zero, or negative, and MUST name the quantity field in the message.
- **FR-017**: Daily totals MUST update immediately after any meal or water log is added, edited, or deleted.

**Daily Gauge Dashboard**

- **FR-018**: The dashboard MUST show a gauge for each of Calories, Carbs, Protein, Fats, and Water, displaying consumed amount, target amount, and percentage of target.
- **FR-019**: The app MUST define "today" using the user's local timezone and MUST assign each log to the local date on which it was recorded.
- **FR-020**: When consumed amount exceeds target, the gauge MUST show the true percentage and an over-target indicator.
- **FR-021**: When a target is 0 or missing, the gauge MUST show "no target set" instead of a percentage.

**History Dashboards**

- **FR-022**: The app MUST provide history views for Monthly, Quarterly, and Yearly periods.
- **FR-023**: Monthly views MUST show daily values for each tracked nutrient for days that have logs.
- **FR-024**: Monthly, Quarterly, and Yearly views MUST show graphs instead of tables: five graphs, one per nutrient (Calories, Carbs, Protein, Fat, and Water). Each graph shows the target and the actual as shaded lines on the same axes, with one point per calendar day in the period. Days after today are not plotted. Days with no logs count as zero.
- **FR-029**: Each day's target MUST be the target that was in effect on that day. A target change applies from the day it was saved onward and does not rewrite earlier days in history. Days before the first recorded target use the earliest recorded target.
- **FR-025**: Periods with no logged data MUST show an empty-state message.

**Usability**

- **FR-026**: All screens MUST be usable on phone-sized and desktop-sized screens.
- **FR-027**: Every error message MUST be shown in plain language and MUST NOT expose internal details.
- **FR-028**: Users MUST be able to delete their account. Deletion MUST permanently remove the account and all its targets, custom dishes, meal entries, and water logs at once, and MUST NOT leave any of that data reachable.

### Key Entities *(include if feature involves data)*

- **User**: A person who signs in. Owns one profile, its targets, custom dishes, and logs. Holds a timezone setting.
- **Profile and Targets**: The user's age, sex, weight, height, goal, and the daily targets for Calories, Carbs, Protein, Fats, and Water, each marked as calculated or manually edited.
- **Dish**: A food item with a name, Carbs, Protein, Fats, and a measurement basis. Either a starter dish or a custom dish owned by one user.
- **Meal Entry**: One logged serving of a dish with a unit, a quantity, the calculated nutrition values, the local date, and a time of day.
- **Water Log**: One logged water amount in milliliters with the local date and time.
- **Daily Summary**: The computed totals for a local date across all of the user's meal entries and water logs, used by the gauges and history views.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new user can enter their details and see all five daily targets in under 2 minutes.
- **SC-002**: A user can log a meal, with nutrition calculated automatically, in under 30 seconds.
- **SC-003**: 95% of users who log a meal see the updated gauge values on the dashboard without reloading the page.
- **SC-004**: 100% of gauge percentages match the documented calculation for the sample data used in acceptance testing.
- **SC-005**: 100% of invalid inputs (for example, zero or negative quantities and missing required fields) are rejected with a message that names the invalid field.
- **SC-006**: In acceptance testing, no user can view or change another user's data.
- **SC-007**: Users can view Monthly, Quarterly, and Yearly history for any period with data in under 3 seconds.
- **SC-008**: 90% of first-time users successfully log their first meal without help.

## Assumptions

- Calorie targets use one documented estimation method for all users, based on age, sex, weight, height, and goal.
- Weight and height are entered in pounds and inches only; this version does not offer metric entry.
- Water logs are recorded in milliliters, as stated in FR-015. This is an assumption, since the unit choice covered only weight and height.
- Macronutrient targets are derived from the calculated Calories using a standard split that depends on the chosen goal; the exact split is documented for users.
- Water target is calculated from body weight using a standard per-kilogram guideline.
- Each user's local timezone is set in their profile and is used for all date-based calculations.
- The starter dish list is provided by the product, and its nutrition values are treated as reference values rather than medical advice.
- Users access the app through a web browser on a phone or desktop; native mobile apps are out of scope for this version.
- Exporting data, barcode scanning, social features, reminders, and medical integrations are out of scope for this version.
- Users are responsible for the accuracy of their custom dish values.

## Clarifications

### Session 2026-11-26

- Q: Calorie target inputs? → A: Collect age and sex in addition to weight, height, and goal (FR-003, FR-005a).
- Q: Weight and height units? → A: Imperial only (pounds and inches) (FR-005).
- Q: How should users sign in? → A: Email and password (FR-001).
- Q: Calorie change for lose or gain goals? → A: Subtract or add 500 kcal per day (FR-003).
- Q: Deleting a dish used in past entries? → A: Archive it; past entries unchanged (FR-010).
- Q: Data handling when an account is deleted? → A: Permanently delete all data right away (FR-028).
