# Vikunja plugin for Albert launcher

Query, filter, complete and quickly add [Vikunja](https://vikunja.io) tasks from
[Albert launcher](https://albertlauncher.github.io/), using Vikunja's REST API
(`/api/v1` — there is no "v2" API, so use your instance's normal base URL).

## Install

1. Copy the `vikunja` folder (this one) into Albert's Python plugin directory:

   ```
   ~/.local/share/albert/python/plugins/vikunja
   ```

   so that `~/.local/share/albert/python/plugins/vikunja/__init__.py` exists.

2. In Albert, open **Settings → Plugins**, make sure the built-in **Python**
   plugin is enabled, then enable **Vikunja** in the list underneath it.

3. Click **Vikunja** in the plugin list to open its settings and fill in:
   - **Vikunja base URL** — e.g. `https://vikunja.example.com` (just the
     instance URL; the plugin appends `/api/v1` itself).
   - **API token** — create one in Vikunja under **Settings → API Tokens**.
     Grant it read/write on tasks, projects and labels.
   - **API token command** — a command that prints the token on stdout, if you
     don't want to store it in Albert's config (see below).
   - **Default project** — which project new tasks go into when you don't
     specify one with `+project`.
   - **Default reminder offset before the due date** — used when you type
     `remindme` without a duration. Defaults to `30m`.
   - **Verify TLS certificate** — turn off only if your instance uses a
     self-signed certificate.

No `metadata.json` is needed — plugin metadata lives in the `md_*` variables
at the top of `__init__.py`.

### Keeping the API token off the disk

A token typed into **API token** is stored by Albert in plaintext. To avoid that,
leave it empty and put a command in **API token command** instead:

```
pass show vikunja
# or
rbw get vikunja
```

The command is run through the shell when the token is first needed, and whatever
it prints on stdout is used as the token. The command **wins over** the **API
token** field, so the two can both be set and the plaintext one is simply ignored.
The token it prints is held in memory only and is never written back to the
config; it is fetched once per session (a failure is not remembered, so unlocking
your password manager and trying again just works).

## Usage

Type `v ` (the trigger, with a trailing space) to start.

**Predefined filters** — shown as a menu when you just type `v `, or jump
straight to one:

- `v today` — tasks due today
- `v overdue` — open tasks past their due date
- `v all` — all open (not-done) tasks

Press **Tab** on a menu entry to drop its keyword into the query, or **Enter**
to open the equivalent view in your browser.

**Fuzzy search** — anything else you type is matched against both the title
and the description of your open tasks, e.g. `v invoice` or a partial/typo'd
word. When nothing matches, the result turns into an add-task preview instead:
**Enter** creates the task with what you typed as its title (the Quick Add
Magic below still applies), rather than opening Vikunja.

**Adding tasks** — type `v add ` followed by the task text, using Vikunja's
Quick Add Magic syntax:

- `+Project` — put the task in a project (quote multi-word names: `+"Home Move"`)
- `*label` — attach a label, repeatable (`*urgent *home`); labels that don't
  exist yet are created automatically, same as in the Vikunja web app
- `!1`–`!5` — priority (5 = DO NOW)
- natural-language due dates: `today`, `tomorrow`, `tonight`, `next monday`,
  `friday`, `this weekend`, `next week`, `next month`, `end of month`,
  `in 3 days`, `in 2 hours`, `in 30 minutes`, explicit dates
  (`23/12/2026`, `23.12.2026`, `2026-12-23`), plus an optional `at 5pm` /
  `at 17:30` time
- wrap the whole text in quotes to turn off all of the above and use it
  literally as the title

As you type, the top result previews exactly what will be created (project,
labels, priority, due date). Press **Enter** on it to create the task; Albert
shows a desktop notification once it's done (or if something went wrong).

If no `+project` is given, the task goes into your configured default
project.

**Reminders** — add `remindme` to a new task, or to a search query to attach a
reminder to an existing task. The offset is relative to the task's due date:

- `v add Call dentist remindme tomorrow` — 30 minutes before the due date by
  default
- `v add Call dentist remindme 1h tomorrow` — 1 hour before the due date
- `v invoice remindme 30m` — search for "invoice", then **Enter** on the result
  to set the reminder

If a task has no due date, the reminder is set relative to now instead (e.g.
`remindme 30m` means 30 minutes from now). Reminders are delivered by Vikunja
(in-app or email, depending on your instance and user settings).

**Acting on a task** — select any task (from a filter or a search) to get:

- **Set reminder** — shown when the query contains `remindme`; keeps any
  existing reminders on the task
- **Mark as done** / **Mark as not done** (toggles)
- **Open in Vikunja** — opens the task in your browser
- **Delete task** — Vikunja soft-deletes for 30 days, so this is recoverable
  from the trash on the server if you change your mind

## Notes and limitations

- "Today" and "overdue" use Vikunja's server-side filter query
  (`due_date`/`now/d` date math), evaluated in the server's own timezone — if
  tasks near midnight look off by an hour or two, that's a timezone mismatch
  between the server and where you are; there's no per-request override wired
  up here.
- Search combines Vikunja's own task search (so it reaches tasks beyond the
  first page) with a local fuzzy pass over your open tasks. Matching is
  case-insensitive and ignores diacritics, so `μαρμαρα` also matches
  `Μάρμαρα` and `cafe` matches `café`.
- "in 3 months" / "in 2 years" use a flat 30-/365-day approximation rather
  than true calendar months/years.
- Marking a task done/not-done re-fetches the task first and sends the whole
  object back — Vikunja's update endpoint replaces the record wholesale, so
  a partial `{"done": true}` body would otherwise wipe the title and other
  fields.
