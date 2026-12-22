# Changelog

With every change, bump `VERSION` in `photolibrary/core/constants.py` and add an entry here.

Versions before 1.6.0 were numbered afterwards from the git history: a minor version for each
commit that added features, a patch version for each fix.

## 1.25.1 — 2026-12-21
- Fix: the viewer's bar no longer clips its buttons or overlaps the position in a narrow window. When space is short, **Share…** moves into the **⋯** menu, Faces and LIVE show only their icons, the zoom percentage is hidden, and a long filename is shortened with "…".
- Fix: **Reveal in Finder** and **Open in Default App** say so when the file is missing, instead of doing nothing.
- Fix: the share menu no longer opens after you have moved on to another photo or left the viewer while a slow drive was answering.
- Fix: the Info panel's Share button no longer appears for an instant as a window of its own at startup.

## 1.25.0 — 2026-12-20
- **Share…** on macOS opens the system share menu (AirDrop, Messages, Mail, Notes, Photos and the rest) for the photo or video in the viewer, or for every selected item: a button in the viewer's bar and the Info panel, and an item in the grid's right-click menu ("Share 3 Items…"). Files that have gone missing are reported instead of shared. It isn't offered on Windows.
- The viewer's bar has a **⋯** menu with Reveal in Finder (⇧⌘R) and Open in Default App (⇧⌘O), which the viewer had only in the Go menu.
- New macOS dependency: `pyobjc-framework-Cocoa`, which lets the app open the share menu.

## 1.24.1 — 2026-12-06
- `tools/make_launcher.py` puts `Photo Library.app` on the Desktop on macOS instead of in `~/Applications`, so there's one launcher. Windows is unchanged.

## 1.24.0 — 2026-12-06
- The application log now also records every status-bar line (scans, folders added or removed, people, exports, Trash, thumbnail clean-up) and every error message shown, not just errors and freezes. Progress counters are not logged line by line; their start and result are.
- Every log line starts with the date, time and version. On macOS the log is now `~/Library/Logs/Photo Library.log` (Console.app shows it); with `PHOTO_LIBRARY_HOME`, and on Windows, it stays `photo_library.log` in the data folder. Past 5 MB it is renamed to `Photo Library.old.log` (replacing the previous one) and a new file is started. It is written off the UI thread, and a log that can't be written is skipped.

## 1.23.0 — 2026-11-17

- **A face-finding error no longer loses a photo's people.** When the face engine fails on a
  photo (the graphics card runs out of memory, its driver resets), the photo is no longer saved
  as "no faces" and is tried again next time. The graphics card engine also finds that photo's
  faces on the processor straight away.
- **Export can stop mid-file:** files are copied in 4 MB chunks, so closing the window during an
  export stops it within a moment and removes the partial copy (it used to freeze for up to 5 s
  and could leave a hidden `.export-part` file). A partial copy left by a crash is replaced.
- Export takes the next numbered name if another program creates a file of the same name while
  copying, instead of reporting it as failed. On macOS, the copy can no longer replace such a file.
- The "inside your library" check for the export folder runs on the export thread, so a sleeping
  drive can't freeze the window.
- Groups find their photos through the people index again (the 1.20.0 query read every face for
  each group on every sidebar refresh).
- The graphics card option is offered only when `onnxruntime-gpu` is installed (the CPU-only
  `onnxruntime` package can't use the card). This is checked once at start-up.
- The viewer's "This Is…" menu leaves out hidden people, as Merge Into does.
- **Groups show only their own people:** a group now lists the photos in which everyone in it
  appears and no one else does. A face of anyone outside the group, named or not, or a face the
  app couldn't match to anyone (a stranger in the background), keeps the photo out. A group of
  one person shows the photos of them alone. Counts and covers follow.
- **Export:** select photos and videos (Edit ▸ Select All for everything shown) and choose
  File ▸ Export… (⇧⌘E), or right-click ▸ Export N Items…, to copy them into a folder you pick.
  The originals are copied exactly as they are (HEIC stays HEIC, dates kept), all into that one
  folder. A name that is already taken gets a number ("IMG_0001 (2).heic"), so nothing is
  overwritten. A Live Photo is exported as its photo only. Each file is written under a
  temporary name and renamed when complete, so a failed or stopped export leaves no
  half-written file. A folder inside the library is refused, since every copy would show twice.
- **Only named people are offered** in Add to Group (right-click a person; unnamed people no
  longer show it), in the New Group and Edit Group lists, and in the viewer's "This Is…" menu,
  as in Merge Into. An unnamed person already in a group stays listed in Edit Group, so they can
  be taken out. Name someone first, or use "New Person…" in the viewer.
- **Merge Into** (right-click a person) lists only the named people under People, not every
  unnamed or hidden group, so the menu stays short and the target is someone you recognise.
- **People on an NVIDIA graphics card (Windows):** Settings has a new option, **Use the NVIDIA
  graphics card (CUDA) to find faces**. It runs the same YuNet and SFace models through ONNX
  Runtime's CUDA provider, about twice as fast as the processor on an RTX 4080 SUPER (13 ms
  instead of 28 ms per 1080p photo with 8 workers). The faces, boxes and fingerprints match the
  processor's (cosine similarity 0.9999), so turning it on or off doesn't re-analyse any photo.
  Install it with `requirements-cuda.txt`. If the card or its libraries can't be used, faces
  are found on the processor and the reason is logged. While people are found, the status bar
  says which one is in use. The option is hidden on macOS, which works as before.
- The People note in Settings says "this computer" instead of "this Mac" off macOS.

## 1.22.2 — 2026-11-24

- Fix: installing the app no longer leaves a second copy of it behind in the project folder. The installer built the bundle in `dist/` and then copied it into Applications, so every install produced an identical twin that duplicate scanners flagged. It now builds in a temporary folder that is discarded after installing. `--no-install` still writes to `dist/` as before.
- Fix: a bundle left in `dist/` under an older app name is now removed on the next build instead of lingering forever.

## 1.22.1 — 2026-11-15

Three bug fixes:

- **Check by Person:** clicking near the left edge of a face did nothing (Qt toggled a hidden
  checkbox and the page toggled it back). Any click on a face now ticks or unticks it.
- **Esc in Check by Person** went straight back to the library, losing the ticks; it now returns
  to the one-at-a-time question, and a second Esc leaves Review.
- **Time left after a heat pause:** the pause counted as slow progress, so the estimate showed
  hours for a while after the Mac cooled down. It now times only what follows, and "took X" still
  counts the whole pass.

## 1.22.0 — 2026-11-15

- **Review in bulk.** **Accept Likely Matches** adds every suggestion at least 70% alike (as alike
  as a person's own photos usually are) after one question showing how many per person. On a
  real library that was 1,537 of 2,646 suggestions. The rest stay in Review.
- **Check by Person** shows one person's suggestions as a grid, closest first, all ticked. Click
  the faces that aren't them, then **Add**: ticked faces join the person, unticked ones are
  remembered as not them.
- Bulk answers are saved in one go (one backup of names instead of one per face), and Y, N and →
  only answer the one-at-a-time question, never the grid.

## 1.21.0 — 2026-11-15

- **Finding people stays cool.** It analyses 3 photos at a time instead of up to 8 (measured over
  2½ minutes on a real library: about 14% slower once the Mac is warm, and the Mac stays cool), one at a time when macOS says the Mac is getting warm, and
  pauses when it says the Mac is hot, carrying on by itself once it has cooled down. The status
  bar says "paused while the Mac cools down". Nothing is skipped or lost.

## 1.20.0 — 2026-11-15

- **Settings ▸ Thumbnail quality:** **High** makes grid thumbnails twice as large (1,024 px), so
  they stay sharp at the biggest thumbnail sizes, for about 3–4 times the disk space. Switching
  remakes every thumbnail in the background (with time left); meanwhile each cell shows the old
  one, never a blank, and the old size is deleted once the new one is done. **Standard** (512 px)
  stays the default; switching back frees the space.
- The Settings window always opens tall enough for every option (Qt squashed it on small screens).

## 1.19.1 — 2026-11-15

Seven bug fixes:

- **Memory:** every right-click menu, confirmation and Settings or group window stayed in memory
  after it closed. A right-click on a large selection kept that whole selection alive each time.
- **Back from the viewer** shows the photo you were on even when the grid changed meanwhile (a
  new sort order, photos added above it) or you moved to another photo: the sidebar coming back
  used to re-flow the grid after the scroll and push the photo off screen.
- **people.json** is written by one thread at a time. Quick Review answers wrote it from two
  threads at once, which could leave a mix of both (the backup of your names).
- Turning People off in Settings while Review is open goes back to the library.
- Review's empty page says suggestions are for people you've named.
- Freeing or deleting thumbnails during a scan no longer starts making thumbnails in the middle of
  the scan (the scan starts it when it ends).
- A new photo in the viewer no longer keeps the hand cursor of a zoomed-in previous one.

## 1.19.0 — 2026-11-15

- **Time left** for long jobs, as in On This Day: indexing, preparing thumbnails and finding
  people show "about 3 min left" in the status bar. The estimate blends the pace of the last
  minute with the pace since the start, so it counts down steadily instead of jumping with every
  slow HEIC or fast cached file. When a job finishes, the status says how long it took.
- A job that ran over a minute posts a notification when it finishes ("Thumbnails ready",
  "People updated", "Library updated"), and bounces the Dock icon if you're in another app.

## 1.18.0 — 2026-11-15

- **Removing a folder keeps its thumbnails.** Adding the folder back (say, a backup drive) reuses
  them instead of making them all again. They used to be deleted by the next cleanup.
- **Settings ▸ Storage** shows how much space thumbnails use, with **Free Space from Removed
  Folders** (deletes the thumbnails kept for removed folders) and **Delete All Thumbnails…**
  (asks first; they are made again in the background). Your photos are never touched.

## 1.17.0 — 2026-11-10

- **Review Suggestions** only asks about people you have named ("Is this Ana?"). Faces that look
  like one of the many unnamed groups, mostly passers-by, are no longer suggested. Name someone to
  get suggestions for them.

## 1.16.1 — 2026-11-10

Sixteen bug fixes:

- **Groups:** editing a group no longer drops members who have no photo shown at the moment (say,
  only in a hidden album). An unnamed member who loses their faces in a regroup stays in the group
  instead of being deleted, which made the group show every photo of the others. Unnamed members
  and hidden unnamed people are now kept in the people.json backup and come back after a rebuild.
- After finding people, an open group's photos are refreshed too (only a person's were).
- **Video dates** use the camera's own local time, as photos do: a video shot at 10:00 in Tokyo
  was filed at 18:00 the day before on a Mac in California. Every file is read once more on the
  next scan to fix existing dates.
- **Thumbnails:** one that couldn't be made (a drive asleep or unplugged) is tried again after
  30 seconds instead of staying blank until the app restarts. A damaged cached thumbnail is made
  again rather than marking the photo as having no preview.
- Moving to the Trash while another view was still loading no longer leaves the grid showing the
  old view.
- If a Live Photo is trashed but its video can't be, the video now shows as a video of its own
  (it was hidden, and so couldn't be trashed, until the next rescan).
- **Insights and Review:** ⌥⌘S and ⌘I no longer open the sidebar or info panel over them,
  ⌘⌫ no longer offers to trash the (hidden) grid selection, and ⌘↓ no longer opens the viewer from
  Review. Closing the viewer brings back the info panel if it is on.
- Sizes of 1,000 GB and more show in TB, and 999,999 bytes shows as 1.0 MB, not 1000.0 KB.
- Show in Finder and Open in Default App start their helper without forking the whole app (a brief
  UI freeze).
- Scan notes name missing and unreadable folders separately.
- Background queries dropped from the queue are no longer kept in memory.

## 1.16.0 — 2026-11-10

- **People finds more faces:** photos are analysed at up to 1,920 px (was 1,280) with a more
  sensitive detector (smaller and less certain faces count). On 400 photos of a real library
  that found 35% more faces, in 15% more photos, for about 20% more time per photo.
- Every photo is analysed once more with the new settings (about 10–15 minutes for 18,000
  photos). Names, confirmed faces, "not this person" answers and groups are all kept.

## 1.15.0 — 2026-11-10

- **Unnamed People** is its own sidebar section, after People, which now lists only named people
  (and Review Suggestions). Fold Unnamed People with its heading to hide them all; the app
  remembers it.
- Checkboxes are drawn in the theme's colours, so they're clearly visible in the dark theme: the
  people in the group window and the options in Settings were near-invisible black squares.

## 1.14.0 — 2026-11-10

- **Groups of people:** put several people in a group (right-click a person ▸ Add to Group ▸
  New Group…, or View ▸ New Group…). A group, listed under Groups in the sidebar, shows the
  photos where everyone in it appears together. Right-click a group to rename it, edit its
  members or delete it (people and photos stay). Groups follow merges and are kept in the
  people.json backup.

## 1.13.1 — 2026-11-10

- Larger face pictures in the sidebar's People list (34 px instead of 22, in slightly taller rows),
  so people are easier to recognise. Library, folder and album rows keep their size.

## 1.13.0 — 2026-11-10

- **Removing wrong photos from a person is easier:** right-click selected photos while viewing a
  person ▸ "Not Ana – Remove from Ana", or press ⌥⌫ (in the grid or on the photo open in the
  viewer). The menu item names the person, and the status line confirms what was removed.
- Fix: any sidebar refresh (after a scan, a rename, Move to Trash or a People change) switched
  from the person you were viewing back to All Photos.

## 1.12.0 — 2026-11-10

Names given to people are now kept safe:

- **Names follow the face, not the file.** Each named (or hidden) person keeps a reference face.
  When their photos come back as new to the app (moved or renamed files and folders, a folder
  removed and added back, new face models), the matching group rejoins them with their name.
- **Answers survive re-analysis.** When a photo is analysed again, faces in the same place keep
  their confirmed person and any "not this person" answers.
- **A backup of names:** `~/.photo_library/people.json` is rewritten after every change to
  people. If the database is lost or rebuilt, named and hidden people are restored from it on the
  next People pass, and their faces return to them.

## 1.11.0 — 2026-11-10

- **Check Faces:** right-click a person ▸ Check Faces (Least Typical First), or View ▸ Least
  Typical Faces First while viewing a person, lists their photos with the face least like their
  other faces at the top, where wrong matches gather. Fix them with Edit ▸ Remove from This
  Person or the viewer's face menu. Switching to Years or Months, or leaving the person, turns it off.

## 1.10.1 — 2026-11-10

- Opening a person in thousands of photos is instant: 16 ms instead of 29 seconds for someone
  with 6,000 faces. The query checked every one of their faces for every photo.
- Grouping no longer chains different people into one. A group whose faces aren't alike enough
  is regrouped more strictly; on a real library one "person" in 4,181 photos turned out to be
  three people (in 3,042, 871 and 824 photos).
- When a group splits, only the part with most of a named person's faces keeps the name; the
  others become new people to name. Merging locks the merged faces so the merge stays.
- Named people are listed first. Unnamed people in fewer than 10 photos are folded behind
  "Show N More…" at the end of People.

## 1.10.0 — 2026-11-10

- **Review People** (the "Review Suggestions" row in People, or View ▸ Review People…, ⇧⌘P):
  faces that look like someone but weren't grouped with them, one at a time: "Is this Ana?"
  Yes (Y) locks the face to the person, No (N) is remembered so it's never suggested or
  regrouped into them again, Skip (→) leaves it for later.
- **Faces in the viewer:** the Faces button (F) outlines each face with its name. Click a face
  to confirm it, say it's not that person, pick who it is, or start a new person from it.
  Confirmed faces have a solid outline; suggestions from grouping a dashed one.
- Removing photos from a person now remembers the face isn't them, so the face can still join
  the person it really is.

## 1.9.2 — 2026-11-10

- People analyses more photos at once: all cores but two, up to 8 (was a third of the cores).
  On a 10-core Mac that is 24 ms per photo instead of 36, about 7 minutes for 17,000 photos,
  with the window staying responsive.

## 1.9.1 — 2026-11-10

- People analyses HEIC photos about 9 times faster (47 ms instead of 446 ms each) by using the
  system's image decoder, which reads them straight at the smaller size. A library of about
  17,000 photos now takes roughly 15 minutes for the first pass instead of over an hour.
- Photos that can't be reached during a pass (an unplugged drive) are no longer recorded as
  having no faces; they are analysed once they're back.
- Face pictures in the sidebar are cut from the 512 px thumbnail, so they're sharp.
- A merge (or a photo removed from a person) made while people were being regrouped is no
  longer overwritten by the regroup.

## 1.9.0 — 2026-11-10

- **People** (off until turned on in Settings): faces in photos are found and grouped into
  people, listed in a new People section of the sidebar. Click a person to see their photos;
  name, merge or hide people, and remove wrongly matched photos (Edit ▸ Remove from This Person).
- Everything runs on this computer with two open OpenCV models (YuNet and SFace, about 38 MB,
  downloaded once and checked by SHA-256). New dependency: `opencv-python-headless`.
- Analysis runs in the background after thumbnails are ready, pauses for scans and video, and
  only looks at new or edited photos after the first pass.

## 1.8.0 — 2026-11-04

- A sidebar button at the left of the toolbar hides the whole sidebar and brings it back, in
  step with View ▸ Show Sidebar (⌥⌘S).
- On narrow windows the zoom slider's ▫/◻ marks hide along with the button labels, so the
  toolbar still fits at the smallest window size.

## 1.7.0 — 2026-11-04

- Sidebar sections fold: click Library, Folders, Albums or Hidden Albums to collapse or expand
  it. A folded section shows a › and stays folded after a restart.

## 1.6.1 — 2026-11-02

- A library or album folder that exists but can't be read (no permission, a drive that isn't
  ready) no longer has all its photos removed from the library. The scan keeps them and says
  the folder couldn't be read.
- Shift-click selects from the photo you clicked, even after zooming or resizing the window.
  It used to start from whatever photo had moved under that spot.
- Settings changes made in quick succession are no longer lost when an older save finishes last.
- Automatic updates work for a library inside a hidden folder, such as `~/.backup/Photos`.
- Search ignores letter case for every letter (`été` finds `Été.jpg`), not only A–Z.

## 1.6.0 — 2026-11-01

- The version number is shown in the window title and set as the application version.
- This changelog; the macOS launcher's bundle version now follows `VERSION`.

## 1.5.4 — 2026-10-31

- Fix the grid scrollbar bouncing on and off at some window sizes (for example half screen
  with the info panel open), where the scrollbar's own width made everything fit.

## 1.5.3 — 2026-10-31

- Fix a black viewer screen for photos opened before their thumbnail was in memory.

## 1.5.2 — 2026-10-30

- Folder display names and the toolbar tests work on Windows.

## 1.5.1 — 2026-10-30

- Toolbar labels no longer clip on narrower windows; Choose Folder, Rescan and the sort
  button drop to icons when the full toolbar doesn't fit.

## 1.5.0 — 2026-10-29

- Several library folders: Add Folder (⌘O), a Folders section in the sidebar, and Remove
  Folder from Library. A missing folder (an unplugged drive) keeps its index.
- Hidden albums: an album's photos can be hidden from All Photos, search, counts and Insights.
- Fix a crash in `QBackingStore::flush` caused by the freeze monitor keeping a painter alive.
- Fix 100–500 ms UI freezes during scans: helper programs start with `posix_spawn`, not `fork()`.

## 1.4.0 — 2026-10-29

- Windows Start menu and Desktop launcher, and a window icon.
- Fix video stutter on Windows caused by last-access-time changes triggering rescans.
- Faster missing-thumbnail checks; thumbnail warming pauses while a video plays.
- A freeze monitor logs what every thread was doing when the UI stalls.

## 1.3.0 — 2026-10-28

- Live Photos: a HEIC/MOV pair shows once with a LIVE badge and plays in the viewer (L).
- Folder watching picks up added, moved and deleted files without a rescan.
- Sharp covers for Years/Months tiles, and cleanup of thumbnails no file needs.

## 1.2.0 — 2026-10-28

- Newest-first / oldest-first sort order, remembered between launches.

## 1.1.0 — 2026-10-28

- Library Insights (⌘⇧I): counts, storage, date span, cameras and busiest periods.
- Background thumbnail warming so scrolling never waits on an original.

## 1.0.0 — 2026-10-28

- First published version: a virtualized photo and video grid for a local folder, with
  Years/Months/All views, zoom, a viewer with video playback, albums, search, an info panel
  and Move to Trash.
