import yt_dlp

# Private liked videos playlist link
PLAYLIST_URL = "https://www.youtube.com/playlist?list=LL"  # Replace with your own if different

ydl_opts = {
    'format': 'bestaudio/best',
    'outtmpl': '%(title)s.%(ext)s',  # Save as video title
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '320',  # Highest MP3 quality
    }],
    'noplaylist': False,   # Download entire playlist
    'cookiefile': 'cookies.txt',  # Needed for private playlists
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([PLAYLIST_URL])
