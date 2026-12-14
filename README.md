# Mammotion for Home Assistant

Home Assistant custom integration for Mammotion robot mowers (LUBA, YUKA and
compatible models).

## Status

**Not installable yet.** The integration depends on the Mammotion cloud SDK
(`mammotion-cloud-sdk`, import name `robotmower_sdk`), which is not published
to PyPI at this point. Until it is, installing this repository fails at load
time with `ImportError: no module named robotmower_sdk`. This repository is
published ahead of the first release.

## Planned installation (HACS)

1. HACS → Integrations → ⋮ → **Custom repositories**
2. Add `https://github.com/mammotion/Home-Assistant` with category
   **Integration**
3. Install **Mammotion**, then restart Home Assistant
4. Settings → Devices & Services → **Add Integration** → **Mammotion**, and
   sign in with your Mammotion account

## What it provides

- One official `lawn_mower` entity per mower (start / pause / dock)
- Sensors, buttons, a work-area select, a task select, a cutting-height number
  and a device tracker
- Services for planned mowing, cancelling a dock request, ending a job and
  picking work areas
- A panel for maps, work plans and job reports
- Cloud push updates, plus an optional direct connection to mowers on the local
  network

## Requirements

- Home Assistant 2024.6 or newer
- Python 3.12 (the Python bundled with Home Assistant)
- A Mammotion account with at least one mower bound to it

## License

MIT — see [LICENSE](LICENSE).

Mammotion is a trademark of its owner. This project is not affiliated with or
endorsed by Home Assistant or the Open Home Foundation.
