# QR Studio reference

Every option in the QR Studio tab, what the plugin does with it, and where it stops. For installing and a first print, start with the [README](../README.md).

## The tab from top to bottom

### Content

Pick what the code should hold. Optional fields sit under **More**.

| Type | Fields | What a phone does with it |
|---|---|---|
| Link | address; `https://` is added when missing | opens the page |
| Text | free text, up to 1,500 characters | shows the text |
| Wi-Fi | network name, password, security (WPA/WPA2/WPA3, WEP or none); More: hidden network | offers to join the network |
| Contact | name, phone; More: email, organization, website | offers to save a contact (vCard 3.0) |
| Phone | number | offers to call |
| SMS | number, message | opens a text message |
| Email | address; More: subject, message | opens a new email |
| Location | `latitude, longitude`, or a map link that contains them | opens the place in a map (a Google Maps link, because iPhones do not open `geo:` codes from the camera) |
| Event | title, start as `2026-12-31 20:00`; More: end, place | offers to add a calendar entry |
| Social | network (Instagram, TikTok, X, YouTube, Facebook, LinkedIn, GitHub), profile name or link | opens the profile |

The Wi-Fi network name is used exactly as typed. The tab warns when it starts or ends with a space, because that is usually a typing slip but can be part of a real network name.

### Shape and size

| Shape | Code size | Thickness | Notes |
|---|---|---|---|
| Square plate | 25 to 100 mm, default 50 | 1.2 to 6 mm, default 3 | round 2 mm corners |
| Keychain | 20 to 50 mm, default 30 | 2 to 4 mm, default 2.4 | with the Keyring section below |
| Coaster | 30 to 70 mm, default 50 | 1.2 to 6 mm, default 4 | round |

**Code size** is the width of the code, including its light margin (2 squares on each side). The smallest square the plugin builds is 1 mm, about two and a half lines of a 0.4 mm nozzle. When the content needs more squares than fit, the tab names the smallest code size that works, suggests the square plate when only it is big enough, or asks you to shorten the content.

### Style

- **Flush inlay:** the code is set 0.6 mm (three layers) into the plate, so the face is flat. Needs two filaments.
  - **Code faces Up:** the code is on top.
  - **Code faces Down, on the plate:** the code is printed against the build plate, which gives the flattest face on a smooth plate. The part is turned over, not mirrored, so the code and caption read correctly on the finished face.
- **Raised modules:** the dark squares stand 0.6 mm above the plate. Prints with two filaments, or with one filament and a pause.
- **One filament, with a pause to swap it:** forces raised modules. The tab names the first layer above the plate, counted as OrcaSlicer's layer slider counts (from 1), and its height. Add the pause there in the preview: drag the slider to that layer, right-click the handle and choose **Add Pause**. The plugin cannot set the pause itself: OrcaSlicer 2.5 drops pauses from a file that is imported as geometry, and there is no plugin function for it.

The layer is computed from your process preset's first layer height and the part's own 0.2 mm layers. With a 0.2 mm first layer, a 3 mm plate pauses at layer 13 (Z 2.60 mm).

### Filaments

**Plate filament** and **Code filament** list the filaments of the current project, with their slot numbers. When the tab opens it picks the lightest filament for the plate and the darkest for the code. With one filament in the project, **One filament** is ticked for you.

The tab refuses a code filament lighter than the plate filament (many phones fail on light-on-dark codes) and warns when the two colors are close.

### Keyring (keychain only)

| Option | Choices |
|---|---|
| Keyring | none, hole in the corner, hole inside, round tab, hanging loop, strap slot |
| Hole size | 4, 5 or 6 mm |
| Position | left, right or top |
| Corners | round, chamfered or sharp, with a radius of 0 to 6 mm |

The plate grows beyond the code's margin so that no corner or hole cuts into it.

### Caption

One optional line of text under the code, up to 40 characters, in Noto Sans Bold. A Wi-Fi code suggests `Wi-Fi: <network name>` when it fits; type anything to replace it, or clear the box for no caption. A typed caption that is too long for the code width is refused with a message.

### Preview, scan check and Add to plate

The preview shows the part from the code side in your filament colors. Below it, the **scan check** draws the part's actual geometry as a camera would see it, in the grays of your two filaments, and decodes it with zxing-cpp. Only an exact match enables **Add to plate**. The check line names the QR version, the number of squares and their size.

The warnings under it are advice and do not block Add, except where noted:

- the nozzle is not 0.4 mm (Add refuses)
- the two filament colors have low contrast
- the prime tower is off while two filaments are used
- the pause layer, for one filament

**Add to plate** builds the part again, checks it again, writes it as a 3MF and hands it to OrcaSlicer, which places it in the middle of the bed. If the plate already holds objects, OrcaSlicer asks how to load the file: **Import geometry only** keeps your plate; **Open as project** replaces it. If OrcaSlicer's preferences are set to always load a 3MF as a project, every add replaces the plate; set them to ask, or to import geometry only.

## What the part carries

The part is one object named "QR Studio", never your content, with a "Plate" part and, for two filaments, a "Code" part, each on its chosen filament. It also carries these process options, so your presets stay as they are:

| Option | Value | Why |
|---|---|---|
| Layer height | 0.2 mm | layer boundaries meet the 0.6 mm code depth |
| Wall generator | Arachne | clean thin walls around small squares |
| Wall loops | 2 | |
| Top shell layers | 3 | the top fills the full code depth |
| Top surface pattern | monotonic | an even face |

## Privacy and files

- Nothing you type is saved or logged. The fields start empty each time OrcaSlicer starts.
- The 3MF handed to OrcaSlicer holds your content as geometry, a Wi-Fi password included. It lives in QR Studio's own plugin storage folder and is deleted 10 minutes after the handover (OrcaSlicer reads it only after you answer its load question), when the tab opens and before every add. If the handover fails, the file stays for you to import and is deleted at the next add or the next session.
- QR Studio asks for one permission, background threads, and no network access.

## Requirements and limits

- OrcaSlicer 2.5 with plugin support. Tested on Windows 10.
- A 0.4 mm nozzle.
- Adding to the plate uses the message a second OrcaSlicer instance sends to the first on Windows. It is not an official plugin function. On macOS and Linux, and whenever it fails, the tab saves the file and tells you where it is.
- Dependencies, installed by OrcaSlicer on the first start: numpy, manifold3d, fontTools, segno and zxing-cpp 3.0. zxing-cpp is held below 3.1, whose Windows builds need a `python3.dll` that OrcaSlicer's Python does not ship.
- Not in this version: a logo in the middle of the code, several codes at once, stands, magnets and wall signs.

## Troubleshooting

| What you see | What to do |
|---|---|
| No QR Studio tab | Restart OrcaSlicer. On the first start, wait for the libraries to download. If you refused the thread permission, reinstall the plugin and allow it. |
| Add to plate stays gray | Wait for **Scan check: reads OK**. If the check fails, make the code bigger, shorten the content or pick colors further apart. |
| "Pick a darker code filament" | Swap the plate and code filaments. |
| "This project has no filament 2" | Add a second filament in OrcaSlicer, or tick **One filament**. |
| "Made for a 0.4 mm nozzle" | Pick a printer profile with a 0.4 mm nozzle. |
| The plate was replaced | OrcaSlicer opened the file as a project. Reopen your own project, then add again and choose **Import geometry only**. |
| The printer did not pause | Check **Printer settings > Machine G-code > Pause G-code**, and that the pause mark is on the slider before you slice. |
| The code does not scan | Make sure the dark filament is really dark and the plate light, print the code bigger, and look for gaps in the top surface of the dark squares. |
