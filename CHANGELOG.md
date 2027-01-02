# Changelog

## 1.0.0 (2027-01-02)

### New
- The tab has two columns on a wide window. The picture, the scan check and **Add to plate** stay in view while you change the options.
- The tab says when your project already holds objects, before you press **Add to plate**.
- After an add, the tab says what to do next: set the bed type, slice, and add the pause if you swap by hand. When the part can land on another one, it names the key that moves them apart, Shift+A.
- The tab warns you when your printer profile has no pause command, before you print without an AMS, and says not to print yet.
- **How to print it** is open from the start. It begins with the filaments and lists only the steps for your way of printing: with an AMS, or with a swap by hand.
- With one filament in the project, the tab says how to print with an AMS instead.
- The tab shows the size of the finished part, and the color of each filament you pick.
- For a Wi-Fi code, the tab says that anyone who scans it can join the network.
- The tab has the logo and a line that says what it makes.

### Changed
- "One filament, with a pause to swap it" is now called **No AMS: swap the filament by hand at a pause**. You always need two filaments, a light one and a dark one.
- The README and the reference use the same names as the tab, and say only what was checked. **Code size** is now described correctly: it is the code without its light margin.

### Fixed
- A long link or text is no longer cut when you paste it. Before, a link stopped at 300 characters, and the cut code still passed the scan check.
- For a swap by hand, the picture shows the white plate and dark code that the scan check assumes.
- A filament without a color in OrcaSlicer no longer fails the scan check. The check assumes white or black for it, and the tab says so.
- A filament, color or printer you change in OrcaSlicer now reaches the tab. Before, the tab kept the list from when it was first opened, until a restart.
- With two filaments of the same color, the tab no longer picks one of them for both the plate and the code.
- When the code filament is lighter than the plate filament, the tab says so. Before, it only said that the code does not read.
- The picture of the earlier code disappears when the content is incomplete.
- Turning the swap by hand off brings back the style and the side the code faced. Going back from **Raised modules** to **Flush inlay** brings back the side too.
- A saved file names OrcaSlicer 2.5.5 when the running version is missing, blank or cannot be read.
- For a swap by hand, the tab names the right layer for the pause when the first layer is thicker than 0.2 mm. Before, it could name one layer too early, and the dark filament would have covered the whole plate.
- A profile link pasted without `https://`, such as `instagram.com/yourname`, now opens the profile. Before, it became a link that leads nowhere. A profile name with a space or a slash is refused with a message.
- A link with a port, such as `example.com:8080`, gets its `https://` too.
- **Add to plate** is gray while it cannot be used. Before, it looked ready.

## 0.3.0: first public release (2026-12-26)

### New
- The tab picks the lightest filament for the plate and the darkest for the code when it opens.
- After **Add to plate** on an occupied plate, the tab says what to choose when OrcaSlicer asks how to load the file.
- A short **How to print it** section at the bottom of the tab, for two filaments and for one filament with a pause.
- A new logo and tab icon.
- Licensed under GPL-3.0-or-later; the license file is inside the plugin package.

### Fixed
- The file handed to OrcaSlicer now waits 10 minutes before it is deleted. Before, it went after 2 minutes, so a load question left open longer failed.
- **Add to plate** stays disabled until the preview of your latest edit is back.
- A Wi-Fi network name is used exactly as typed; the tab warns when it starts or ends with a space.
- A nozzle other than 0.4 mm is named under the preview, before **Add to plate** refuses it.
- The tab no longer asks for one particular build plate type.
- Text fields have length limits.

## 0.2.0 (2026-11-21, not released)

### New
- More keychain options:
  - Keyring: none, hole in the corner, hole inside, round tab, hanging loop or strap slot
  - Hole size: 4, 5 or 6 mm
  - Position: left, right or top
  - Thickness: 2 to 4 mm
  - Corners: round, chamfered or sharp, with a radius of 0 to 6 mm
- Keychain settings saved by 0.1.0 are still read.

## 0.1.0 (2026-11-16, not released)

### New
- First version: ten content types, square plate, keychain and coaster, flush inlay or raised modules, one filament with a named pause layer, a caption, a scan check of the built part, and one click to the plate.
