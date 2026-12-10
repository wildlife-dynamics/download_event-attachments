# Event Attachments

This Ecoscope workflow downloads the files attached to EarthRanger events over a period you choose: photos, documents, audio and video. It sorts them into folders you can share, shows them on a dashboard with one card per event, and can add a Word **Photographic Annex** that presents each event's photos as numbered figures.

It works for any EarthRanger site. You choose which events and which kinds of file, and optionally split them by a grouper or link them to patrols. Labels are in English, Portuguese or Spanish.

<p align="center">
  <img src="docs/images/how-it-works.svg" alt="How it works: events and their files in EarthRanger, the choices made in Ecoscope, and the results: a dashboard, folders, a zip and a Word annex" width="100%">
</p>

---

## How to run it

Open the workflow in Ecoscope and fill in the config page from top to bottom. Only the first three need filling in; everything else has a default that works on a first run. Options marked *(advanced)* show when **Advanced** is switched on.

1. **Workflow Details:** a name for this run, for example `Iguaçu · May–June 2026`, and an optional description.
2. **Data Source:** the site's EarthRanger connection.
3. **Time Range:** the period, **Since** to **Until**, and the **Timezone**. Event times are shown in this timezone.
4. **Group by** (optional): split the events into dashboard views, folders and Word documents. See [Group by](#group-by).
5. **Events**
   - **Event Types:** which event types to include. Empty means all.
   - **Link to Patrol:** off by default. Groups the events by patrol and leg. See [Link to Patrol](#link-to-patrol).
   - **Event States** *(advanced)*: New, Active, Resolved or Review. Empty means all.
6. **Attachments**
   - **File Types:** Photos, Documents, Audio and/or Video. Photos by default. Empty downloads every file, videos included. See [File types](#file-types).
   - **Language:** English, Português or Español, for the dashboard, the folder names, the `event.txt` files and the Word document. Names and values that come from EarthRanger stay as they are there.
   - **Photo Size** *(advanced)*: **Original** (default), **Extra Large** (up to 1920 px) or **Large** (up to 800 px). The smaller sizes download faster, and only jpg, png, gif and tif photos have them; every other file is downloaded as the original.
   - **Dashboard Photo Size** *(advanced)*: the width of the photos on the dashboard, 200–1600 px, 800 by default. It is also the size of a photo enlarged by clicking it. Larger looks sharper but loads slower.
   - **Sort Order** *(advanced)*: **Ascending** (default) puts the oldest event first, as Record 01. **Descending** puts the newest first.
   - **Include Event Details** *(advanced)*: on by default. Lists the filled-in fields of each event's form.
   - **Create Zip File** *(advanced)*: on by default. Adds `attachments.zip` to the Files tab. Off lists each file in the Files tab instead.
7. **Photographic Annex:** tick **Generate Word Document** to create the annex. It shows only when File Types is empty or includes Photos. Ticking it opens:
   - **Report Title:** the cover title. Empty uses the default title for the language.
   - **Subtitle:** empty shows the group and the period.
   - **Organization:** shown on the cover and in the page header.
   - **Logo:** a path or URL to the logo for the cover.
   - **Introduction:** the cover paragraph. Empty uses the default text for the language.
   - **File Name** *(advanced)*: `photographic_annex` by default, without `.docx`.
   - **Template** *(advanced)*: a path or URL to the Word template. The default is this repository's. See [Can the Word document look different?](#can-the-word-document-look-different)
8. Press **Run**.

### What it reads from EarthRanger

- **Events** in the period, with their type, category, state, priority, reporter, location and details.
- **The files attached to those events.** Files attached to patrols are not downloaded.
- **Patrols** of any state that overlap the period, with their legs, leader and type, when **Link to Patrol** is on.
- **Spatial feature groups**, when grouping by location.

The workflow can only show what was recorded: an event without files has nothing to download, and an event that isn't linked to a patrol goes under "Not linked to patrol".

---

## Group by

Leave **Group by** empty for one dashboard view and one Word document. Each grouper you add splits the results further, and adds a folder level in the same order; see [The folders](#the-folders).

| Grouper | One view for each |
|---|---|
| **Category**: Event Type, Event Category or Event State | value, e.g. each event type |
| **Category**: Event Details, a field on one event type's form, such as Topic | answer, e.g. each topic. See [Group by a form field](#group-by-a-form-field) |
| **Time**: Year, Month, Year and Month, Day of the year, Day of the month, Day of the week, Hour or Date | period, from the event time |
| **Spatial**: an EarthRanger spatial feature group | zone in the group; events outside every zone are left out |
| A combination, e.g. Event Type + Month | combination, e.g. "Hunting · June" |

Each view has its own cards, records and Word document, and its numbering starts again at Record 01. A document's cover subtitle names its group, e.g. "Hunting · June · 1 May 2026 – 30 June 2026". Month and weekday names follow the language you chose.

When a grouper is set and the period has no events with files, there is nothing to split, so the run has no views and no document. Without a grouper, an empty period still gives a dashboard and a document that say there are no records.

### Group by a form field

Add a **Category** row and choose **Event Details**. The row then asks for an **Event Type** and a **Field**; the Field list holds that type's choice and yes/no fields, named as on the EarthRanger form. A field inside a repeating section shows with its section, as in "Topics: Topic". For community meetings filed by topic:

| Setting | Value |
|---|---|
| Event Types | Community Engagement |
| Group by | Category: Event Details, Event Type Community Engagement, Field Topics: Topic |

```
attachments/
└── Community Engagement/
    └── Topic/
        ├── Theory of Change (ToC)/
        │   └── 2278/
        ├── Carbon 101/
        │   └── 2290/
        └── (blank)/
            └── 2301/
```

- An Event Details row adds three folder levels: the event type, the field's title, then its answer. The event type appears once, even with an Event Type row.
- Events of other types go in `(others)`. Add an Event Type row to sort them into their own type folders instead.
- Each event goes in one folder. When a field holds several answers, as when a meeting covered two topics, the **first** one is used. `event.txt` and the dashboard card still list them all.
- Folders show the answers as EarthRanger displays them. An event with no answer goes in `(blank)`.
- One event type can have several Event Details rows, each with its own field. They nest in the order of the rows: with Meeting Location first and Topic second, a meeting goes in `Community Meeting/Meeting Location/Olorte/Topic/Carbon 101/`. Put the broader field first, such as a place, then the more specific one.
- Each Event Details row adds folder levels and a View dropdown. More than two or three split the events into many small folders and views, each with its own Word document.
- On the dashboard, each Event Details row is its own **View** dropdown, named after its field, such as "Topic". Events of other types show as `(others)` in it, and events with no answer as `(blank)`.
- Only choice and yes/no fields are listed, so free text can't produce a folder for every spelling.

---

## The dashboard

<p align="center">
  <img src="docs/images/dashboard.svg" alt="The dashboard: a view picker, three numbers, and the attachment records grouped by patrol and leg, each event a card with its details, photos and other files" width="100%">
</p>

| On the dashboard | What it shows |
|---|---|
| Attachments | How many files were downloaded, of every kind |
| Events with Attachments | How many events have at least one file |
| Photos | How many photos there are. Shown when File Types is empty or includes Photos |
| Attachment Records | One card per event: record number, event type and ID, date and time, classification (Category › Type), coordinates in decimal degrees and degrees-minutes-seconds, and the event details. Then its photos (click one to enlarge it) and its other files as chips coloured by kind |

Clicking a document or audio chip downloads the file. Files are built into the dashboard up to 5 MB each and 10 MB per view, in the order shown; videos never are. A chip for a file that doesn't fit says the file is in the **Files** tab. A shared dashboard (Ecoscope's guest view) blocks downloads, so there the chips say to open the dashboard in Ecoscope.

### Link to Patrol

With **Link to Patrol** on, every event is still included, but the records are grouped:

- **By patrol**, with a header for each: `Patrol 155`, its type when all its legs share one, the leader, start → end, and its events and photos.
- **By leg**, when a patrol has more than one: `Leg 2 · Foot · 22:03–22:58 · 1 event · 2 photos`. Legs are numbered by start time.
- **Not linked to patrol** last, for events without a patrol.

Record numbers start again at 01 in each patrol (or leg). An event listed on two legs is shown under the first.

---

## The folders

<p align="center">
  <img src="docs/images/folders.svg" alt="attachments.zip unpacked: a folder per grouper value, then per patrol, then per event, holding the event's files numbered in upload order and an event.txt with its details" width="100%">
</p>

Every file lands in one `attachments` folder, built from the outside in:

| Level | Comes from | Example |
|---|---|---|
| One per grouper, in the order chosen | **Group by** Event Category, Event Type, Event State, Time or Location | `Security`, `Hunting`, `June`, a zone's name |
| Three per Event Details row: the event type, the field, then its answer | **Group by** Event Details; other types go in `(others)` | `Hunting`, `Bait`, then `Salt lick` |
| Patrol | **Link to Patrol** | `Patrol 155` or `Not linked to patrol` |
| Event | always | `2278`, the event ID |
| Files | always | `01_IMG_0412.jpg`, `02_report.pdf`, numbered in upload order |

Without Group by or Link to Patrol, event folders sit directly in `attachments`, as in `attachments/2278/`. Add Event Category and Event Type rows to sort them by category and type. Folder names follow the language you chose (`Patrulha 155`, `Junho`), and blank values go in a folder named `(blank)` (`(em branco)`, `(en blanco)`). Files are numbered because EarthRanger lets two files on one event share a name; the number keeps both.

Each event folder also has an **`event.txt`**: the event ID, date and time, classification, coordinates, patrol and leg, the event details, and its list of files under their original names. It travels with the files, so the folder still makes sense when shared on its own.

With **Create Zip File** on (the default), the whole tree is one `attachments.zip` in the **Files** tab. With it off, each file is listed there separately.

---

## The Photographic Annex

<p align="center">
  <img src="docs/images/photographic-annex.svg" alt="The Photographic Annex page by page: cover, a patrol band with the first record, the next record, and the records not linked to a patrol" width="100%">
</p>

Tick **Generate Word Document** for one annex per dashboard view. It is modelled on ICMBio's *Anexo Fotográfico SMART*.

- **Cover.** The logo and organization, title, subtitle, period, introduction, the date it was generated, and four totals: events, photographs, events with photos and event types. With **Link to Patrol**, the last two are events on patrol and patrols. When nothing matched, the cover says so.
- **One record per event,** each on a new page: a heading such as `Record 03 – Hunting`; a table with the event ID, date and time, classification, coordinates and details; then its photos, two per row, each captioned `Figure 5. Photographic record of event 2278…`. An event without photos says so.
- **With Link to Patrol,** each patrol opens with a band: patrol number and type, leader, date, time, and its events and photos, plus a line for its legs when it has several. Events not linked to a patrol come last, under a grey band. Records and figures start again at 01 in each patrol.

Photos are turned the right way up and resized before they go in, so the document stays small enough to email. Only photos become figures: an `.svg` or a photo that can't be read is not included.

---

## File types

The four kinds follow EarthRanger's own list of accepted uploads:

| Kind | Extensions |
|---|---|
| Photos | jpg, jpeg, png, gif, tif, tiff, webp, heic, bmp, svg |
| Documents | pdf, doc, docx, xls, xlsx, csv, ppt, pptx, odt, ods, txt, rtf |
| Audio | mp3, wav, aac, ogg, flac, m4a, opus |
| Video | mp4, mov, avi, mkv, wmv, webm, m4v, 3gp |

Files with other extensions, uploaded before EarthRanger checked them, are downloaded when File Types is empty. iPhone `.heic` photos become figures like any other. A video can be up to 500 MB, so a run with many videos is large and slow.

### What the run produces

All in the **Files** tab:

- `attachments.zip`: the folders (or each file, with **Create Zip File** off);
- `attachment_records.csv`: one row per file, with its event, kind (image, document, audio, video or other), figure number, and patrol and leg when linked;
- the Word annex, one per view, e.g. `photographic_annex.docx` or `photographic_annex_Hunting_June.docx`.

---

## Common questions

**The Photographic Annex section is missing.**
File Types doesn't include Photos. Add Photos, or leave File Types empty.

**The dashboard has no views and there is no Word document.**
A grouper is set and no event in the period has files that match. Widen the time range, check Event Types and File Types, or remove the grouper.

**An event has files in EarthRanger but isn't on the dashboard.**
Its files are of a kind not ticked in File Types, or it falls outside every zone of the spatial grouper.

**A chip says the file is in the Files tab.**
The file is a video, or too large to build into the dashboard. Download it from the Files tab, or from `attachments.zip`.

**A folder or view is named with a long code like `32ec81e9-…`.**
The zone has no name in EarthRanger, so its ID is used instead. Give the zone a name in EarthRanger and run again.

**A meeting with two topics is only in one topic folder.**
Every event goes in exactly one folder, under its first answer: the first topic entered in EarthRanger. Its `event.txt` and dashboard card list every topic.

**Topic isn't in the Category list.**
Choose **Event Details** in the Category row, then the event type; the Field list shows that type's fields. If it still doesn't show, the event type uses EarthRanger's older form format, which doesn't list its fields; ask the Ecoscope team.

**The run is slow.**
Originals are downloaded by default. Choose **Large** or **Extra Large** under Photo Size for a faster run; the Word document looks the same with Extra Large. Leave Video out of File Types unless you need it.

**Can the Word document look different?** <a id="can-the-word-document-look-different"></a>
Yes. The layout is a Word file, [`photo_records_annex_template.docx`](resources/templates/photo_records_annex_template.docx). Edit it in Word, keep the `{{ }}` and `{% %}` tags, and point **Template** at your copy, or ask the Ecoscope team for changes.

---

<sub>For developers: how it works inside, compiling, testing and releasing are covered in [DEVELOPMENT.md](DEVELOPMENT.md).</sub>
