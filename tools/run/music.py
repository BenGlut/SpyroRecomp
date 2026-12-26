"""music.py: stand still in the Artisans home world for 40 s and save what the port hands to the sound mixer. Writes logs/music-cdin.wav (the
music as read from the disc), logs/music-host.wav (the whole output) and logs/music.json (the disc position and channel playing). The card must
hold a save (run route.py new first). Then: python3 -I tools/study/music_level.py ISO/<disc>.cue logs/music.json logs/music-cdin.wav"""
import json
from spyro import *

load_game()
frames(2000)                                            # 40 s without touching the pad
s = call('cdrom_state')
info = {k: s[k] for k in ('filter_file', 'filter_channel', 'last_sector', 'mode', 'muted')}
for tap_id, name in ((1, 'cdin'), (2, 'host')):
    r = call('audio_wav', tap=tap_id, path=f'{W}/logs/music-{name}.wav', count='882000')       # the last 20 s
    if not r.get('ok'): fail(f'no sound dump: {r}')
    info[name] = r
json.dump(info, open(f'{W}/logs/music.json', 'w'), indent=1); print(json.dumps(info))
report(); shot('music'); print('MUSIC OK')
