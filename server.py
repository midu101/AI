import os
import uuid
import replicate
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="AI视频生成API")

# 允许跨域请求（便于手机App调用）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 设置Replicate API Token（建议从环境变量读取）
os.environ["REPLICATE_API_TOKEN"] = "你的REPLICATE_API_TOKEN"


# 请求模型
class VideoRequest(BaseModel):
    prompt: str
    duration: int = 5  # 秒，可选5或8


@app.get("/")
def read_root():
    return {"message": "AI视频生成API服务已运行"}


@app.post("/generate")
async def generate_video(request: VideoRequest):
    """调用Replicate API生成AI视频"""
    try:
        # 使用PixVerse v4.5模型（免费额度友好）[reference:4]
        input_params = {
            "prompt": request.prompt,
            "quality": "720p",  # 可选 540p, 720p, 1080p
        }

        # 调用Replicate API
        output = replicate.run(
            "pixverse/pixverse-v4.5",
            input=input_params
        )

        # output是视频URL
        video_url = output if isinstance(output, str) else output[0]

        return {
            "success": True,
            "video_url": video_url,
            "prompt": request.prompt,
            "duration": request.duration
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)