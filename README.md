# Communicating with LLMs over LoRa

**Talk to an LLM with no cell service, no Wi-Fi, and no internet on your side of the link.**

A two-node system that carries chat traffic over a long-range LoRa radio link. The
client node is completely offline — it has a radio and nothing else. The server node
sits somewhere with connectivity and acts as the bridge to the model. Between them,
a custom chunking protocol works around the fact that LoRa packets are tiny and slow.

Built for situations where connectivity is the thing you *don't* have: remote
fieldwork, hiking and survival scenarios, and disaster-response, where infrastructure
is down but a battery-powered radio still works over several kilometres.

---

## How it works

```
[ User's browser ]                                    [ Internet ]
        |                                                   |
   localhost:5000                                           |
        |                                                   |
   client.py (Flask)                                   server.py
        |                                                   |
   USB serial 115200                                  USB serial 115200
        |                                                   |
   [ LoRa radio ]  <~~~~~~ RF link, kilometres ~~~~~~>  [ LoRa radio ]
     OFFLINE NODE                                        BRIDGE NODE
```

You type into a normal web page on a machine with no internet. The message goes out
over the radio. The bridge node receives it, queries the model, and streams the answer
back in numbered fragments that the client reassembles into a single reply.

---

## The chunking protocol

LoRa is not a TCP link. Packets are small, the air-time is slow, and pushing too fast
loses data. The transport layer here is deliberately simple and framed for that reality:

| Element | Value | Why |
|---|---|---|
| Chunk size | 150 chars | Stays inside a safe LoRa payload limit |
| Chunk header | `[3/7]` | Lets the receiver order fragments and detect loss |
| Inter-chunk delay | 2 s | Prevents radio buffer overrun on the receiving end |
| End-of-message marker | `###END###` | Signals a complete reply; ends the read loop |
| Client read timeout | 120 s | A long answer can take two minutes of air-time |
| Response cap | 200 tokens | Keeps replies short enough to actually transmit |

The client strips the `[i/n]` headers with a regex and concatenates the payloads, so
the user sees one clean answer rather than seven fragments.

A ~800-character reply becomes 6 chunks and roughly 12 seconds of transmission. The
200-token cap on the model call is a deliberate design constraint, not a default —
an unbounded answer would take minutes to arrive over the link.

---

## Repository layout

| Path | Role |
|---|---|
| `client.py` | Flask app on the offline node. Serves the chat UI, writes to serial, reassembles chunks. |
| `server.py` | Bridge node. Reads serial, queries the model, chunks and transmits the reply. |
| `templates/` | Chat interface served by the client. |
| `LoRaRF/` | LoRa radio interface layer. |
| `.env.example` | API key template. |

---

## Setup

Two machines, each with a LoRa radio on USB.

```bash
git clone https://github.com/N0ZA/Communicating-with-LLM-s-via-LoRa
cd Communicating-with-LLM-s-via-LoRa
pip install -r requirements.txt
```

**Bridge node** (needs internet):

```bash
cp .env.example .env      # add your OPENAI_API_KEY
python server.py
```

**Offline node** (no internet needed):

```bash
python client.py          # open http://localhost:5000
```

### Serial ports

Both scripts have the port hardcoded near the top. Change these to match your setup:

```python
# server.py
ser = serial.Serial('COM10', 115200, timeout=1)

# client.py
ser = serial.Serial('COM4', 115200, timeout=1)
```

On Linux/macOS these are typically `/dev/ttyUSB0` or `/dev/ttyACM0`.

---

## Design notes

**Why a bridge instead of a local model?** Running an LLM on the offline node would
remove the radio entirely, but the target hardware is battery-powered and field-portable.
Offloading inference to a node that already has connectivity keeps the offline side
cheap, light, and low-power — a radio and a laptop.

**Why raw serial instead of a mesh stack?** The chunking protocol is implemented
directly on top of the serial link, which keeps the transport transparent and easy to
instrument. Every fragment is visible and loggable on both ends.

---

## Current limitations

- **Single conversation, no history.** Each message is an independent model call.
- **No retransmission.** Chunk headers make loss *detectable*, but a dropped fragment
  is not currently re-requested.
- **Ports are hardcoded** rather than auto-detected or read from config.
- **One client per bridge.** No addressing or routing between multiple offline nodes.

## Roadmap

- ACK/NACK per chunk with selective retransmit
- Conversation history carried across turns
- Multi-node addressing so several offline clients share one bridge
- Port auto-detection and config-file setup