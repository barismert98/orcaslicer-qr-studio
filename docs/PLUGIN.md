# QR Studio reference

Every option in the QR Studio tab, what the plugin does with it, and where it stops. For installing and a first print, start with the [README](../README.md).

## The tab from top to bottom

### Content

Pick what the code should hold. Optional fields sit under **More**.

| Type | Fields | What your phone may offer |
|---|---|---|
| Link | **Link**; `https://` is added when missing | to open the page |
| Text | **Text** | to show the text |
| Wi-Fi | **Network name**, **Password**, **Security** (**WPA/WPA2/WPA3**, **WEP** or **No password**); More: **Hidden network** | to join the network |
| Contact | **Name**, **Phone**; More: **Email**, **Organization**, **Website** | to save a contact (vCard 3.0) |
| Phone | **Phone number** | to call |
| SMS | **Phone number**, **Message** | to write a text message |
| Email | **Email address**; More: **Subject**, **Message** | to write an email |
| Location | **Latitude, longitude or a map link**, for example `41.0082, 28.9784`; a map link has to contain the coordinates | to open the place on a map; the code holds a Google Maps link |
| Event | **Title**, **Starts** as `2026-12-31 20:00`; More: **Ends**, **Place** | to add a calendar entry |
| Social | **Network** (Instagram, TikTok, X, YouTube, Facebook, LinkedIn, GitHub), **Profile name or link**; `https://` is added to a link when missing | to open the profile |

What happens after a scan depends on the phone and its scanner app.

The fields keep everything you paste. Content that is too long for a printable code is refused with a message, never cut.

The Wi-Fi network name is used exactly as typed. The tab warns when it starts or ends with a space, because that is usually a typing slip but can be part of a real network name.

### Shape and size

| Shape | Code size | Thickness | Notes |
|---|---|---|---|
| Square plate | 25 to 100 mm, default 50 | 1.2 to 6 mm, default 3 | round 2 mm corners |
| Keychain | 20 to 50 mm, default 30 | 2 to 4 mm, default 2.4 | with the Keyring section below |
| Coaster | 30 to 70 mm, default 50 | 1.2 to 6 mm, default 4 | round |

**Thickness** is the whole part, the 0.6 mm code included.

**Code size** is the width of the code itself. The part is larger: a light margin of 2 squares on each side, 2 mm or more of plate around it, and the caption or keyring. The tab shows the **Part size** under the picture. The smallest square the plugin builds is 1 mm, about two and a half lines of a 0.4 mm nozzle. When the content needs more squares than fit, the tab names the smallest code size that works, suggests the square plate when only it is big enough, or asks you to shorten the content.

### Style

- **Flush inlay:** the code is set 0.6 mm (three layers) into the plate, so the face is flat. Needs an AMS or another multi-filament setup.
  - **Code faces: Up.** The code is on top.
  - **Code faces: Down, on the plate.** The code is printed against the build plate and takes on the surface of that plate. Raised modules always face up; when you go back to **Flush inlay**, the side you had picked comes back. The part is turned over, not mirrored, so the code and caption read correctly on the finished face.
- **Raised modules:** the dark squares stand 0.6 mm above the plate. Prints with an AMS, or with one swap by hand.
- **No AMS: swap the filament by hand at a pause:** you still need a light and a dark filament, but the printer holds only one at a time. The style is always raised modules. The tab names the layer for the pause, which is the first layer of the raised code, and its height. After slicing, add the pause there: in **Preview**, drag the layer slider to that layer, right-click its handle, choose **Add Pause** and slice again. QR Studio cannot set the pause itself, because OrcaSlicer drops pauses from a file that is imported as geometry.

An example: a 3 mm part is a 2.4 mm plate with 0.6 mm of code on top. In 0.2 mm layers the plate is layers 1 to 12, so the pause goes on layer 13, whose top is at 2.60 mm. With another first layer height the height changes and the number can differ, so use the ones the tab shows.

### Filaments

**Plate filament** and **Code filament** list the filaments of the current project, with their slot numbers and the color set in **Prepare**. When the tab opens it picks the lightest filament for the plate and the darkest for the code. With one filament in the project, the swap by hand is ticked for you, and the tab says how to print with an AMS instead. The list follows OrcaSlicer: a filament you add or recolor in **Prepare** shows up when you come back to the tab.

The colors are the ones set in OrcaSlicer, so make them match the filaments that are loaded. The tab refuses a code filament lighter than the plate filament, because not every phone reads a light code on a dark ground, and warns when the two colors are close.

### Keyring (keychain only)

| Option | Choices |
|---|---|
| Keyring | none, hole in the corner, hole inside, round tab, hanging loop, strap slot |
| Hole size | 4, 5 or 6 mm |
| Position | left, right or top |
| Corners | round, chamfered or sharp |
| Corner radius (mm) | 0 to 6, for round and chamfered corners |

The plate grows beyond the code's margin so that no corner or hole cuts into it.

### Caption under the code

One optional line of text under the code, up to 40 characters, in Noto Sans Bold. A Wi-Fi code suggests `Wi-Fi: <network name>` when it fits; type anything to replace it, or clear the box for no caption. A typed caption that is too long for the code width is refused with a message.

### Preview, scan check and Add to plate

The picture shows the part from the code side, in the filament colors set in OrcaSlicer. For a swap by hand it shows a white plate and a dark code, whatever filament is picked. Below it, the **scan check** draws the face of the model that will be added, in the grays of your two filament colors, and decodes it. Only an exact match with your content enables **Add to plate**. The line names the QR version, the number of squares and their size.

The check knows the model, not your print. For a swap by hand it assumes a white plate and a black code. It does the same for a filament whose color OrcaSlicer does not report, and the tab says so. Scan the finished part with your phone.

The lines under the check are advice, except where noted:

- the nozzle is not 0.4 mm (the part is refused)
- the code filament is lighter than the plate filament (the part is refused)
- the two filament colors have low contrast
- OrcaSlicer reports no color for a filament
- the prime tower is off while two filaments are used
- the printer profile has no pause command, for a swap by hand: do not print before you have filled it in
- the layer for the pause, for a swap by hand

**How to print it** lists the steps for the way you print: with an AMS, or with a swap by hand.

Above **Add to plate** the tab says when your project already holds objects.

**Add to plate** builds the part again, checks it again and hands it to OrcaSlicer as a 3MF file. What happens then depends on OrcaSlicer:

| Your plate | What OrcaSlicer does with its standard settings |
|---|---|
| Empty | The part appears in the middle of the plate. |
| Holds objects | OrcaSlicer asks how to load the file. **Import geometry only** keeps your project. **Open as project** replaces it. |

If OrcaSlicer is set to always open 3MF files as projects, every add replaces your project without asking. Save it first.

The part always lands in the middle of the plate, even on top of another one. Press Shift+A in **Prepare** to move them apart. With a prime tower, OrcaSlicer needs the same layer height for every object on the plate, so give a two-filament part its own plate when the others do not use 0.2 mm layers.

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

- The code is made on your computer. The part holds your content, including any Wi-Fi password, and so does everything made from it: the 3MF file, a project you save, the G-code and the print.
- The fields in the tab are empty when OrcaSlicer starts, and QR Studio does not write what you type to a log.
- The 3MF file for OrcaSlicer lies in QR Studio's own storage folder. It is deleted 10 minutes after it was handed over, before the next add, and when you first open the tab after a restart. If you close OrcaSlicer before the 10 minutes are over, it stays until you open the tab the next time. If the handover fails, it stays until the next add or the first time you open the tab after a restart, so that you can import it.
- QR Studio asks for one permission, background threads, and none for the network. OrcaSlicer downloads the libraries.

## Requirements and limits

- OrcaSlicer 2.5.0 or later. Developed and tried with 2.5.3 and 2.5.5 on Windows.
- A 0.4 mm nozzle.
- Adding to the plate uses the message a second OrcaSlicer instance sends to the first on Windows. It is not an official plugin function. On macOS and Linux, and whenever it fails, the tab saves the file and tells you where it is. That route has not been tried on macOS and Linux yet.
- Dependencies, installed by OrcaSlicer on the first start: numpy, manifold3d, fontTools, segno and zxing-cpp 3.0. zxing-cpp is held below 3.1, whose Windows builds need a `python3.dll` that OrcaSlicer's Python does not ship.
- Not in this version: a logo in the middle of the code, several codes at once, stands, magnets and wall signs.

## Troubleshooting

| What you see | What to do |
|---|---|
| No **QR Studio** tab | Activate QR Studio on the **Plugins** tab and allow background threads. The first time, wait for the libraries to download. Then restart OrcaSlicer. |
| **Add to plate** stays gray | Wait for **Scan check: reads OK**. If the check fails, make the code bigger, shorten the content or pick colors further apart. |
| "Pick a darker code filament" | Both filaments have the same color in OrcaSlicer, or the code filament is the lighter one. Set the real colors in **Prepare**, or swap the two filaments in the tab. |
| "Pick two different filaments" | Choose another **Code filament**, or tick **No AMS: swap the filament by hand at a pause**. |
| "This project has no filament 2" | Add a second filament in **Prepare** and come back to the tab, or tick **No AMS: swap the filament by hand at a pause**. |
| "Made for a 0.4 mm nozzle" | Pick a printer profile with a 0.4 mm nozzle. |
| The part sits on another model | Press Shift+A in **Prepare**. |
| Your project was replaced | OrcaSlicer opened the part as a project. Open your saved project again, set OrcaSlicer to ask how to load a 3MF file, and choose **Import geometry only**. |
| "Do not print yet: your printer profile has no pause command" | Fill in **Printer settings > Machine G-code > Pause G-code** with the command your printer uses. On the X1 Carbon it is `M400 U1`. |
| The printer did not pause | Open **Printer settings > Machine G-code > Pause G-code** and check that it holds the pause command of your printer. In **Preview**, check that the **Pause** mark is on the first layer of the raised squares. Then slice again. |
| The code does not scan | Check that the filaments you loaded are really a dark one for the code and a light one for the plate: for a swap by hand, the scan check does not know their colors. Print the code bigger, and look for gaps in the top of the dark squares. |
