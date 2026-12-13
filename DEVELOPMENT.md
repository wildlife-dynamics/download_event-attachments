# Development

How the Event Attachments workflow works inside, and how to compile, run and release it. For what it does and how to use it, see the [README](README.md).

## How it works

```
get_events (time range, event types, states, with details)
  → convert_values_to_timezone → get_event_type_display_names_from_events
  → add_event_category_display → process_events_details (field titles, choice labels)
  → add_spatial_index                 zone per event, when grouping by Location
  → download_event_files             attachments/<event_id>/01_<name>, 02_<name>, …
get_patrol_links                     each event's patrol and leg (Link to Patrol)
  → build_photo_records              one row per file, sorted, photos numbered
  → add_detail_field_columns         event_detail column, scoped to each Event Details row's type
  → organize_attachment_folders      folder tree + event.txt → zip_attachment_folders
  → attachment_records.csv
  → add_temporal_index → split_groups (groupers; AllGrouper when none)
  → renumber_photo_records           per view: restart at Record 01 / Figure 1
      ├─ dataframe_count / nunique → stat widgets          ─┐
      ├─ format_photo_records_table → persist_text → cards ─┤ merge_widget_views
      └─ generate_photo_records_report → <hash>_….docx      │
           → create_files_single_view (per view) ───────────┴→ gather_dashboard(groupers, files)
```

The workflow's own tasks are in [`ecoscope-workflows-ext-wd`](https://github.com/wildlife-dynamics/wd-partner_tasks/tree/main/src/ecoscope-workflows-ext-wd): `tasks/_photo_records.py`, plus `set_int_var` in `tasks/_vars.py`, since the core platform has only bool, float and string variables.

### Downloading

`download_event_files` is used instead of ext-custom's `download_event_attachments` because EarthRanger doesn't keep attachment names unique within an event. With the original names, a second `image.jpg` overwrites the first, so one photo is lost and the other appears twice. This happened 6 times in Iguaçu's May–June 2026 data. Prefixing each file with its upload order avoids it.

Downloads run 8 at a time. By default every file is downloaded as the untouched original, since the downloaded files are what users keep. **Extra Large** and **Large** request EarthRanger's server-side `xlarge` (fits within 1920 px) and `large` (800 px) copies, which only jpg/png/gif/tif have; ER re-saves them at JPEG quality 70. The size names come from er-server's `VERSATILEIMAGEFIELD_RENDITION_KEY_SETS` and are requested as `.../file/<id>/<size>/<name>`. On Iguaçu's May–June 2026 hunting photos (78 files, one run):

| Size | Downloaded | Time |
|---|---|---|
| `original` | 121.9 MB | 136 s |
| `xlarge` | 44.2 MB | 84 s |
| `large` | 10.1 MB | 25 s |

The Word document scales photos to 1024 px, so `xlarge` looks the same as `original` there. ER applies EXIF rotation when it resizes, and all 11 rotated phone photos in that set came out the right way up; the report rotates originals itself.

The File Types kinds mirror EarthRanger's upload allowlist (`das_server/settings.py`, `USERCONTENT_SETTINGS`). HEIC photos are read with `pillow-heif`.

### Output file names and the Files tab

Each Word document is written as `<hash>_<file name>[_<group>].docx`. `<hash>` is the first 6 hex characters of the `sha256` of the view's key, e.g. `{"event_type": "Caça"}`; with no grouper the key is `{"All": "True"}`, giving `d71d26`. APN and Eden use the same convention, and the desktop app strips the prefix from the displayed name.

Since ecoscope-desktop `3bb4587d`, a file appears in a run's **Files** tab only if it is declared in `result.json`. So each document is declared on its own view, the CSV and zip on every view, and, with the zip off, each view's attachment files on that view: `create_files_single_view` → `gather_dashboard(files=...)`.

### The form

The Photographic Annex section always shows: wt-compiler can't emit form-root show/hide rules yet. The run writes no document when Photos isn't among the File Types. Once the compiler supports root rules, the section can show only when File Types is empty or includes Photos.

### The Word template

`resources/templates/photo_records_annex_template.docx` is a [docxtpl](https://docxtpl.readthedocs.io/) template, and the `.docx` is the source of truth. `scripts/build_photo_records_template.py` produced the first version and `scripts/add_patrol_layout.py` added the patrol bands, but the cover was edited by hand after that, so rerunning the scripts gives an older layout. To restyle it, edit the `.docx` in Word and keep the `{{ }}` / `{% %}` tags. The context keys are built in `generate_photo_records_report` in ext-wd's `_photo_records.py`.

## Group by a form field

The Group by rows come from ext-wd's `set_event_detail_groupers`, whose Category row is `CategoryGrouper` (`_event_detail_groupers.py`), not the platform's `ValueGrouper`. Its `index_name` adds `event_details` ("Event Details") to three fixed options: Event Type, Event Category and Event State. Each row is titled "Group by", as in the platform's `set_groupers`, and neither the field nor the row has a description. An `if`/`then` on `index_name == event_details` adds two required properties, `event_type` and `field`. In `spec.yaml`, `$defs.CategoryGrouper.then.properties.event_type` resolves event types, and `...field` uses `event_type_schema_choice_prop` with `depends_on: properties.event_type` and `include_nested: true`; the resolver reads `event_type` from the same row. A field in a repeating section has the value `section.field` (`topics.topic`) and the label "Section: Field".

Two tasks split the rows. `get_event_detail_columns` returns `{column: [event type, field]}`, one entry per row in row order; one event type may have several rows. It names each column after its field's title on the v2 form (`_form_fields`; "Topic" for `topics.topic`, the key's own name without a v2 form), adding the event type, then the field, when two rows share a title. The dashboard shows each column as a View dropdown of that name, title-cased by the platform. `to_platform_groupers` turns each Event Details row into a `ValueGrouper` on its column, for `split_groups` and the dashboard.

At run time, `add_detail_field_columns` adds those columns. It reads `events_category_display` (raw keys, before `process_events_details` maps keys to titles), resolves choice labels with `process_events_details(map_to_titles=False)`, and takes the first entry of any list. Each column holds its own event type's field; blanks get `(blank)` and other types `(others)`, in the run's language (`_labels`). `organize_attachment_folders` writes one level per Group by row, in row order: an Event Details row writes the event type, its column name (the field's title), then the value, for the event's own type only; the type is written once per path, also when an Event Type row is present. Without an Event Type row, an event whose type has no Event Details row gets one `(others)` folder at the first Event Details row. Blank values from other groupers get a `(blank)` folder. Then come the patrol and the event.

Limits:
- the resolver lists fields of v2 event types only;
- nested fields need an ecoscope-server with `include_nested` (compose #3343);
- the lookup walkers follow `if`/`then`, `allOf`, `anyOf` and `oneOf`, not `dependencies`, so the conditional fields use `if`/`then`.

## Verified against ICMBio

`param.yaml` reproduces the period of ICMBio's hand-made *Anexo Fotográfico SMART*: `parnaiguacu`, Caça (`caceria`), May–June 2026, Portuguese, newest first. The workflow finds 45 events with 84 photos (December 2026; the count grows as events are added in EarthRanger). The reference, curated by hand, has 34 records and 43 photos. Event times and coordinates match it: for example, its *Registro 02* (`24/06/2026 13:57`, `25°29'57.46"S / 54°09'07.64"W`) is ER event 2432. The reference's classification has a third level taken from SMART (e.g. "Petrechos, armadilhas e estruturas"). ER doesn't have that level, so the closest equivalent here is the event form fields shown under Details (e.g. "Estruturas observadas: Saleiro").

## Local development

```bash
make compile      # build ext-wd into the local channel, compile spec.yaml, install the env
make recompile    # same, updating an existing env
make run          # run with param.yaml against real data (results in OUTPUT_DIR)
make open         # open the HTML outputs
```

Override `PARAM_FILE`, `OUTPUT_DIR`, etc. in `Makefile.local`.

`pixi run recompile-etd` recompiles against the published packages with `--update`, which bumps `VERSION.yaml` (a new major version when the form changes, otherwise a minor one). `--install` resets it to 0.0.0, so use it only for a new workflow.

## Releasing

`spec.yaml` pins `ecoscope-workflows-ext-wd` `0.0.34` from `https://repo.prefix.dev/ecoscope-workflows-custom/`. To test unreleased ext-wd changes, point that requirement at the local build channel `file:///tmp/ecoscope-workflows-custom/release/artifacts/` and use `make recompile`; that target builds ext-wd from `../wd-partner-tasks` first. Then tag a new `wd-v*`, switch back to the published channel at that version, and recompile.

## README diagrams

`docs/images/*.svg` are exported from the matching `*.excalidraw` files. To change one, open the `.excalidraw` file at [excalidraw.com](https://excalidraw.com), edit it, and export it as SVG with "Embed scene" off.
