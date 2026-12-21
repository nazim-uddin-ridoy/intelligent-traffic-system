import urllib.request
import json

def test_api(payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        'http://127.0.0.1:8000/api/demo/run-real-video-detection',
        data=data,
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        print(f"[{res['violation_type']}] Plate: {res['plate']} | Class: {res['vehicle_type']} | Owner: {res['owner_name']} | Clip: {res['video_filename']}")

if __name__ == "__main__":
    test_api({'vehicle_plate': 'DHAKA METRO-LA 45-8912', 'violation_type': 'Triple Riding', 'video_clip': 'real_motorcycle_triple_riding.mp4'})
    test_api({'vehicle_plate': 'DHAKA METRO-HA 12-3456', 'violation_type': 'No Helmet', 'video_clip': 'real_helmet_detection_stream.mp4'})
    test_api({'vehicle_plate': 'DHAKA METRO-GA 13-4567', 'violation_type': 'Signal Jumping', 'video_clip': 'real_traffic_signal_violation.mp4'})
    test_api({'vehicle_plate': 'CHATTA METRO-CHA 11-2233', 'violation_type': 'Over Speeding', 'video_clip': 'real_car_tracking_highway.mp4'})
