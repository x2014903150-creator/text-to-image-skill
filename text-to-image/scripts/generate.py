"""
Text-to-Image 核心脚本
仅负责 Step 3：参考图 + 场景描述 + 形象刻画约束 → Qwen Image 2.0 生图

Step 1（参考图反推刻画）和 Step 2（文案场景分割）由 Agent 文本分析完成，
生成的刻画描述和场景列表通过命令行参数或配置文件传入。

接入 Qwen Image 2.0（阿里云百炼 MAAS）
"""

import os
import sys
import time
import io
import base64
import json
import requests
from pathlib import Path
from PIL import Image

# ========== 配置区 ==========
API_KEY = os.environ.get("DASHSCOPE_API_KEY", "YOUR_API_KEY_HERE")
API_URL = os.environ.get("DASHSCOPE_API_URL", "https://YOUR_WORKSPACE.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation")

SKILL_DIR = Path(__file__).parent.parent
STYLE_FOLDER = SKILL_DIR / "assets" / "style_folder"
OUTPUT_DIR = Path("D:/openclaw_images")

MODEL = "qwen-image-2.0"
DEFAULT_SIZE = "1024*1024"
IMG_MAX_WIDTH = 400   # 压缩参考图最大宽度，减少 base64 大小
# ============================


# ─── 工具函数 ────────────────────────────────────────

def compress_image_for_api(image_path: str, max_width: int = IMG_MAX_WIDTH) -> tuple[bytes, Image.Image]:
    """压缩图片到指定宽度，返回 (bytes, PIL.Image)"""
    img = Image.open(image_path)
    w, h = img.size
    if w > max_width:
        img = img.resize((max_width, int(max_width * h / w)), Image.LANCZOS)
    buf = io.BytesIO()
    img = img.convert("RGB")
    img.save(buf, "JPEG", quality=80, optimize=True)
    return buf.getvalue(), img


def api_request_with_retry(payload: dict, max_retries: int = 3) -> dict:
    """带重试的 API 请求"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    for attempt in range(max_retries):
        try:
            r = requests.post(API_URL, headers=headers, json=payload, timeout=120)
            r.raise_for_status()
            return r.json()
        except requests.exceptions.ConnectionError as e:
            print(f"[API 请求重试 {attempt+1}/{max_retries}] 连接断开: {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
        except requests.exceptions.HTTPError as e:
            print(f"[API HTTP 错误] {e.response.status_code}: {e.response.text[:300]}", file=sys.stderr)
            raise
        except Exception as e:
            raise
    raise RuntimeError("API 请求全部重试失败")


def get_reference_images(max_images: int = 3) -> list:
    """加载风格文件夹参考图，返回 [(filename, base64_str)]，最多 max_images 张"""
    supported_exts = (".jpg", ".jpeg", ".png", ".webp")
    images = sorted([
        f for f in STYLE_FOLDER.iterdir()
        if f.suffix.lower() in supported_exts and not f.name.startswith("_")
    ])
    refs = []
    for img in images[:max_images]:
        img_bytes, _ = compress_image_for_api(str(img))
        b64 = base64.b64encode(img_bytes).decode("utf-8")
        refs.append((img.name, b64))
    return refs


# ─── Step 3: 参考图 + 形象刻画约束 → 生图 ───────────

def generate_image_with_style(
    scene_prompt: str,
    char_style: str,
    reference_images: list
) -> dict:
    """
    将形象刻画约束 + 参考图一起传给 Qwen Image 2.0 生成图片。

    参数：
        scene_prompt: 场景描述（Agent 从文案中提取的）
        char_style: 人物形象刻画描述（Agent 从参考图中反推的）
        reference_images: 参考图列表 [(filename, base64_str)]
    """
    # ── 构造 messages ──
    # 模型要求 exactly one text content item
    content = []
    for fname, b64 in reference_images:
        content.append({"image": f"data:image/jpeg;base64,{b64}"})

    all_text = (
        "请严格参考以上图片的风格生成新图片。\n"
        "角色画法：" + char_style + "\n\n"
        "生成内容：" + scene_prompt
    )
    content.append({"text": all_text})

    messages = [{"role": "user", "content": content}]

    payload = {
        "model": MODEL,
        "input": {"messages": messages},
        "parameters": {
            "size": DEFAULT_SIZE,
            "watermark": False,
        }
    }

    print(f"[生图] {scene_prompt[:60]}...", file=sys.stderr)

    result = api_request_with_retry(payload)

    if "output" not in result:
        raise RuntimeError(f"API 返回异常：{result}")

    choices = result.get("output", {}).get("choices", [])
    if not choices:
        raise RuntimeError(f"API 无返回结果：{result}")

    content_list = choices[0]["message"].get("content", [])
    image_url = None
    for item in content_list:
        if "image" in item:
            image_url = item["image"]
            break

    if not image_url:
        raise RuntimeError(f"未找到图片 URL：{result}")

    return {
        "url": image_url,
        "task_id": result.get("request_id", "unknown"),
    }


def download_and_save(image_data: dict, suffix: str = "") -> str:
    """下载图片并保存到 OUTPUT_DIR"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = int(time.time() * 1000)
    filename = f"t2i_{timestamp}{suffix}.png"
    save_path = OUTPUT_DIR / filename

    resp = requests.get(image_data["url"], timeout=60)
    resp.raise_for_status()

    with open(save_path, "wb") as f:
        f.write(resp.content)

    return str(save_path)


# ─── 命令行入口 ────────────────────────────────────────

def main():
    """
    用法：
    python generate.py "<场景描述>" "<人物刻画约束>" [场景序号]

    示例：
    python generate.py "妈妈在厨房低头切菜，灶台冒着热气" "纯白蛋形大头，Q版比例，极简五官..." 1
    python generate.py "一条飞龙升至云端，回头向下望" "纯白蛋形大头，Q版比例..." 2
    """
    if len(sys.argv) < 3:
        print("用法: python generate.py <场景描述> <人物刻画约束> [场景序号]", file=sys.stderr)
        sys.exit(1)

    scene_prompt = sys.argv[1]
    char_style = sys.argv[2]
    seq = sys.argv[3] if len(sys.argv) > 3 else ""

    try:
        # 加载参考图
        reference_images = get_reference_images()
        print(f"[参考图] 已加载 {len(reference_images)} 张", file=sys.stderr)

        # 生成图片
        image_data = generate_image_with_style(scene_prompt, char_style, reference_images)
        suffix = f"_{seq}" if seq else ""
        save_path = download_and_save(image_data, suffix=suffix)

        print(f"SUCCESS:{save_path}")

    except Exception as e:
        print(f"ERROR:{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
