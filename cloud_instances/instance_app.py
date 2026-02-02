from flask import Flask, jsonify, request
import socket
import os

app = Flask(__name__)

def get_cloud():
    return getattr(app, 'cloud_name', 'Unknown')

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'cloud': get_cloud(), 'host': socket.gethostname()})

@app.route('/service')
def service():
    return jsonify({
        'message': f'Hello from {get_cloud()}!',
        'host': socket.gethostname(),
        'ip': request.remote_addr
    })

if __name__ == '__main__':
    cloud = os.environ.get('CLOUD_PROVIDER', 'Local')
    app.cloud_name = cloud
    port = int(os.environ.get('PORT', 8080))
    # Quiet mode for background runs
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)