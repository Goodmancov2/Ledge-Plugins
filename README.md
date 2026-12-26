# Ledge Plugins

Official plugins for [Ledge](https://github.com/Goodmancov2/Ledge), a dock for the top of the Mac screen.

## Features

**Weather** shows the weather now, the next hours and the week ahead. It contacts only [Open-Meteo](https://open-meteo.com/), and needs no account or location access.

![Weather](weather.png)

With Ledge 0.7.0 or later, a small version also shows on Home when nothing else does.

**Evnia Lights** sets the Ambiglow lights of the Philips Evnia 32M2N8900: colours and blends, the artwork of the song that is playing, or the monitor's own screen matching. It needs Ledge 0.7.0 or later and has no internet access.

![Evnia Lights](evnia-lights.png)

Plugins can't see your clipboard, files, calendar or anything else on your Mac, and stop when the dock closes. Ledge installs only what is signed by its maker.

## Installation

1. Open Ledge, go to Settings and choose **Plugins** at the top.
2. Choose **Get** next to a plugin.

## Usage

- **Add a town or city:** swipe or drag Weather to the last page, or click the search icon by the dots.
- **Move between towns:** swipe, drag, click a dot or use the arrow keys.
- **Remove a town, or switch between °C and °F:** use the search page.
- **Match the lights to the screen:** set Ambiglow to Follow Video in the monitor's own menu once, then choose Screen in Evnia Lights.
- **If the lights aren't found:** check the USB-C cable, then unplug the monitor's power for 10 seconds.
- **Lights without Ledge:** use the separate [Evnia Lights app](https://github.com/Goodmancov2/Evnia-Lights). The two stay in step.
- **See untested plugins:** turn on Show beta plugins in Settings > Plugins. They are tagged Beta, untested.
- **Read how one works:** choose Read me next to it in Settings > Plugins.
- **Make your own:** follow the [guide](MAKING-PLUGINS.md) and start from the [template](template).
- **Remove a plugin:** Settings > Plugins > Remove. This deletes its data too.

Icons are from [Lucide](https://lucide.dev). Weather data is by [Open-Meteo.com](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
