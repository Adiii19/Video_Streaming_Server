import requests
import time
from config import SERVER_HOST,SERVER_PORT

BASE_URL=f'http://{SERVER_HOST}:{SERVER_PORT}'

def test_health_check():
    print("testing health check...")
    response=requests.get(f'{BASE_URL}/health')
    assert response.status_code==200
    print("Health Check passed")

def test_list_videos():
    print("TEsting list videos...")
    response=requests.get(f'{BASE_URL}/videos')
    assert response.status_code==200
    videos=response.json()['videos']
    print(f"Found {len(videos)} videos")
    return videos

def test_full_request(video_name):
    print(f"\nTEsting full request for {video_name}...")
    response=requests.get(f'{BASE_URL}/videos/{video_name}')
    assert response.status_code==200
    assert 'Accept-Ranges' in response.headers
    print(f"Full request successful, size:{len(response.content)} bytes")

def test_range_request(video_name):
    print(f"TEsting range request for {video_name}")

    headers={'Range':'bytes=0-1048575'}
    response=requests.get(f'{BASE_URL}/videos/{video_name}',headers=headers)

    assert response.status_code==206,f"expected 206, got{response.status_code}"
    assert 'Content-Range' in response.headers
    assert len(response.content)==1048576
    print(f"Range request successful")
    print(f"Content-Range :{response.headers['Content-Range']}")

def test_resume_request(video_name):
    print(f"\n TEsting resume request for {video_name}..")

    headers={'Range':'bytes=524288000-'}
    response=requests.get(f'{BASE_URL}/videos/{video_name}',headers=headers)
    assert response.status_code==206
    print(f"REsume request successful")
    print(f"Content-Range:{response.headers['Content-Range']}")

def test_invalid_range(video_name):
    print(f"\n Testing invalid range for {video_name}...")

    headers={'Range':'bytes=9999999999-9999999999'}
    response=requests.get(f'{BASE_URL}/videos/{video_name}',headers=headers)

    assert response.status_code==416
    assert 'Content-Range' in response.headers
    print(f"Invalid range handled correctly (416 status)")

def test_not_found():
    print(f"\n TEsting 404 fro non existent video...")
    response=requests.get(f'{BASE_URL}/videos/nonexistent.mp4')

    assert response.status_code==404
    print(f"404 handling error")

if __name__ =='__main__':
    try:
        test_health_check()
        videos=test_list_videos()

        if videos:
            video_name=videos[0]['name']

            test_full_request(video_name)
            test_range_request(video_name)
            test_invalid_range(video_name)
        
        test_not_found()

        print("\n"+"="*50)
        print("All test passed !")
        print("="*50)

    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")