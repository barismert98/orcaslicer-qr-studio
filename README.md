<p align="center"><img src="branding/logo-320.png" width="96" alt="QR Studio logo"></p>

# QR Studio for OrcaSlicer

Turn a link, a Wi-Fi login or a contact card into a QR code on a square plate, a keychain or a coaster.
QR Studio reads the code back from the finished model before it adds the part to your plate.

![The QR Studio tab with the example.com sample](docs/images/tab.png)

The tab with a sample link: your choices on the left, the picture, the scan check and the steps on the right.

You need two filaments, a light one and a dark one. Print them in one go with an AMS or another multi-filament setup, or swap them by hand at one pause.

![The same sample as a square plate, a keychain and a coaster](docs/images/shapes.png)

The same link as a square plate, a keychain and a coaster. Drawn from the plugin's own models.

![The sample sliced in OrcaSlicer: a white plate with a black code](docs/images/sliced.png)

The square sample sliced for two filaments, with a 50 mm code. OrcaSlicer's estimate for a Bambu Lab X1 Carbon is 33 minutes and 12 g, the prime tower included.

- **Ten kinds of content:** link, text, Wi-Fi, contact card, phone, SMS, email, location, calendar event and social profile.
- **Three shapes:** square plate, keychain with a hole, tab, loop or strap slot, and round coaster.
- **Two styles:** a flat face with the code set into it (**Flush inlay**), or code squares that stand out (**Raised modules**).
- **A caption** under the code, for example "Table 4" or "Wi-Fi: Guest".
- **Local:** the code is made on your computer. The part, and every file made from it, holds your content, including any Wi-Fi password.

## What you need

- OrcaSlicer 2.5.0 or later. **Add to plate** works on Windows. On macOS and Linux the tab saves the part as a file for **File > Import**; that route has not been tried yet.
- A printer profile with a **0.4 mm nozzle**. QR Studio refuses other nozzles.
- Developed and tried with OrcaSlicer 2.5.3 and 2.5.5 and a Bambu Lab X1 Carbon profile.
- Two filaments with clear contrast. For a first print, use white PLA for the plate and black PLA for the code.

## Install

1. Open QR Studio's page on Orca Cloud and press **Subscribe**.
2. Sign in to OrcaSlicer with the same account and activate QR Studio on the **Plugins** tab.
3. OrcaSlicer asks whether QR Studio may use background threads. Allow it. If you refuse, the plugin is not loaded; activate it again to be asked again.
4. The first time, OrcaSlicer downloads the libraries QR Studio needs. This needs the internet and can take a few minutes. Then the **QR Studio** tab appears. If it does not, restart OrcaSlicer.

## First print with an AMS

For a first print, start with an empty plate. If you have a project open, save it first: OrcaSlicer can replace it without asking when it is set to open every 3MF file as a project.

1. In **Prepare**, pick your printer with a 0.4 mm nozzle and add your two filaments. Give them the colors that are really loaded, because QR Studio works with those colors.
2. Open the **QR Studio** tab. Keep **Link** and type `https://example.com`, or your own address.
3. Keep **Square plate** and **Flush inlay**. The tab has already put the lightest filament under **Plate filament** and the darkest under **Code filament**.
4. Wait for **Scan check: reads OK** under the picture, then press **Add to plate**. If OrcaSlicer asks how to load the file, choose **Import geometry only**.
5. Go to **Prepare** and set **Bed type** to the build plate on your printer. If the part sits on another model, press Shift+A to move them apart.
6. Keep the prime tower on (process settings, **Multimaterial** tab) and press **Slice plate**. In **Preview**, check that the code squares are complete and that the light margin around them is clear.
7. Print, then scan the part with your phone.

## First print without an AMS

You print the light plate first, the printer pauses once, and you load the dark filament for the code.

Before you start, look at **Printer settings > Machine G-code > Pause G-code**. If that box is empty, the printer will not stop, and the tab warns you. Start with an empty plate, or save your project first.

1. In **Prepare**, pick your printer with a 0.4 mm nozzle. In the **QR Studio** tab, fill in your content and tick **No AMS: swap the filament by hand at a pause**. With one filament in the project it is ticked for you. The style changes to **Raised modules**.
2. Wait for **Scan check: reads OK**. Below it the tab names the layer for the pause, for example *pause at layer 13 (Z 2.60 mm)*. That is the first layer of the raised code.
3. Press **Add to plate**. If OrcaSlicer asks how to load the file, choose **Import geometry only**.
4. In **Prepare**, set **Bed type** to the build plate on your printer. If the part sits on another model, press Shift+A. Then press **Slice plate**.
5. In **Preview**, drag the layer slider on the right to the layer the tab named, right-click its handle and choose **Add Pause**. Slice again, and check that the **Pause** mark is next to the slider at that layer.
6. Load the light filament and start the print.
7. When the printer pauses, take out the light filament, load the dark one, push it through until the new color comes out clean, and resume.
8. Scan the part with your phone.

![OrcaSlicer's preview with an orange Pause mark next to the layer slider](docs/images/pause.png)

The sample link as a part for a swap by hand, in OrcaSlicer's preview with the pause set: the orange **Pause** mark next to the layer slider, and a **Pause** row with layer 13 in the table. The colors show the kinds of lines, not the filaments.

## If the code does not scan

- **Make it bigger, or make the content shorter.** Long content needs more and smaller squares.
- **Use more contrast.** For a swap by hand, the scan check assumes a white plate and a black code, whatever filaments you load. Otherwise it uses the colors set in OrcaSlicer. Compare the real plastic, too.
- **Look at the print.** The dark squares need a closed top, and the light margin around the code has to stay clear.

## Good to know

- The scan check reads the model, not your print. Scan the finished part before you hand it out.
- **A Wi-Fi code lets people in.** It holds the network name, and the password if there is one. Anyone who scans it can join the network, so use a guest network for a code on display.
- **Every file made from the part holds your content:** the 3MF file, a project you save, the G-code and the print. The fields in the tab are empty again after you restart OrcaSlicer.
- QR Studio writes the part to a file for OrcaSlicer. It deletes that file 10 minutes later, before the next add, or when you first open the tab after a restart. If OrcaSlicer cannot take the file, it is not deleted after 10 minutes, so that you can import it yourself.
- The part brings its own layer height, walls and top layers. Your presets stay as they are.
- Adding to the plate hands the file to OrcaSlicer the way a second OrcaSlicer window does. That is not an official plugin function. If it fails, the tab says where the file is, and you open it with **File > Import**.

## What was checked

- Version 1.0.0 was run inside OrcaSlicer 2.5.5 on Windows on January 2, 2027, with a Bambu Lab X1 Carbon profile, a 0.4 mm nozzle and two PLA filaments:
  - **Empty plate:** the square sample was added from the tab and arrived on the plate.
  - **Plate with a part on it:** OrcaSlicer asked how to load the file. **Import geometry only** kept the first part and added the second, also after the question had been left open for two and a half minutes.
  - **Two filaments:** the sample was sliced with a prime tower.
  - **Swap by hand:** the tab named layer 13 for the pause. In a project with the pause already set there, the G-code had it on layer 13.
- Checked with automated tests only, not in these runs: the pause layer when the first layer is not 0.2 mm, pasted links without `https://`, and the gray **Add to plate** button.
- These runs did not include a print or a phone scan.
- Not tried in these runs: installing from Orca Cloud, a Wi-Fi code, adding the pause with **Add Pause** in the slider's menu, adding a filament while the tab is open, a printer profile without a pause command, other printers, OrcaSlicer's other settings for opening 3MF files, other OrcaSlicer versions, macOS and Linux.

Every option is explained in [docs/PLUGIN.md](docs/PLUGIN.md), with help for common problems at the end. Changes are in [CHANGELOG.md](CHANGELOG.md).

## License

Free and open source, GPL-3.0-or-later; see [LICENSE](LICENSE). The bundled Noto Sans Bold font is under the SIL Open Font License 1.1 ([OFL.txt](src/qr_studio/fonts/OFL.txt)).

Also on [Orca Cloud](https://cloud.orcaslicer.com/app/plugins/shared-plugins/38076cd0-727b-4ee8-a7bf-1a67065bd830).
