"""Neon Banana branded ComfyUI nodes using Muapi's live Nano Banana Pro routes."""

import io
import os
import time
from typing import Any

import numpy as np
import requests
import torch
from PIL import Image


BASE_URL = os.getenv("MUAPI_API_BASE_URL", "https://api.muapi.ai/api/v1").rstrip("/")
POLL_INTERVAL = float(os.getenv("MUAPI_POLL_INTERVAL", "3"))
MAX_WAIT = float(os.getenv("MUAPI_MAX_WAIT", "900"))
ASPECT_RATIOS = ["1:1", "3:4", "4:3", "9:16", "16:9", "3:2", "2:3", "5:4", "4:5", "21:9"]
RESOLUTIONS = ["1k", "2k", "4k"]


def _key(value: str = "") -> str:
    key = str(value or os.getenv("MUAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Connect a Neon Banana API Key node or set MUAPI_API_KEY.")
    return key


def _url(path: str) -> str:
    return f"{BASE_URL}/{path.lstrip('/')}"


def _check(response: requests.Response) -> None:
    if response.ok:
        return
    try:
        detail = response.json()
    except ValueError:
        detail = response.text[:500]
    raise RuntimeError(f"Muapi returned HTTP {response.status_code}: {detail}")


def _first_url(value: Any) -> str | None:
    if isinstance(value, str):
        value = value.strip()
        return value if value.startswith(("http://", "https://")) else None
    if isinstance(value, dict):
        for key in ("image", "image_url", "url", "output", "outputs", "images", "data", "result"):
            if key in value:
                found = _first_url(value[key])
                if found:
                    return found
    if isinstance(value, (list, tuple)):
        for item in value:
            found = _first_url(item)
            if found:
                return found
    return None


def _submit(api_key: str, endpoint: str, payload: dict[str, Any]) -> str:
    response = requests.post(
        _url(endpoint),
        headers={"x-api-key": api_key},
        json=payload,
        timeout=120,
    )
    _check(response)
    data = response.json()
    request_id = data.get("request_id") or data.get("id")
    if not request_id:
        raise RuntimeError(f"Muapi submission did not return a request_id: {data}")
    return str(request_id)


def _poll(api_key: str, request_id: str) -> dict[str, Any]:
    deadline = time.monotonic() + MAX_WAIT
    while time.monotonic() < deadline:
        response = requests.get(
            _url(f"predictions/{request_id}/result"),
            headers={"x-api-key": api_key},
            timeout=60,
        )
        _check(response)
        data = response.json()
        status = str(data.get("status", "")).lower()
        if status in {"completed", "complete", "success", "succeeded", "done"}:
            return data
        if status in {"failed", "failure", "error", "cancelled", "canceled"}:
            raise RuntimeError(f"Muapi request {request_id} failed: {data.get('error') or data}")
        time.sleep(POLL_INTERVAL)
    raise TimeoutError(f"Muapi request {request_id} did not finish within {MAX_WAIT:g} seconds.")


def _to_tensor(image: Image.Image):
    array = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    return torch.from_numpy(array.copy()).unsqueeze(0)


def _download_image(url: str):
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    with Image.open(io.BytesIO(response.content)) as image:
        return _to_tensor(image)


def _upload_image(api_key: str, tensor: Any) -> str:
    image = tensor.detach() if hasattr(tensor, "detach") else tensor
    if getattr(image, "dim", lambda: 0)() == 4:
        image = image[0]
    array = image.cpu().numpy().astype(np.float32)
    if array.ndim != 3 or array.shape[-1] < 3:
        raise ValueError("Expected a ComfyUI IMAGE tensor with shape [H, W, C].")
    array = np.clip(array[..., :3], 0, 1)
    buffer = io.BytesIO()
    Image.fromarray((array * 255).round().astype(np.uint8), "RGB").save(buffer, format="JPEG", quality=95)
    buffer.seek(0)
    response = requests.post(
        _url("upload_file"),
        headers={"x-api-key": api_key},
        files={"file": ("comfyui-image.jpg", buffer, "image/jpeg")},
        timeout=600,
    )
    _check(response)
    image_url = _first_url(response.json())
    if not image_url:
        raise RuntimeError("Muapi's upload response did not contain a file URL.")
    return image_url


def _run(api_key: str, endpoint: str, payload: dict[str, Any]):
    request_id = _submit(api_key, endpoint, payload)
    result = _poll(api_key, request_id)
    output_url = _first_url(result)
    if not output_url:
        raise RuntimeError(f"Muapi result did not contain an image URL: {result}")
    return _download_image(output_url), output_url, request_id


class NeonBananaApiKey:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"api_key": ("STRING", {"multiline": False, "default": ""})}}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("api_key",)
    FUNCTION = "run"
    CATEGORY = "Muapi/Neon Banana"

    def run(self, api_key):
        return (_key(api_key),)


class NeonBananaProGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "A cinematic portrait in soft morning light"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "1:1"}),
                "resolution": (RESOLUTIONS, {"default": "1k"}),
            },
            "optional": {"api_key": ("STRING", {"default": ""})},
        }

    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_url", "request_id")
    FUNCTION = "run"
    CATEGORY = "Muapi/Neon Banana"

    def run(self, prompt, aspect_ratio, resolution, api_key=""):
        key = _key(api_key)
        return _run(key, "nano-banana-pro", {
            "prompt": prompt.strip(),
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
        })


class NeonBananaProEdit:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "Keep the subject and composition; change the lighting to warm sunset"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "1:1"}),
                "resolution": (RESOLUTIONS, {"default": "1k"}),
            },
            "optional": {
                "api_key": ("STRING", {"default": ""}),
                "image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_url", "request_id")
    FUNCTION = "run"
    CATEGORY = "Muapi/Neon Banana"

    def run(self, prompt, aspect_ratio, resolution, api_key="", image=None):
        if image is None:
            raise ValueError("Connect a Load Image node to the Neon Banana Pro Edit node.")
        key = _key(api_key)
        image_url = _upload_image(key, image)
        return _run(key, "nano-banana-pro-edit", {
            "prompt": prompt.strip(),
            "images_list": [image_url],
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
        })
