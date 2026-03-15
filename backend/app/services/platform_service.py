import os
import httpx
from abc import ABC, abstractmethod
from typing import Dict


class PlatformPublisher(ABC):
    """Abstract base class for social platform publishers."""

    @abstractmethod
    def publish(self, video_path: str, title: str, description: str) -> Dict:
        """Publish a video. Returns {"post_id": "...", "url": "..."}"""
        raise NotImplementedError


class InstagramReelsPublisher(PlatformPublisher):
    """Publishes to Instagram Reels via the Instagram Graph API."""

    def __init__(self, access_token: str, account_id: str):
        self.access_token = access_token
        self.account_id = account_id
        self.base_url = "https://graph.instagram.com/v19.0"

    def publish(self, video_path: str, title: str, description: str) -> Dict:
        # Step 1: Create media container
        container_resp = httpx.post(
            f"{self.base_url}/{self.account_id}/media",
            params={
                "media_type": "REELS",
                "video_url": video_path,
                "caption": f"{title}\n\n{description}",
                "access_token": self.access_token,
            },
        )
        container_resp.raise_for_status()
        container_id = container_resp.json()["id"]

        # Step 2: Publish the container
        publish_resp = httpx.post(
            f"{self.base_url}/{self.account_id}/media_publish",
            params={
                "creation_id": container_id,
                "access_token": self.access_token,
            },
        )
        publish_resp.raise_for_status()
        post_id = publish_resp.json()["id"]
        return {
            "post_id": post_id,
            "url": f"https://www.instagram.com/reel/{post_id}/",
        }


class YouTubeShortsPublisher(PlatformPublisher):
    """Publishes to YouTube Shorts via the YouTube Data API v3."""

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

    def publish(self, video_path: str, title: str, description: str) -> Dict:
        access_token = self._get_access_token()

        # Upload using resumable upload
        with open(video_path, "rb") as f:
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

        # Initiate resumable upload
        init_resp = httpx.post(
            "https://www.googleapis.com/upload/youtube/v3/videos",
            headers=headers,
            params={"uploadType": "resumable", "part": "snippet,status"},
            json=metadata,
        )
        init_resp.raise_for_status()
        upload_url = init_resp.headers["Location"]

        # Upload video bytes
        upload_resp = httpx.put(
            upload_url,
            content=video_data,
            headers={"Content-Type": "video/mp4"},
        )
        upload_resp.raise_for_status()
        video_id = upload_resp.json()["id"]

        return {
            "post_id": video_id,
            "url": f"https://www.youtube.com/shorts/{video_id}",
        }


def get_publisher(platform: str, account_id: str) -> PlatformPublisher:
    """Factory function to get the right publisher for a platform."""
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
