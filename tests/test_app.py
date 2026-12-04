"""Hardware-independent regression checks. No real camera, model, or speaker."""
import io
import json
import os
import threading
import time
import unittest
import urllib.error
from unittest.mock import patch

import app as dashboard
import trash_detection as trash

JPEG = b'\xff\xd8simulated-packet\xff\xd9'


def packet(frame):
    return (b'--ffmpeg\r\nContent-Type: image/jpeg\r\nContent-Length: '
            + str(len(frame)).encode() + b'\r\n\r\n' + frame + b'\r\n')


def model_reply(label='RECYCLE', reason='An empty common container.'):
    return io.BytesIO(json.dumps({'choices': [{
        'finish_reason': 'stop', 'message': {'content': json.dumps({
            'object': 'Bottle', 'classification': label, 'reason': reason
        })}
    }]}).encode())


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.client = dashboard.app.test_client()
        self.responses = []
        with dashboard.camera.condition:
            dashboard.camera.stop.clear()
            dashboard.camera.frame = None
            dashboard.camera.sequence = 1
            dashboard.camera.updated = 0
            dashboard.camera.viewers = 0

    def tearDown(self):
        for response in self.responses:
            response.close()

    def online(self):
        with dashboard.camera.condition:
            dashboard.camera.frame = JPEG
            dashboard.camera.updated = time.monotonic()

    def test_dashboard_serves_implemented_controls(self):
        result = self.client.get('/')
        self.assertEqual(result.status_code, 200)
        for control in (b'id="feed"', b'id="trash-analyze"', b'id="speak-form"'):
            self.assertIn(control, result.data)

    def test_offline_camera_blocks_snapshot_stream_and_analysis(self):
        self.assertEqual(self.client.get('/snapshot').status_code, 503)
        self.assertEqual(self.client.get('/stream').status_code, 503)
        self.assertEqual(self.client.post('/trash/analyze', json={}).status_code, 503)

    def test_snapshot_is_shared_frame_and_not_cached(self):
        self.online()
        result = self.client.get('/snapshot')
        self.assertEqual(result.data, JPEG)
        self.assertEqual(result.mimetype, 'image/jpeg')
        self.assertEqual(result.headers['Cache-Control'], 'no-store')

    def test_six_viewers_seventh_rejected_then_slot_released(self):
        self.online()
        for _ in range(6):
            response = dashboard.app.test_client().get('/stream', buffered=False)
            self.responses.append(response)
            self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get('/stream').status_code, 429)
        self.assertEqual(self.client.get('/status').json['viewers'], 6)
        self.responses.pop().close()
        replacement = self.client.get('/stream', buffered=False)
        self.responses.append(replacement)
        self.assertEqual(replacement.status_code, 200)
        self.assertEqual(dashboard.camera.viewers, 6)

    def test_invalid_stream_mode_rejected(self):
        self.assertEqual(self.client.get('/stream?mode=unknown').status_code, 400)

    def test_speech_rejects_invalid_input_without_playing(self):
        for body in ({'text': ''}, {'text': 12}, {'text': 'x' * 301}, []):
            self.assertEqual(self.client.post('/speak', json=body).status_code, 400)
        self.assertEqual(self.client.post('/speak', data='hello').status_code, 415)
        self.assertEqual(self.client.post('/speak', json={'text': 'hello'},
                         headers={'Origin': 'https://unrelated.example'}).status_code, 403)

    def test_cross_origin_analysis_rejected(self):
        result = self.client.post('/trash/analyze', json={},
                                  headers={'Origin': 'https://unrelated.example'})
        self.assertEqual(result.status_code, 403)


class FrameParserTests(unittest.TestCase):
    def test_skips_empty_and_damaged_packets_but_preserves_valid_frame(self):
        stream = packet(b'') + packet(b'not-a-jpeg') + packet(JPEG)
        self.assertEqual(list(dashboard.multipart_frames(io.BytesIO(stream))), [JPEG])

    def test_malformed_length_does_not_restart_valid_stream(self):
        malformed = b'--ffmpeg\r\nContent-Length: invalid\r\n\r\n\r\n'
        self.assertEqual(list(dashboard.multipart_frames(io.BytesIO(malformed + packet(JPEG)))), [JPEG])

    def test_truncated_packet_is_not_forwarded(self):
        self.assertEqual(list(dashboard.multipart_frames(io.BytesIO(packet(JPEG)[:-8]))), [])


class ModelBoundaryTests(unittest.TestCase):
    def test_recognized_water_bottle_uses_project_recycling_rule(self):
        for item in ('plastic water bottle', 'Water Bottle', 'empty plastic water bottle'):
            with self.subTest(item=item):
                response = io.BytesIO(json.dumps({'choices': [{
                    'finish_reason': 'stop', 'message': {'content': json.dumps({
                        'object': item, 'classification': 'TRASH',
                        'reason': 'The bottle is made of plastic and is clearly discarded.'
                    })}
                }]}).encode())
                with patch('trash_detection.urllib.request.urlopen', return_value=response):
                    result = trash.classify(JPEG)
                self.assertEqual(result['classification'], 'RECYCLE')
                self.assertEqual(result['reason'], 'Plastic water bottles are recyclable. Empty the bottle before recycling.')

    def test_other_trash_is_not_changed_by_water_bottle_rule(self):
        with patch('trash_detection.urllib.request.urlopen', return_value=model_reply('TRASH')):
            with patch.dict(os.environ, {'SWAP_TRASH_LABELS': '0'}):
                result = trash.classify(JPEG)
        self.assertEqual(result['classification'], 'TRASH')

    def test_image_payload_and_original_labels_by_default(self):
        with patch.dict(os.environ, {'SWAP_TRASH_LABELS': '0'}):
            with patch('trash_detection.urllib.request.urlopen', return_value=model_reply()) as call:
                result = trash.classify(JPEG)
        request = call.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(body['model'], 'trash-vision')
        self.assertTrue(body['messages'][0]['content'][1]['image_url']['url'].startswith('data:image/jpeg;base64,'))
        self.assertEqual(result['classification'], 'RECYCLE')
        self.assertNotIn('raw_classification', result)

    def test_invalid_model_label_rejected(self):
        with patch('trash_detection.urllib.request.urlopen', return_value=model_reply('COMPOST')):
            with self.assertRaises(ValueError):
                trash.classify(JPEG)

    def test_opt_in_mapping_preserves_unsure_and_original_explanation(self):
        with patch.dict(os.environ, {'SWAP_TRASH_LABELS': '1'}):
            for label, expected in [('TRASH', 'RECYCLE'), ('RECYCLE', 'TRASH'), ('UNSURE', 'UNSURE')]:
                with self.subTest(label=label):
                    with patch('trash_detection.urllib.request.urlopen', return_value=model_reply(label)):
                        result = trash.classify(JPEG)
                    self.assertEqual(result['classification'], expected)
                    if label != 'UNSURE':
                        self.assertEqual(result['raw_classification'], label)
                        self.assertEqual(result['raw_reason'], 'An empty common container.')
                        self.assertIn('correction applied', result['reason'])

    def test_only_one_snapshot_job_runs_and_other_request_shares_it(self):
        analyzer = trash.TrashAnalyzer(lambda: JPEG)
        entered, release = threading.Event(), threading.Event()

        def classify(_):
            entered.set()
            release.wait(2)
            return {'object': 'Bottle', 'classification': 'RECYCLE', 'reason': 'Test response.'}

        with patch('trash_detection.resize_frame', return_value=JPEG), patch('trash_detection.classify', side_effect=classify):
            first, code = analyzer.start()
            self.assertEqual(code, 202)
            self.assertTrue(entered.wait(1))
            try:
                second, code = analyzer.start()
                self.assertEqual(code, 409)
                self.assertEqual(first['job'], second['job'])
                self.assertEqual(analyzer.image, JPEG)
            finally:
                release.set()
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                with analyzer.lock:
                    if analyzer.state['state'] != 'running':
                        break
                time.sleep(.01)
            self.assertEqual(analyzer.state['state'], 'done')
            self.assertEqual(analyzer.state['result']['object'], 'Bottle')

    def test_unavailable_model_returns_error_instead_of_invented_result(self):
        analyzer = trash.TrashAnalyzer(lambda: JPEG)
        with patch('trash_detection.resize_frame', return_value=JPEG), patch(
                'trash_detection.classify', side_effect=urllib.error.URLError('offline')):
            analyzer.run(JPEG)
        self.assertEqual(analyzer.state['state'], 'error')
        self.assertIsNone(analyzer.state['result'])


if __name__ == '__main__':
    unittest.main()
