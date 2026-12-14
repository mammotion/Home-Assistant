# Mammotion for Home Assistant

This package adds your Mammotion mower to Home Assistant. After installation you can sign in, open the Mammotion panel, and start, pause, or send the mower home.

Home Assistant **2024.2 or newer** is required. Use the same Mammotion account that is already paired with the mower in the Mammotion app. This package uses the production cloud. Do not install a test package on the same Home Assistant.

You only need a command line for copying the files, and later only if the SDK has to be replaced. Adding the integration is done in the Home Assistant interface.

## 1. Copy the plugin

The zip contains a `mammotion` folder and this file, `mammotion-install-instruction.md`.

Unzip into the Home Assistant **config** directory, so the plugin lands in `custom_components/mammotion/`. That folder must include `wheels/mammotion_cloud_sdk-*.whl`.

**Home Assistant OS** (Green, Yellow, or Home Assistant OS on a Pi or NUC). The config directory is `/config`. Use the Terminal & SSH add-on:

```bash
cd /config
unzip -o mammotion-ha-plugin-1.1.0-production.zip -d custom_components
```

**Home Assistant Container (Docker).** Unzip on the computer that holds the config folder you mounted into the container. If that folder is `./config`:

```bash
cd /path/to/config
unzip -o mammotion-ha-plugin-1.1.0-production.zip -d custom_components
```

**Home Assistant Core (Python, no Docker).** Unzip into the configuration directory, the folder that contains `configuration.yaml`:

```bash
cd /path/to/your/config
unzip -o mammotion-ha-plugin-1.1.0-production.zip -d custom_components
```

Unzipping also places `mammotion-install-instruction.md` inside `custom_components`. Home Assistant does not load that file. You can delete it after installation.

If you see `mammotion/` next to `configuration.yaml` instead of inside `custom_components/`, move it:

```bash
mkdir -p custom_components
mv mammotion custom_components/
```

## 2. Uninstall the old SDK, then restart

Do this when this Home Assistant already has Mammotion installed, including a test package. Version 1.1.0 does not replace an SDK that is already 1.1.0, so the old cloud environment would stay in place.

Home Assistant OS Terminal & SSH, or a shell on the Docker host:

```bash
docker exec -it homeassistant python3 -m pip uninstall -y mammotion-cloud-sdk
```

Home Assistant Core in a virtual environment, or a shell that is already inside the container:

```bash
python3 -m pip uninstall -y mammotion-cloud-sdk
```

A first install on a clean Home Assistant can skip this step.

## 3. Restart Home Assistant

**In the interface (every setup):** Settings → System → Restart.

**Container, from the Docker host,** if you prefer a command. The container name is often `homeassistant`:

```bash
docker restart homeassistant
```

## 4. Add the integration

Settings → Devices & services → Add integration, then search for **Mammotion**.

The first time the integration loads, Home Assistant installs the SDK from the wheel in this package. You do not run a separate install command.

Choose **Cloud** or **Local**, then sign in with the same Mammotion account as the mobile app. Keep that browser tab open until it returns to Home Assistant.

- **Cloud:** pick a mower that is online and whose model is supported. An offline mower, or a model this package does not support, cannot be selected.
- **Local network:** the mower must be on the same network as Home Assistant, and port **7681** must be reachable. Pick it from the list, or enter its LAN IP. The short ticket is issued for Home Assistant's LAN address. If that address changes, sign in again.

Open **Mammotion** in the sidebar. The panel shows status, the lawn map, and the job controls.

## 5. Install the wheel by hand only if startup failed

Use this section when the log says the SDK wheel failed to install, or `robotmower_sdk` cannot be imported.

After the uninstall in step 2, restart Home Assistant. It installs `custom_components/mammotion/wheels/mammotion_cloud_sdk-*.whl` on startup. Run the install command below only when that automatic install fails.

Pick the block that matches where you run the command.

### Container

Home Assistant OS Terminal & SSH, or a shell on the Docker host. These commands run inside the `homeassistant` container:

```bash
docker exec -it homeassistant python3 -m pip install --upgrade --no-deps \
  /config/custom_components/mammotion/wheels/mammotion_cloud_sdk-*.whl
```

Restart Home Assistant, then confirm the SDK:

```bash
docker exec -it homeassistant python3 -c "import robotmower_sdk; print(robotmower_sdk.__file__)"
```

The path should be under Home Assistant `site-packages`, and the command should not raise an error.

### Not a container

Home Assistant Core in a virtual environment, or a shell that is already inside the Home Assistant container. Run these with that same Python. Use the config path from step 1 if it is not `/config`:

```bash
python3 -m pip install --upgrade --no-deps \
  /config/custom_components/mammotion/wheels/mammotion_cloud_sdk-*.whl
```

Restart Home Assistant, then confirm the SDK:

```bash
python3 -c "import robotmower_sdk; print(robotmower_sdk.__file__)"
```
