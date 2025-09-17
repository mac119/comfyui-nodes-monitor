# custom_nodes/url_io.py
import io, os, numpy as np, torch, requests
from PIL import Image
from folder_paths import get_output_directory

# ---------- 工具 ----------
def _fetch_image_bytes(url: str, timeout=10, max_bytes=32*1024*1024):
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError(f"Only http(s) URLs supported: {url}")
    headers = {"User-Agent": "ComfyUI-URLLoader/1.0"}
    with requests.get(url, headers=headers, timeout=timeout, stream=True) as r:
        r.raise_for_status()
        buf = io.BytesIO()
        size = 0
        for chunk in r.iter_content(chunk_size=8192):
            if not chunk:
                continue
            size += len(chunk)
            if size > max_bytes:
                raise ValueError(f"File too large (> {max_bytes} bytes): {url}")
            buf.write(chunk)
        buf.seek(0)
        return buf

def _decode_rgba_to_image_and_mask(b: bytes):
    im = Image.open(b)
    arr = np.asarray(im, dtype=np.float32) / 255.0  # H,W,3
    img = torch.from_numpy(arr).unsqueeze(0)        # 1,H,W,3
    return img.clamp(0,1)

# ---------- 节点1：URL 加载 ----------
class LoadImagesFromURL:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "url":  ("STRING", {"default": "https://example.com/sample.png"}),
            },
            "optional": {
            "timeout_s": ("INT", {"default": 10, "min": 1, "max": 120}),
            "max_bytes": ("INT", {"default": 33554432, "min": 1024, "max": 268435456}), # 32MB
        }}

    # 输出：IMAGE 列表（或 batch），MASK 列表，URL 列表
    RETURN_TYPES = ("IMAGE", "STRING", )
    RETURN_NAMES  = ("image", "url")

    FUNCTION = "run"
    CATEGORY = "IO/URL"

    def run(self, url, timeout_s=10, max_bytes=33554432):
        try:
            b = _fetch_image_bytes(url, timeout=timeout_s, max_bytes=max_bytes)
            img = _decode_rgba_to_image_and_mask(b)
            return (img, url)
        except Exception as e:
            print(e)
            raise ValueError(f"url can not be processed successfully")


NODE_CLASS_MAPPINGS = {
    "LoadImagesFromURL": LoadImagesFromURL,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "LoadImagesFromURL": "Load Images from URL(s)",
}

