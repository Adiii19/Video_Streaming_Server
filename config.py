import os

SERVER_HOST='127.0.0.1'
SERVER_PORT=5000
DEBUG=True

VIDEO_FOLDER=os.path.join(os.path.dirname(__file__),'test_videos')
MAX_CHUNK_SIZE=1024*1024
ALLOWED_VIDEO_FORMATS={'mp4','mkv','avi','mov'}

REQUEST_TIMEOUT=30