#!/usr/bin/env python3
"""music_level.py <disc.cue> <music.json> <cdin.wav>: the level of the music the port played (tools/run/music.py) against the same track decoded
straight from the disc (XA sound, sectors before the position in music.json). Prints peak and RMS of both, in dB below full scale."""
import array, json, math, re, sys, wave, os

def adpcm(sectors):
    """Decode 4-bit XA sectors (2352 bytes each) to the two channel lists."""
    f0, f1 = (0, 60, 115, 98), (0, 0, -52, -55); out = ([], []); old = [[0, 0], [0, 0]]
    for s in sectors:
        stereo = s[19] & 1
        for g in range(18):
            group = s[24 + g * 128:24 + (g + 1) * 128]
            for u in range(8):
                par = group[4 + u]; shift = par & 15; k = (par >> 4) & 3; ch = u & 1 if stereo else 0; a, b = old[ch]
                for i in range(28):
                    n = (group[16 + i * 4 + u // 2] >> (4 * (u & 1))) & 15
                    v = ((n - 16 if n > 7 else n) << 12) >> shift
                    v += (a * f0[k] + b * f1[k] + 32) >> 6
                    v = max(-32768, min(32767, v)); out[ch].append(v); b, a = a, v
                old[ch] = [a, b]
    return out

def db(x): return 20 * math.log10(x / 32768) if x else -999.0
def level(samples):
    return db(max(abs(v) for v in samples)), db(math.sqrt(sum(v * v for v in samples) / len(samples)))

if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    cue, info, wav = sys.argv[1:]
    track = os.path.join(os.path.dirname(cue), re.search(r'FILE "(.+?)"', open(cue).read()).group(1))
    j = json.load(open(info)); want = (j['filter_file'], j['filter_channel']); end = j['last_sector']['lba']
    w = wave.open(wav); n = w.getnframes(); rate = w.getframerate()
    port = array.array('h', w.readframes(n)); seconds = n / rate
    found = []; lba = end; stereo_rate = None
    with open(track, 'rb') as f:
        while lba > 0:                                      # backwards from the last sector read, until the same length of sound is there
            f.seek(lba * 2352); s = f.read(2352); lba -= 1
            if len(s) < 2352 or not s[18] & 4 or (s[16], s[17]) != want: continue
            found.append(s); stereo_rate = (2 if s[19] & 1 else 1, 18900 if s[19] & 4 else 37800)
            if len(found) * 4032 / stereo_rate[0] / stereo_rate[1] >= seconds: break
    if not found: sys.exit(f'no XA sound of file {want[0]} channel {want[1]} before sector {end}')
    left, right = adpcm(reversed(found))
    disc = left + right
    print(f'disc: XA file {want[0]} channel {want[1]}, {len(found)} sectors, {stereo_rate[0]} channels at {stereo_rate[1]} Hz')
    print('disc  peak %6.1f dB  RMS %6.1f dB' % level(disc))
    print('port  peak %6.1f dB  RMS %6.1f dB  (%.1f s, %d Hz)' % (*level(port), seconds, rate))
    print('RMS difference %.1f dB' % (level(port)[1] - level(disc)[1]))
