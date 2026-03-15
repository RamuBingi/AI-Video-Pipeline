"""
Social platform publishing tools.
Mirrors the backend's platform_service.py but operates from the AI layer context.
"""
import os
import httpx
from abc import ABC, abstractmethod
from typing import Dict


class PlatformPublisher(ABC):
    @abstractmethod
    def publish(self, video_url: str, title: str, description: str) -> Dict:
        raise NotImplementedError


class InstagramReelsPublisher(PlatformPublisher):
    def __init__(self, access_token: str, account_id: str):
        self.access_token = access_token
        self.account_id = account_id

    def publish(self, video_url: str, title: str, description: str) -> Dict:
        base = "https://graph.instagram.com/v19.0"

        container = httpx.post(
            f"{base}/{self.account_id}/media",
            params={
                "media_type": "REELS",
                "video_url": video_url,
                "caption": f"{title}\n\n{description}",
                "access_token": self.access_token,
            },
        )
        container.raise_for_status()
        container_id = container.json()["id"]

        publish = httpx.post(
            f"{base}/{self.account_id}/media_publish",
            params={"creation_id": container_id, "access_token": self.access_token},
        )
        publish.raise_for_status()
        post_id = publish.json()["id"]
        return {"post_id": post_id, "url": f"https://www.instagram.com/reel/{post_id}/"}


class YouTubeShortsPublisher(PlatformPublisher):
    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token

    def _get_access_token(self) -> str:
        resp = httpx.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": self.refresh_token,
                "grant_type": "refresh_token",
            },
        )
        resp.raise_for_status()
        return resp.json()["access_token"]

    def publish(self, video_url: str, title: str, description: str) -> Dict:
        import tempfile
        import urllib.request

        access_token = self._get_access_token()

        # Download video to upload to YouTube
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            tmp_path = tmp.name
        urllib.request.urlretrieve(video_url, tmp_path)

        with open(tmp_path, "rb") as f:
            video_data = f.read()

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        metadata = {
            "snippet": {
                "title": f"{title} #Shorts",
                "description": f"{description}\n\n#Shorts",
                "categoryId": "22",
            },
            "status": {"privacyStatus": "public"},
        }

        init_resp = httpx.post(
            "https://www.googleapis.com/upload/youtube/v3/videos",
            headers=headers,
            params={"uploadType": "resumable", "part": "snippet,status"},
            json=metadata,
        )
        init_resp.raise_for_status()
        upload_url = init_resp.headers["Location"]

        upload_resp = httpx.put(upload_url, content=video_data, headers={"Content-Type": "video/mp4"})
        upload_resp.raise_for_status()
        video_id = upload_resp.json()["id"]

        os.unlink(tmp_path)
        return {"post_id": video_id, "url": f"https://www.youtube.com/shorts/{video_id}"}


def get_publisher(platform: str, account_id: str) -> PlatformPublisher:
    if platform == "instagram_reels":
        return InstagramReelsPublisher(
            access_token=os.environ.get("INSTAGRAM_ACCESS_TOKEN", ""),
            account_id=account_id,
        )
    elif platform == "youtube_shorts":
        return YouTubeShortsPublisher(
            client_id=os.environ.get("YOUTUBE_CLIENT_ID", ""),
            client_secret=os.environ.get("YOUTUBE_CLIENT_SECRET", ""),
            refresh_token=os.environ.get("YOUTUBE_REFRESH_TOKEN", ""),
        )
    else:
        raise ValueError(f"Unsupported platform: {platform}")
