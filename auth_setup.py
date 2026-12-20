"""Run once to authorize your YouTube channel and save token.json locally."""
from server import get_youtube_service

if __name__ == "__main__":
    yt = get_youtube_service()
    ch = yt.channels().list(part="snippet", mine=True).execute()
    title = ch["items"][0]["snippet"]["title"] if ch.get("items") else "Unknown"
    print(f"Autenticado com sucesso no canal: {title}")
