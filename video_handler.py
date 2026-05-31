import os
import mimetypes
from pathlib import Path
from typing import Tuple, Optional, Dict
from config import  VIDEO_FOLDER,MAX_CHUNK_SIZE,ALLOWED_VIDEO_FORMATS

class VideoHandler:

    def get_video_path(filename:str)->Optional[str]:
        if'.'not in filename:
            return None
        
        file_ext=filename.split('.')[-1].lower()

        if file_ext not in ALLOWED_VIDEO_FORMATS:
            return None
        
        full_path=os.path.join(VIDEO_FOLDER,filename)

        try:
            full_path=os.path.abspath(full_path)
            video_folder_abs=os.path.abspath(VIDEO_FOLDER)

            if not full_path.startswith(video_folder_abs):
                return None
            
        except Exception:
            return None
        
        if not os.path.isfile(full_path):
            return None
        
        return full_path
    
    @staticmethod
    def get_file_size(filepath:str)->int:
        return os.path.getsize(filepath)

    @staticmethod
    def get_mime_type(filepath:str)->str:
        mime_type,_=mimetypes.guess_type(filepath)
        return mime_type or 'application/octet-stream'
    
    @staticmethod
    def parse_range_header(range_header:str,file_size:int)->Optional[Tuple[int,int]]:
        try:
            if not range_header.startswith('bytes='):
                return None
            
            range_str=range_header[6:]

            if range_str.startswith('-'):
                suffix_length=int(range_str[1:])
                start=max(0,file_size-suffix_length)
                end=file_size-1
                return (start,end)
            
            if '-' in range_str:
                start_str,end_str=range_str.split('-',1)

                start=int(start_str) if start_str else 0
                end=int(end_str) if end_str else file_size-1

                if start>end or start <0 or end>=file_size:
                    return None
                
                return (start,end)
            
            return None
        
        except(ValueError,IndexError,AttributeError):
            return None
        
    @staticmethod
    def read_range(filepath: str,start:int,end:int,chunk_size:int=MAX_CHUNK_SIZE):
        with open(filepath,'rb')as f:
            f.seek(start)

            bytes_to_read=(end-start)+1

            while bytes_to_read>0:
                bytes_in_chunk=min(chunk_size,bytes_to_read)

                chunk=f.read(bytes_in_chunk)
                if not chunk:
                    break

                bytes_to_read-=len(chunk)
                yield chunk

    def get_range_headers(filepath:str,start:int,end:int)->Dict[str,str]:
            file_size=VideoHandler.get_file_size(filepath)
            content_length=(end-start)+1

            return{
                'Content-Range':f'bytes {start}-{end}/{file_size}',
                'Content-Length': str(content_length),
                'Content-Type':VideoHandler.get_mime_type(filepath),
                'Accept-Ranges':'bytes',
                'Cache-Control':'no-cache,no-store,must-revalidate'
            }


