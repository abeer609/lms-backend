from datetime import datetime
import json
import os
from google import genai
from google.genai import types
from celery import chain, shared_task
import requests
import yt_dlp
from .models import YoutubeVideo
from django.core.files import File

SYSTEM_PROMPT = 'You are a professional teacher responsible for summarizing topics based on text content provided by the user. For each summary, highlight the main ideas in a concise and easy-to-understand manner, and include relevant examples to clarify key points. Start with "this video covers" Additionally, after short description add a clear and well-structured table of contents in a bulleted list format that outlines the main topics and subtopics covered.'


@shared_task
def download_audio(video_id):
    yt_video = YoutubeVideo.objects.get(pk=video_id)
    link = yt_video.url
    print("starting download", link)
    with yt_dlp.YoutubeDL(
        {
            "extract_audio": True,
            "outtmpl": "%(id)s.mp3",
            "format": "bestaudio",
            # "postprocessors": [
            #     {
            #         "key": "FFmpegExtractAudio",
            #         "preferredcodec": "mp3",
            #         "preferredquality": "0",
            #     }
            # ],
        }
    ) as video:
        info_dict = video.extract_info(link, download=True)
        video.download(link)

        video_title = info_dict["id"]
        video.download(link)
        file_path = video_title + ".mp3"
        # with open(file_path, "rb") as f:
        #     yt_video.audio.save(os.path.basename(file_path), File(f), save=True)
        # os.remove(file_path)
        return {"file_path": file_path, "video_id": video_id}


@shared_task
def transcribe(params):
    enpoint = "https://eastus.api.cognitive.microsoft.com/speechtotext/transcriptions:transcribe?api-version=2024-11-15"
    headers = {"Ocp-Apim-Subscription-Key": os.environ.get("AZURE_SPEECH_KEY")}
    files = {"audio": open(params["file_path"], "rb")}
    body = {"locales": ["en-US", "bn-IN"]}
    response = requests.post(enpoint, headers=headers, files=files, data=body).json()
    transcribed_text = ""
    for phrase in response["combinedPhrases"]:
        transcribed_text += phrase["text"]

    obj = YoutubeVideo.objects.get(pk=params["video_id"])
    obj.raw_response = response
    obj.text = transcribed_text
    obj.save()
    return obj.id


@shared_task
def summarize(obj_id):
    yt = YoutubeVideo.objects.get(pk=obj_id)
    client = genai.Client(
        api_key=os.environ.get("GEMINI_API_KEY"),
    )
    model = "gemini-2.5-flash"
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=yt.text),
            ],
        ),
    ]
    tools = [
        types.Tool(googleSearch=types.GoogleSearch()),
    ]
    generate_content_config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_budget=-1,
        ),
        tools=tools,
        system_instruction=[
            types.Part.from_text(
                text="""You are a professional teacher responsible for summarizing topics based on text content provided by the user. For each summary, highlight the main ideas in a concise and easy-to-understand manner, and include relevant examples to clarify key points. Start with \"this video covers\""""
            ),
        ],
    )
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=generate_content_config,
    )
    response_txt = response.parts[0].text
    yt.summarized_text = response_txt
    yt.status = "COMPLETED"
    yt.save()


def start_pipeline(video_id):
    chain(download_audio.s(video_id), transcribe.s(), summarize.s())()
