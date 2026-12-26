# FrankenFox SDR: MeshCore and Meshtastic feasibility

## H2 v0.9: what works in software

The new **Receive > Mesh Survey** external app reuses the existing receive-only
Capture baseband with a fixed 750 kS/s output sample rate and no recording.
Its threshold uses relative peak-power reports (upstream DSP approximately
100 ms windows); gain and frequency changes reset the statistics and discard
three settling reports. The fraction above threshold is **not** measured airtime,
packet count or proof of LoRa. Other signals may trigger it; noise and gain
matter. Reset between comparisons; reports stop accumulating after 1,000,000.
The Spectrum app has a dedicated FF_AU_MESH preset for the 915–928 MHz band.
Both tools still require H2 hardware testing.

The NSW community MeshCore reference lists these RF profiles; the survey app
uses their centre frequencies only, not their modem parameters.

| Profile | Centre MHz | Bandwidth kHz | SF | CR |
|---|---:|---:|---:|---:|
| AU Mid | 915.075 | 125 | 9 | 4/5 |
| AU Narrow | 916.575 | 62.5 | 7 | 4/8 |
| AU Wide | 915.800 | 250 | 11 | 4/5 |

These are reception presets, not a guarantee of current local activity.
Meshtastic's ANZ band is 915–928 MHz; frequency depends on the modem
preset and frequency slot. Read the centre frequency from your own node
or the official slot calculator and tune manually. Generic AU band-centre
presets are only starting points, not defaults for either network.

## Native port vs separate LoRa module

HackRF One is a half-duplex SDR. The H2 runs PortaPack applications on the M0
and signal-processing images on the M4. There is no dedicated SX126x/SX127x
LoRa modem in this hardware. Meshtastic runs on supported microcontroller
boards with LoRa transceivers; MeshCore has a portable C++ routing layer
but a supported radio/board implementation is still required.
MeshCore and Meshtastic use different networking protocols; a common LoRa
physical layer alone does not make them interoperable.

A native SDR implementation would require a tuned chirp spread-spectrum
receiver, synchronisation, spreading-factor and bandwidth support, demodulation,
error correction, packet framing and benchmarking on the LPC43xx. For
transmission and routing, modulation, timing, persistent node storage, key
management and compliance testing would also be required. No native node
or packet decoder is implemented by v9. A useful research milestone is
a receive-only chirp classifier validated against generated test vectors and
recordings of the developer's own nodes, before attempting interoperable framing.

The other route is a separate supported 915 MHz LoRa device with its regular
firmware. Meshtastic documents its client API over serial/TCP/BLE; MeshCore
offers companion firmware and serial interfaces. The lower-risk first prototype
would connect the companion to a PC and use its supported API. H2 USB is normally
a device connection; two USB devices cannot be assumed to communicate directly.
A direct H2 client would require a confirmed exposed UART or other host-capable
interface and correct logic-level/power design on the specific board.
No companion bridge or hardware modification is included in v9.

## Primary references and community profile reference

- HackRF One specifications: https://greatscottgadgets.com/hackrf/one/
- Meshtastic supported boards: https://meshtastic.org/docs/hardware/devices/
- Meshtastic radio configuration: https://meshtastic.org/docs/configuration/radio/lora/
- Meshtastic frequency slot calculator: https://meshtastic.org/docs/overview/radio-settings/
- Meshtastic device client API: https://meshtastic.org/docs/development/device/client-api/
- MeshCore upstream source: https://github.com/meshcore-dev/MeshCore
- MeshCore FAQ: https://docs.meshcore.io/faq/
- NSW Mesh community frequency profiles: https://nswmesh.au/meshcore/frequency/
- Existing Mayhem LoRa receiver feature request: https://github.com/portapack-mayhem/mayhem-firmware/issues/400
