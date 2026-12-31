"""Exercise network failure, mirror integrity and credential isolation."""
import hashlib
import io
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
import app

payload = b'public image fixture'
item = {'url': 'https://git.nexelia.pl/image', 'fallback_urls': ['https://github.com/image'],
        'sha256': hashlib.sha256(payload).hexdigest()}
with tempfile.TemporaryDirectory() as tmp:
    dest = Path(tmp) / 'image.download'
    seen = []
    def open_mirror(request, **kwargs):
        seen.append(request)
        assert not request.has_header('Authorization')
        if len(seen) == 1:
            raise TimeoutError('simulated unavailable primary')
        return io.BytesIO(payload)
    with patch.dict(os.environ, {'GH_TOKEN': 'test-token-never-transmit'}), patch.object(app.urllib.request, 'urlopen', open_mirror):
        app.download_image(item, dest)
    assert dest.read_bytes() == payload and len(seen) == 2
    print('PASS primary timeout, mirror download, no Authorization')
    for responses in ([io.BytesIO(b'corrupt'), io.BytesIO(payload)], [io.BytesIO(b'corrupt'), io.BytesIO(b'corrupt')]):
        good = responses[1].getvalue() == payload
        with patch.object(app.urllib.request, 'urlopen', side_effect=responses):
            try:
                app.download_image(item, dest)
                assert good and dest.read_bytes() == payload
            except RuntimeError:
                assert not good and not dest.exists()
    print('PASS corrupt downloads rejected and temporary files removed')
