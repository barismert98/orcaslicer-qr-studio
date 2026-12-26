# QR Studio for OrcaSlicer

Type a link, a Wi-Fi login or a contact card, and QR Studio puts a printable QR code part on your plate. Before the part is added, the plugin decodes the code from the part's own geometry, and a code that fails that check is not added. Scan the finished print once anyway: a print can still go wrong.

![The neutral sample, https://example.com, as a square plate, a keychain and a coaster](docs/images/shapes.png)

- **Ten kinds of content:** link, text, Wi-Fi, contact card, phone, SMS, email, location, calendar event and social profile.
- **Three shapes:** square plate, keychain with a keyring hole, tab or loop, and round coaster.
- **Two colors or one:** print the code in a second filament (AMS or any multi-material setup), or with a single filament and one pause at a layer the tab names for you.
- **Flush inlay or raised:** a flat face that feels smooth, or code modules that stand out.
- **A caption** under the code, for example "Table 4" or "Wi-Fi: Guest".
- **Private:** everything runs on your computer, and nothing you type is saved.

## What you need

- OrcaSlicer 2.5 with plugins. Adding the part to the plate in one click works on Windows; on macOS and Linux the tab saves the part as a file, which you open with **File > Import** (that route has not been tested).
- A printer profile with a **0.4 mm nozzle**. Other nozzles are refused, because the smallest code square (1 mm) is sized for a 0.4 mm nozzle.
- Two filaments with clear contrast, a light one for the plate and a dark one for the code. White and black PLA scan best.

## Install

1. Open QR Studio's page on Orca Cloud and press **Subscribe**, signed in with the same account you use in OrcaSlicer.
2. Restart OrcaSlicer. The first start after installing takes a minute or so, because OrcaSlicer downloads the libraries QR Studio needs (numpy, manifold3d, fontTools, segno and zxing-cpp). This needs an internet connection once.
3. OrcaSlicer asks whether QR Studio may use background threads. Allow it: the part is built in the background so OrcaSlicer stays responsive. If you refuse, OrcaSlicer does not load the plugin; reinstall it to be asked again.
4. A **QR Studio** tab appears next to OrcaSlicer's own tabs. If it does not, restart OrcaSlicer.

## Your first print with two filaments

Use this with an AMS or any printer that prints two filaments in one job.

1. In OrcaSlicer, pick your printer, a 0.4 mm nozzle profile and your two filaments as usual.
2. Open the **QR Studio** tab. Keep **Link** and type your address, for example `https://example.com`.
3. Keep **Square plate**, **Flush inlay** and the filaments the tab picked: it puts the lightest filament on the plate and the darkest on the code.
4. Wait until the line under the preview says **Scan check: reads OK**, then press **Add to plate**.
5. If the plate already holds something, OrcaSlicer asks how to load the file. Choose **Import geometry only**. **Open as project** replaces everything on the plate.
6. Go to the **Prepare** tab. The part sits in the middle of the plate and already carries its filaments and layer settings. Keep the prime tower on (process settings, **Multimaterial** tab): it gives clean color changes, and the QR Studio tab warns you when it is off.
7. Press **Slice plate** at the top right, look at the preview, and send the print from OrcaSlicer as you normally do.
8. Scan the printed code with your phone camera before you hand it out.

## Your first print with one filament and a pause

No AMS? Print the plate in a light filament and stop once to load a dark one.

1. In the **QR Studio** tab, fill in your content and tick **One filament, with a pause to swap it**. The style changes to **Raised modules**.
2. Under the preview the tab names the layer, for example: *One filament: pause at layer 13 (Z 2.60 mm).* The line stays there after you add the part.
3. Press **Add to plate** (choose **Import geometry only** if OrcaSlicer asks), then **Slice plate** at the top right of the **Prepare** tab. A one-filament print needs no prime tower.
4. In the preview, drag the layer slider on the right to that layer, right-click the slider handle and choose **Add Pause**. A pause mark appears on the slider. Press **Slice plate** again.
5. Load the light filament and start the print from OrcaSlicer.
6. When the printer pauses, unload the light filament, load the dark one, purge until the new color comes through cleanly, and resume.
7. Scan the printed code with your phone.

The pause uses the **Pause G-code** in your printer profile (**Printer settings > Machine G-code**). Most profiles have one, for example `M601` (Prusa, Marlin), `M400 U1` (Bambu Lab) or `PAUSE` (Klipper). If that box is empty, the printer will not stop.

## Tips for a code that scans

- **Bigger reads easier.** Long content means more, smaller squares. If the tab says the content needs a bigger code, make the code larger or shorten the content: a short link beats a long one.
- **Dark on light.** Many phones cannot read a light code on a dark ground, so the tab refuses a code filament lighter than the plate filament.
- **Flush inlay, code facing down** prints the code against the build plate, which gives the flattest face on a smooth plate.
- **Wi-Fi codes hold the password.** Anyone who can see the code can join your network. Use a guest network for a code you put on display.

## Good to know

- QR Studio sets these options on its own part only and leaves your presets alone: 0.2 mm layers, so the color layers line up with the 0.6 mm code depth, the Arachne wall generator, 2 walls, 3 top layers and a monotonic top surface.
- Adding to the plate hands the file to OrcaSlicer the same way a second OrcaSlicer window would. This is not an official plugin function, so if it fails, the tab tells you where it saved the file, and you open it with **File > Import**.
- The file holds your content as geometry, a Wi-Fi password included. It is deleted 10 minutes after it was handed to OrcaSlicer, when the tab opens again and before the next add. Nothing you type is saved, so the fields are empty the next time you open OrcaSlicer.
- QR Studio itself asks for no network access. Only OrcaSlicer goes online, once, to download the libraries on the first start.

## What was tested

- Printed by the author on a Bambu Lab X1 Carbon with AMS, a 0.4 mm nozzle, white and black PLA and a smooth plate, sliced in OrcaSlicer 2.5.1: every content type, flush inlay and raised, the code facing up and down, every keychain keyring, the coaster, and one filament with the pause. No problems were found.
- The plugin loads in OrcaSlicer 2.5.1 on Windows 10.
- Automated tests check the content formats, the geometry, and the scan check of every shape, keyring and corner choice.
- Not tested yet: other printers, macOS and Linux, and nozzles other than 0.4 mm (those are refused).

More detail on every option: [docs/PLUGIN.md](docs/PLUGIN.md). Changes: [CHANGELOG.md](CHANGELOG.md).

## License

GPL-3.0-or-later; see [LICENSE](LICENSE). The bundled Noto Sans Bold font is under the SIL Open Font License 1.1 (`src/qr_studio/fonts/OFL.txt`).
