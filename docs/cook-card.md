# Masterbuilt & Kamado Joe Cook Card

A Lovelace card for Masterbuilt Gravity Series and Kamado Joe grills: live cook state, **setpoint controls**, a chart pinned to the cook rather than to an arbitrary window, and a picker for every past cook — including ones from before Home Assistant knew the grill existed.

Companion to the [masterbuilt-gravity-ha](https://github.com/lucvan/masterbuilt-gravity-ha) integration, which it requires.

<img src="https://raw.githubusercontent.com/lucvan/masterbuilt-cook-card/main/images/screenshot.png" alt="Masterbuilt Cook Card — live cook with chart, probe row, and setpoint controls" width="360">

Not affiliated with, endorsed by, or supported by Masterbuilt, Kamado Joe, or Middleby.

## Why a card at all

Home Assistant's built-in `history-graph` is good, and this card uses it by default for the live view. What it cannot do is the reason this exists:

- **It has no start/end window.** `hours_to_show` always ends at *now*, so it cannot display a cook that finished last Tuesday.
- **It only knows what Recorder has.** Cooks from before you installed the integration, or from while Home Assistant was down, or since purged, are not in the database at all — but they are still in Masterbuilt's cloud at roughly 10-second resolution.

So the card drives the built-in graph for live cooks (native look, HA's own tooltips and theming), and draws its own chart for historic ones, where the data comes back from an action response rather than the database.

## Requires

- [masterbuilt-gravity-ha](https://github.com/lucvan/masterbuilt-gravity-ha) v0.5.0 or newer — the card calls its `list_cooks` and `get_cook_history` actions. **Kamado Joe grills need v0.7.0 or newer**, which is where brand support was added
- The card adapts itself to the grill: a Kamado Joe has no hopper, so that row is left out of the state timeline, and it charts in whatever unit the grill is set to
- Home Assistant 2024.11+

## Install

Included with masterbuilt-gravity-ha v0.9.0+. No separate dashboard repository is needed.
The integration serves the card and registers its versioned JavaScript module in
Home Assistant's dashboard resources at setup. Restart Home Assistant after upgrading.

For YAML-managed resources, add this under `lovelace.resources` in your configuration:

```yaml
- url: /masterbuilt_gravity/masterbuilt-cook-card.js?v=0.9.0
  type: module
```

### Migrating from the separate HACS card

Storage-mode resources using `/hacsfiles/masterbuilt-cook-card/masterbuilt-cook-card.js`
are migrated automatically; existing `custom:masterbuilt-cook-card` dashboard configs
and device IDs stay unchanged. Remove the separate card download from HACS after
upgrading, restart Home Assistant, and refresh the browser. For YAML resources,
replace the old URL yourself and load only one copy of the card.

The bundled card is v0.4.0, imported from lucvan/masterbuilt-cook-card commit
`ffe7e64`. Its MIT license and Luc Van copyright are retained by this repository.
The JavaScript file is the source and artifact; no build step is needed.

## Use

Add the card and point it at your grill's device:

```yaml
type: custom:masterbuilt-cook-card
device: 1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d
title: Smoker
```

The device id is in the URL of the device page (*Settings → Devices & Services → Masterbuilt Gravity → your grill*). Everything else is discovered from it — the card finds its entities through the entity registry, so you never list them.

### Options

| Option | Default | |
|---|---|---|
| `device` | *required* | Device id of the grill |
| `title` | `Cook` | Card heading |
| `probes` | every slot the grill has | Which probes to show. Unset, the card shows each probe slot your grill has an entity for — a [model profile](https://github.com/lucvan/masterbuilt-gravity-ha#model-profiles) can leave slots out. Set a list to pin it |
| `live_chart` | `native` | `native` uses Home Assistant's `history-graph`. `custom` draws the card's own chart with per-series styling |
| `show_targets` | `true` | Plot each probe's target alongside it, dashed in the probe's colour. Only appears while a target is actually set |
| `controls` | `true` | Show setpoint steppers for the grill and plugged-in probes. Hidden automatically when the integration is [read-only](https://github.com/lucvan/masterbuilt-gravity-ha#read-only-mode) |
| `hide_temps_when_off` | `false` | Show the grill and probe temperatures as — while the grill reports it is off. The cloud can keep a believable last reading after shutdown; turn this on if you'd rather not see it. Only the current readings change — the chart and history are unaffected, and so is what the integration reports |
| `timeline` | `true` | Show the state timeline at the bottom of the card |
| `timeline_roles` | power, heating, engaged, atTemp, door, problem | Which states the timeline shows |
| `default_mode` | `live` | `live` or `history` |
| `max_points` | `400` | Points per series when fetching a cook |
| `idle_hours` | `2` | Hours the live chart shows when no cook is running |
| `min_hours` | `0.5` | Floor for the live window, so a just-lit grill isn't charted over 4 minutes |
| `entities` | *auto* | Override discovery: `{grill: sensor.x, target: sensor.y, probe1: …}` |

### `live_chart: native` vs `custom`

`native` embeds Home Assistant's own history-graph and sizes `hours_to_show` to the cook so far, refreshed as it runs. You get HA's tooltips, theming, and interactions, and the card stays out of the charting business.

`custom` draws an SVG instead, with the styling this card ships: grill in thick red, target in thin dashed yellow, probes in blue/green/purple/orange, and a crosshair readout. Use it if you want the live and history views to look identical, or want per-series colours and widths that `history-graph` does not offer.

History mode always uses the custom chart — the built-in one cannot show an arbitrary past window.

## Setting temperatures

With integration **v0.6.0+**, the card shows a **Set temperatures** row: a −/+ stepper for the grill and for each plugged-in probe, in the grill's own unit. Tapping a stepper calls the integration's `number` entities, which write to the grill over the cloud; the value shows dimmed until the grill confirms the change (a few seconds).

Turn the controls off with `controls: false`. Power on/off is not offered — the integration does not implement it.

## State timeline

Below the chart, a band per state — power, heating, engaged, at-temperature, hopper door, problem, plus the error sensor. Home Assistant draws non-numeric entities as coloured bars, so this reads as a timeline of what the grill was doing, not a line graph.

It is windowed to the cook like the chart above it, and it is live-only: the built-in graph has no start/end window, so it cannot be pinned to a cook that has already finished.

Turn it off with `timeline: false`, or pick the states with `timeline_roles`.

## History mode

Switching to **History** lists every cook the cloud still holds, newest first, with date and duration. Picking one loads it.

The card shows where the data came from — `recorder` when your own database covered the cook, `cloud` when it had to be fetched from Masterbuilt. That decision is the integration's; see its README for the rule.

## Stale-data warning

When `binary_sensor.<grill>_stale_data` is on, the card shows a banner across the top. That sensor exists because the grill can carry on cooking while its WiFi module wedges — the cloud then serves a frozen shadow that eventually reads "off" while the meat is still cooking. Take the banner seriously and check the grill physically.

## Contributing

Pull requests are welcome. One firm rule: this card is built for [masterbuilt-gravity-ha](https://github.com/lucvan/masterbuilt-gravity-ha) and must always work with it.

Support for another grill integration is welcome **as an addition** — its domain or entity names alongside this integration's — provided `masterbuilt_gravity` stays the default and nothing changes about how the card finds that integration's entities. A change that would make an existing user edit their card config won't be merged.

## License

MIT — see [LICENSE](../LICENSE).
