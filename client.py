import requests
import os 
from typing import Optional
from config import SERVER_HOST,SERVER_PORT,REQUEST_TIMEOUT

class VideoStreamClient:

    def __init__(self,server_url:str=f'http://{SERVER_HOST}:{SERVER_PORT}'):
        self.server_url=server_url
        self.session=requests.Session()

    def get_file_size(self,filename:str)->Optional[int]:
        try:
            headers={'Range':'bytes=0-0'}
            response=self.session.head(
                f'{self.server_url}/videos/{filename}',
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            if response.status_code in [200,206]:

                content_range=response.headers.get('Content-Range')
                if content_range:
                    total_size=int(content_range.split('/'[-1]))
                    return total_size
                
                content_length = response.headers.get('Content-Length')
                if content_length:
                    return int(content_length)
            
            return None
        
        except Exception as e:
            print(f"Error getting file size:{e}")
            return None
        
    def download_video(
            self,
            filename:str,
            output_path:str,
            chunk_size:int=1024*1024,
            resume:bool=True

    )->bool:
        try:
            start_byte=0
            if os.path.exists(output_path) and resume:
                start_byte=os.path.getsize(output_path)
                print(f"Resuming from byte{start_byte}")

            total_size=self.get_file_size(filename)
            if not total_size:
                print("could not determine the file size")
                return False
            
            print(f"Total file size :{total_size/(1024*1024):.2f}MB")

            response=self.session.get(
                f'{self.server_url}/videos/{filename}',
                headers=headers,
                timeout=REQUEST_TIMEOUT,
                stream=True
            )

            if response.status_code not in [200,206]:
                print(f"HTTP {response.status_code}")
                return False

            bytes_download=start_byte

            with open(output_path,'ab') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        bytes_download+=len(chunk)

                        progress=(bytes_download/total_size)*100
                        print(
                               f"Downloaded: {bytes_downloaded / (1024*1024):.2f}MB / "
                            f"{total_size / (1024*1024):.2f}MB ({progress:.1f}%)",
                            end='\r'
                        )

                        print("\n Download complete!!")
                        return True
                    
        except requests.exceptions.RequesException as e:
            print(f"Download error:{e}")
            return False
        except Exception as e:
            print(f"Unexpected error:{e}")
            return False


if __name__ =='__main__':
    client=VideoStreamClient()

    print("Fetching videos available....")
    try:
        response=requests.get(
            f'http://{SERVER_HOST}:{SERVER_PORT}/videos',
            timeout=REQUEST_TIMEOUT
        )
        if response.status_code==200:
            videos=response.json()['videos']
            print(f"Available videos:{[v['name'] for v in videos]}")
    except Exception as e:
        print(f"Error fetching videos:{e}")

    print("\n Downloading video...")
    client.download_video(
        filename='sample.mp4',
        output_path='./downloaded_video.mp4',
        resume=True
    )


        
    

            
