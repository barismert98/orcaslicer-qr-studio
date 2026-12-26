# Changelog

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
