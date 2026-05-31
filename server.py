from flask import Flask,request, Response,jsonify
from video_handler import VideoHandler
from config import SERVER_HOST,SERVER_PORT,DEBUG
import logging

logging.basicConfig(level=logging.INFO)
logger=logging.getLogger(__name__)

app=Flask(__name__)

@app.route('/videos/<filename>',methods=['GET','HEAD'])
def stream_video(filename:str):
    try:
        video_path=VideoHandler.get_video_path(filename)

        if not video_path:
            logger.warning(f"Invalid video request:{filename}")
            return jsonify({'error':'Video not found'}),404
        
        file_size=VideoHandler.get_file_size(video_path)

        # HEAD request: return headers only so clients can determine file size
        if request.method == 'HEAD':
            return Response(
                status=200,
                headers={
                    'Content-Length': str(file_size),
                    'Content-Type': VideoHandler.get_mime_type(video_path),
                    'Accept-Ranges': 'bytes',
                }
            )

        range_header=request.headers.get('Range')

        if not range_header:
            logger.info(f"Full file request for :{filename}")

            def generate_full():
             for chunk in VideoHandler.read_range(video_path,0,file_size-1):
                 yield chunk

            return Response(
            generate_full(),
            status=200,
            headers={
                'Content-Length':str(file_size),
                'Content-Type':VideoHandler.get_mime_type(video_path),
                'Accept-Ranges':'bytes',
                'Cache-Control':'no-cache,no-store,must-revalidate'
            }
            )
        
        range_tuple=VideoHandler.parse_range_header(range_header,file_size)

        if not range_tuple:
            logger.warning(f"Invalid range header:{range_header}")
            return Response(
                status=416,
                headers={
                    'Content-Range':f'bytes */{file_size}'
                }
            )
        
        start,end=range_tuple

        logger.info(f"Range request:{filename} bytes {start}-{end}/{file_size}")

        def generate_range():
            for chunk in VideoHandler.read_range(video_path,start,end):
                yield chunk

        headers=VideoHandler.get_range_headers(video_path,start,end)

        return Response(
            generate_range(),
            status=206,
            headers=headers
        )
    
    except Exception as e:
        logger.error(f"Error streaming video:{str(e)}")
        return jsonify({'error':'Internal server error'}),500
    
@app.route('/videos',methods=['GET'])
def list_videos():
    try:
        from config import VIDEO_FOLDER,ALLOWED_VIDEO_FORMATS
        import os

        videos=[]

        for filename in os.listdir(VIDEO_FOLDER):
            if '.' in filename:
                ext=filename.split('.')[-1].lower()
                if ext in ALLOWED_VIDEO_FORMATS:
                    filepath=os.path.join(VIDEO_FOLDER,filename)
                    videos.append({
                        'name':filename,
                        'size':os.path.getsize(filepath),
                        'url':f'/videos/{filename}'
                    })
        return jsonify({'videos':videos}),200
    
    except Exception as e:
        logger.error(f"Error listing videos:{str(e)}")
        return jsonify({'error':'Internal server error'}),500
    

@app.route('/health',methods=['GET'])
def health_check():
    return jsonify({'status':'healthy'}),200

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404

if __name__=='__main__':
    logger.info(f"Starting Video Streaming Server on {SERVER_HOST}:{SERVER_PORT}")
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=DEBUG, threaded=True)