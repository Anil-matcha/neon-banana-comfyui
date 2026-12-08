# Neon Banana ComfyUI Nodes for Muapi

ComfyUI custom nodes branded for the [Neon Banana page](https://muapi.ai/neon-banana). The name and a Muapi route are unconfirmed; these nodes currently call Muapi's live Nano Banana Pro routes and do not claim Neon Banana support. They use `nano-banana-pro` and `nano-banana-pro-edit` until a verified Neon Banana route and schema exist.

## Related Projects

- [Neon Banana API page](https://muapi.ai/neon-banana) — current status and availability.
- [Nano Banana 3 API watchlist](https://muapi.ai/nano-banana-3) — related watchlist page.
- [Nano Banana API](https://muapi.ai/nano-banana-api) — available Nano Banana models and API details.
- [Neon Banana API examples](https://github.com/Anil-matcha/neon-banana-api) — Python and cURL examples for the live Pro routes.
- [Neon Banana MCP](https://github.com/Anil-matcha/neon-banana-mcp) — call the same routes from MCP clients.
- [Neon Banana n8n node](https://github.com/Anil-matcha/neon-banana-n8n) — automate the same routes in n8n.
- [Muapi ComfyUI integration](https://github.com/SamurAIGPT/muapi-comfyui) — the full multi-model custom node pack.

## Included nodes

| Node | What it does |
| --- | --- |
| Neon Banana API Key | Provides a Muapi API key to the generation nodes. |
| Neon Banana Pro Generate | Submits to the live Pro text-to-image route, waits for completion, and returns an `IMAGE`, output URL, and request ID. |
| Neon Banana Pro Edit | Uploads a connected ComfyUI `IMAGE`, submits to the live Pro edit route, waits for completion, and returns the edited `IMAGE`, output URL, and request ID. |

The nodes call Muapi's asynchronous API and poll until the request completes. Generation and editing can spend Muapi credits.

## Install

Copy this repository into ComfyUI's custom nodes directory and install its dependencies using the same Python environment as ComfyUI:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Anil-matcha/neon-banana-comfyui.git
python -m pip install -r neon-banana-comfyui/requirements.txt
```

Restart ComfyUI. Import a sample graph from `workflows/` with **File → Load**.

## API key

Connect **Neon Banana API Key** to either generation node. You can also set `MUAPI_API_KEY` in the ComfyUI process environment or configure the Muapi CLI. The node's key input takes precedence over the environment variable.

Create a key at [muapi.ai/access-keys](https://muapi.ai/access-keys). Do not save a real key into a workflow you plan to share.

## Workflows

- `workflows/NeonBananaPro_TextToImage.json` — prompt → live Nano Banana Pro image → Preview Image.
- `workflows/NeonBananaPro_ImageEdit.json` — Load Image + edit prompt → live Nano Banana Pro Edit image → Preview Image.

The edit node uploads its connected image to Muapi's file upload endpoint before submitting the edit, so a separate public image host is not required.

## API contract

| Operation | Route | Request fields |
| --- | --- | --- |
| Generate | `POST /api/v1/nano-banana-pro` | `prompt`, `aspect_ratio`, `resolution` |
| Edit | `POST /api/v1/nano-banana-pro-edit` | `prompt`, `images_list`, `aspect_ratio`, `resolution` |
| Upload a connected image | `POST /api/v1/upload_file` | multipart `file` |
| Poll a task | `GET /api/v1/predictions/{request_id}/result` | — |

The documented aspect ratios are `1:1`, `3:4`, `4:3`, `9:16`, `16:9`, `3:2`, `2:3`, `5:4`, `4:5`, and `21:9`. Resolutions are `1k`, `2k`, and `4k`. Check the [Nano Banana API page](https://muapi.ai/nano-banana-api) for current Pro route availability and pricing. Do not infer Neon Banana support from these nodes.

## Requirements

Python 3.9+, `requests`, `Pillow`, `numpy`, and ComfyUI's installed PyTorch runtime.

## License

MIT
