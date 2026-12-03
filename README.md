# Event Attachments

A generic EarthRanger workflow that downloads **every file attached to events**: photos, documents, audio and video, every type EarthRanger accepts. It covers a chosen period, sorts the files into **shareable folders** (one per event, nested by the chosen groupers), and shows them on a dashboard with one card per event. An optional **Photographic Annex** (Word `.docx`) presents each event's photos as numbered figures, e.g. for ICMBio's *Anexo – Registro Fotográfico*.

Nothing in it is partner-specific. You choose which events to include (time range, event types, event states) and which kinds of file to download, optionally **group** them into separate views, and optionally **link them to patrols**. Labels come in English, Portuguese or Spanish. Branding is set through parameters: organization, title, logo and intro text.

## Grouping

**Group by** uses the standard ecoscope groupers:

| Group by | Result |
|---|---|
| Nothing (default) | One view and one report. All records form a single sequence, ordered by event time: oldest first or newest first (**Sort Order**). |
| **Event Type**, **Event Category**, **Event State**, **Priority** or **Reported By** | One dashboard view per value. Each view has its own stat cards, table and report. |
| **Location** (a spatial grouper) | One view per zone of the chosen EarthRanger spatial feature group. Events outside every zone are left out. |
| A **time** grouper (the core options: Year, Month, Year and Month, Day of the week, …) | One view per period, based on event time |
| A combination, e.g. Event Type + Month | One view per combination, e.g. "Caça · Junho" |

Each view's records restart at Record 01 / Figure 1. A report's cover subtitle carries the group, e.g. "Caça · Junho · 1 de maio de 2026 – 30 de junho de 2026". Month and weekday names follow the chosen language; the platform itself always produces them in English.

When a grouper is set but the period has no records, there's nothing to split, so the run produces no views and no report. Without a grouper, an empty selection still produces a dashboard and report with a "no records" note.

## Folders

The downloaded files are moved into a folder tree that follows Group by, with an `event.txt` (event ID, date and time, classification, coordinates, details, patrol and leg, file list) in each event folder:

```
attachments/
  <grouper 1 value>/<grouper 2 value>/…/<event serial>/NN_<file name>
```

With no grouper there is one folder per event (`attachments/4821/`). Blank values go in a "Not set" folder. With **Link to Patrol**, a last level `Patrol N` (or `Not linked to patrol`) holds the event folders; the leg is written in `event.txt`. **Create Zip File** (on by default) adds `attachments.zip` to the Files tab. With it off, each view's attachment files are listed in the Files tab instead.

## Link to Patrol

Off by default. When on, every event is still included, but the dashboard groups the patrol events by patrol, then by leg, followed by a "Not linked to patrol" section:

- patrol header: `Patrol N` (with its type when all legs share one), leader, start → end, number of legs;
- a patrol with several legs shows one block per leg with events, in time order (`Leg 2 · Foot · 22:03–22:58 · 1 event · 2 photos`); ER lists legs in creation order, so they are renumbered by start time;
- record and figure numbers restart at 01 in each block; the dashboard shows the number alone (01), the Word annex "Record 01 – Caça".

Patrols of any state (active ones included) that overlap the time range are fetched. An event listed on two legs is shown under the first. Patrol-level files are not downloaded: they are not linked to events.

The Photographic Annex follows the same order and numbering. Each patrol opens with a band at the top of its first record's page (patrol number, type, leader, date, time, events and photos; a legs line when it has several legs); "Not linked to patrol" opens with a title-only grey band. The cover's last two numbers become Events on patrol and Patrols. The layout lives in the template, added by `scripts/add_patrol_layout.py`.

## Dashboard

| Widget | Shows |
|---|---|
| Attachments | Number of downloaded files of every kind |
| Events with Attachments | Number of events that have at least one file |
| Attachment Records | One card per event: record number, event type and ID; event ID, date and time, classification (Category › Type), coordinates (decimal and DMS) and optionally the event details; a grid of its photos (click one to enlarge it); and its other attachments as chips coloured by kind. |
| Photos | Number of photos (figures). Only on the dashboard when Photos are among the attachment types. |

Clicking a document or audio chip downloads the file: it is embedded in the dashboard, up to 5 MB per file and 10 MB per widget, in display order, stopping at the first file that doesn't fit. Videos are never embedded. Other chips explain on click that the file is in the Files tab. Shared dashboards (Ecoscope's guest view) block downloads, so there the chips say to open the dashboard in Ecoscope.

## Photographic Annex (.docx)

Optional (**Generate Word Document**). The section shows only when File Types is empty or includes Photos, and the run skips the annex otherwise. The form rule is added to the compiled `rjsf.json` by `dev/add_root_rules.py` after every compile, since wt-compiler can't emit form-root rules yet. Modelled on ICMBio's *Anexo Fotográfico SMART*:

- **Cover page**: optional logo and organization, title, reporting period, intro paragraph, the generation date, and a strip of totals (events, photographs, events with photos, event types). If nothing matches the filters, it says so.
- **One record per event**, each on a new page:
  - heading (`Record 03 – Hunting`);
  - info table: Event ID, Date and time, Classification, Coordinates, optionally Details;
  - the photos, two per row, each captioned `Figure N. Photographic record of event …`. Figure numbers run on across the whole annex. An event without photos says so.

Photos are rotated using their EXIF orientation and downscaled before embedding, so the file stays a size you can email. The layout lives in `resources/templates/photo_records_annex_template.docx`, a [docxtpl](https://docxtpl.readthedocs.io/) template. The `.docx` is the source of truth: `scripts/build_photo_records_template.py` produced the first version and `scripts/add_patrol_layout.py` added the patrol bands, but the cover was edited by hand after that, so rerunning the scripts gives an older layout. To restyle it, edit the `.docx` in Word and keep the `{{ }}` / `{% %}` tags, or point the **Template** parameter at your own `.docx` that uses the same context keys (built in `generate_photo_records_report` in ext-wd's `_photo_records.py`).

Also written to the results folder:
- `<hash>_<file name>[_<group>].docx`: one annex per view, e.g. `d71d26_photographic_annex.docx` or `1b5bd8_photographic_annex_Caça_Junho.docx`;
- `attachment_records.csv`: one row per file (`kind` = image / document / audio / video / other; `figure_no` empty for non-figures; patrol and leg columns when linked), covering all views;
- `attachments/…` and `attachments.zip`: the files, see [Folders](#folders).

### Files tab (ecoscope desktop)

`<hash>` is the first 6 hex characters of `sha256` of the view's key, e.g. `{"event_type": "Caça"}`. With no grouper the key is `{"All": "True"}` → `d71d26`. This is the same convention APN and Eden use, and the desktop app strips the prefix from the displayed name.

Since ecoscope-desktop `3bb4587d`, a file appears in a run's **Files** tab only if it is declared in `result.json`; the old file-name-only rule covered just `.csv`/`.parquet` files. So each report is also declared on its own view, and the CSV on every view: `create_files_single_view` → `gather_dashboard(files=...)`.

## Parameters

In form order:

| Section | Parameter | Notes |
|---|---|---|
| | Data Source | EarthRanger connection |
| | Time Range | Reporting period. Event times are shown in its timezone. |
| | Group by | Optional. An event field, a time grouper and/or Location (see [Grouping](#grouping)). Each grouper adds a folder level. |
| Events | Event Types | EarthRanger event type picker. Leave empty for all types |
| | Link to Patrol | Off by default. Group events by patrol and leg (see [Link to Patrol](#link-to-patrol)) |
| | Event States (advanced) | Leave empty for all states |
| Attachments | File Types | Multi-select list: Photos, Documents, Audio, Video (see [File types](#file-types)). Photos by default. Empty downloads everything, videos included. |
| | Language | English / Português / Español, for the dashboard, `event.txt` files, translated month and weekday folder names, and the Word document. Names and values from EarthRanger stay as they are in ER. |
| | Photo Size (advanced) | Original (default), Extra Large (1920 px) or Large (800 px). Only jpg/png/gif/tif have resized copies; every other file is downloaded as the original. |
| | Dashboard Photo Size (advanced) | Default 800 px, range 200–1600. Also the size of a photo enlarged by clicking it. |
| | Sort Order (advanced) | Ascending (default): earliest event is Record 01. Descending, as in the ICMBio reference. |
| | Include Event Details (advanced) | Lists the filled-in event form fields in each record |
| | Create Zip File (advanced) | On by default: the Files tab lists one `attachments.zip`. Off: it lists each view's attachment files instead. |
| Photographic Annex | Generate Word Document | Off by default. Reveals Report Title, Subtitle, Organization, Logo and Introduction (blank title and intro use the default text for the chosen language; a blank subtitle shows the group and period). The section shows only when File Types is empty or includes Photos. |
| | File Name, Template (advanced) | Output file name (`photographic_annex`), and the .docx template (defaults to this repo's) |

### File types

The File Types list and the four kinds mirror EarthRanger's own upload allowlist (`das_server/settings.py`, `USERCONTENT_SETTINGS`):

| Kind | Extensions |
|---|---|
| Images | jpg, jpeg, png, gif, tif, tiff, webp, heic, bmp, svg |
| Documents | pdf, doc, docx, xls, xlsx, csv, ppt, pptx, odt, ods, txt, rtf |
| Audio | mp3, wav, aac, ogg, flac, m4a, opus |
| Video | mp4, mov, avi, mkv, wmv, webm, m4v, 3gp |

Files with any other extension (uploaded before ER had an allowlist) are downloaded when File Types is empty. Photos (including iPhone `.heic`, via `pillow-heif`) become figures; `.svg` and unreadable images are listed as other attachments. Videos can be up to 500 MB each, so a run over many videos is large and slow.

## How it works

```
get_events (time range, event types, states, with details)
  → convert_values_to_timezone → get_event_type_display_names_from_events
  → add_event_category_display → process_events_details (field titles, choice labels)
  → add_spatial_index                 zone per event, when grouping by Location
  → download_event_files             attachments/<event_id>/01_<name>, 02_<name>, …
get_patrol_links                     each event's patrol and leg (Link to Patrol)
  → build_photo_records              one row per file, sorted, photos numbered
  → organize_attachment_folders      folder tree + event.txt → zip_attachment_folders
  → attachment_records.csv
  → add_temporal_index → split_groups (groupers; AllGrouper when none)
  → renumber_photo_records           per view: restart at Record 01 / Figure 1
      ├─ dataframe_count / nunique → stat widgets          ─┐
      ├─ format_photo_records_table → persist_text → cards ─┤ merge_widget_views
      └─ generate_photo_records_report → <hash>_….docx      │
           → create_files_single_view (per view) ───────────┴→ gather_dashboard(groupers, files)
```

The new tasks are in [`ecoscope-workflows-ext-wd`](../wd-partner-tasks/src/ecoscope-workflows-ext-wd): `tasks/_photo_records.py`, plus `set_int_var` in `tasks/_vars.py`, since the core platform has only bool, float and string variables.

`download_event_files` is used instead of ext-custom's `download_event_attachments` because ER doesn't keep attachment names unique within an event. With the original names, a second `image.jpg` overwrites the first, so one photo is lost and the other appears twice. This happened 6 times in Iguaçu's May–June 2026 data. Prefixing each file with its upload order avoids it.

Downloads run in parallel (8 at a time by default). By default every file, photos included, is downloaded as the untouched original, since the downloaded files are what users keep. For a faster, report-only run, pick EarthRanger's server-side `xlarge` copy (fits within 1920 px) or `large` (800 px); only jpg/png/gif/tif have these. ER re-saves them at JPEG quality 70. The size names come from er-server's `VERSATILEIMAGEFIELD_RENDITION_KEY_SETS`, and they are requested as `.../file/<id>/<size>/<name>`. On Iguaçu's May–June 2026 hunting photos (78 files, measured in one run):

| Size | Downloaded | Time |
|---|---|---|
| `original` | 121.9 MB | 136 s |
| `xlarge` | 44.2 MB | 84 s |
| `large` | 10.1 MB | 25 s |

The report scales photos to 1024 px, so `xlarge` looks the same as `original` in the report. ER applies EXIF rotation when it resizes, and all 11 rotated phone photos in that set came out the right way up; the report rotates originals itself.

An empty selection (no events, or no attachments) is a normal outcome. Without a grouper, the table and report still render, with a "no records" note.

## Verified against ICMBio

`param.yaml` reproduces the period of ICMBio's hand-made *Anexo Fotográfico SMART*: `parnaiguacu`, Caça (`caceria`), May–June 2026, Portuguese, newest first. The workflow finds 45 events with 84 photos (December 2026; the count grows as events are added in EarthRanger). The reference, which was curated by hand, has 34 records and 43 photos. Event times and coordinates match the reference: for example, its *Registro 02* (`24/06/2026 13:57`, `25°29'57.46"S / 54°09'07.64"W`) is ER event 2432. The reference's classification has a third level taken from SMART (e.g. "Petrechos, armadilhas e estruturas"). ER doesn't have that level, so the closest equivalent here is the event form fields shown under Details (e.g. "Estruturas observadas: Saleiro").

## Local development

```bash
make compile      # build ext-wd into the local channel, compile spec.yaml, install the env
make recompile    # same, updating an existing env
make run          # run with param.yaml against real data (results in OUTPUT_DIR)
make open         # open the HTML outputs
```

Override `PARAM_FILE`, `OUTPUT_DIR`, etc. in `Makefile.local`.

### Releasing

`spec.yaml` pins `ecoscope-workflows-ext-wd` `0.0.22` from `https://repo.prefix.dev/ecoscope-workflows-custom/`. To test unreleased ext-wd changes, point that requirement at the local build channel `file:///tmp/ecoscope-workflows-custom/release/artifacts/` and use `make recompile`; that target builds ext-wd from `../wd-partner-tasks` first. Then tag a new `wd-v*`, switch back to the published channel at that version, and recompile.
