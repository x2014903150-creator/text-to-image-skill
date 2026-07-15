# Qwen Image 2.0 API 参考
## 阿里云百炼 MAAS 平台

**Base URL**: `https://YOUR_WORKSPACE.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

**API Key**: `YOUR_API_KEY_HERE`（从阿里云百炼平台获取）

**模型**: `qwen-image-2.0`

---

## 文生图（txt2img）
```json
POST /api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer <API_KEY>
Content-Type: application/json

{
  "model": "qwen-image-2.0",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          { "text": "一只可爱的猫咪在阳光下玩耍" }
        ]
      }
    ]
  },
  "parameters": {
    "size": "1024*1024",
    "watermark": false,
    "negative_prompt": "低分辩率，低质量，模糊轮廓，手指畸形",
    "prompt_extend": true
  }
}
```

---

## 图生图 / 风格参考（img2img）
将参考图 base64 编码后放入 messages 首项 content，图片与文本 prompt 共用一条 user message，
```json
{
  "model": "qwen-image-2.0",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          { "image": "data:image/jpeg;base64,<base64字符串>" },
          { "text": "参考博主的城市街景风格" }
        ]
      }
    ]
  },
  "parameters": {
    "size": "1024*1024",
    "watermark": false
  }
}
```

---

## 响应格式

```json
{
  "request_id": "xxx",
  "output": {
    "choices": [
      {
        "message": {
          "content": [
            { "image": "https://dashscope-xxx.png?Expires=..." }
          ],
          "role": "assistant"
        },
        "finish_reason": "stop"
      }
    ]
  },
  "usage": { "image_count": 1 }
}
```

---

## 可用参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `size` | string | 图片分辨率，如 `"1024*1024"`、`"2048*2048"` |
| `watermark` | bool | 是否添加水印，默认 `false` |
| `negative_prompt` | string | 逆向提示词 |
| `prompt_extend` | bool | 是否自动扩展 prompt，默认 `true` |

---

## 常见错误

| code | 说明 |
|------|------|
| `InvalidApiKey` | API Key 无效或权限不足 |
| `BadRequest.IllegalEndpoint` | Workspace endpoint 无效 |
| `InvalidParameter` | 请求参数错误 |

**WorkspaceId**: `YOUR_WORKSPACE_ID`
**Region**: `cn-beijing`
