#!/usr/bin/env python3
"""monitor.py <log> [folder]: beside a running game (port PSX_PORT or 4377), to tie a sound gap to a cause. Twice a second it asks for the sound
buffer's fill; a gap is written down when it happens; every 10 s one line: game pictures a second, the lowest fill seen, the game's memory, the swap
in use, the biggest and the busiest other program, the load, and the files written in [folder] in those seconds. When the load passes 12, and at a gap: the three busiest
other processes with their folder and the chain of programs that started them. STOP_ON_GAP=1: the first gap stops the game, a run already lost.
Ends when the game is gone."""
import os, signal, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
if len(sys.argv) < 2: sys.exit(__doc__)
PORT = os.environ.get('PSX_PORT') or '4377'; FOLDER = sys.argv[2] if len(sys.argv) > 2 else None
out = open(sys.argv[1], 'w')
def say(*a): print(time.strftime('%H:%M:%S'), *a, file=out, flush=True)
def sh(*a): return subprocess.run(a, capture_output=True, text=True).stdout
def pid():
    r = sh('lsof', '-nP', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN').split(); return int(r[0]) if r else None
for _ in range(360):
    game = pid()
    if game: break
    time.sleep(0.5)
else: sys.exit('no game to watch')
def machine():
    rows = []
    for line in sh('ps', '-Ao', 'pid=,rss=,pcpu=,comm=').splitlines():
        p, rss, cpu, comm = line.split(None, 3); rows.append((int(p), int(rss) // 1024, float(cpu), os.path.basename(comm)))
    mine = next((r for r in rows if r[0] == game), (0, 0, 0, ''))
    others = [r for r in rows if r[0] not in (game, os.getpid())]
    big = max(others, key=lambda r: r[1]); busy = max(others, key=lambda r: r[2])
    swap = sh('sysctl', '-n', 'vm.swapusage').split('used =')[1].split()[0]
    free = sh('memory_pressure').rsplit('free percentage:', 1)[-1].strip()
    return (f'game {mine[1]} MB {mine[2]:.0f}% | swap {swap} | free {free} | biggest {big[3]} {big[1]} MB | busiest {busy[3]} {busy[2]:.0f}% | '
            f'load {os.getloadavg()[0]:.1f}')
def origins():                                # who is busy, and who started it
    procs = {}
    for line in sh('ps', '-Ao', 'pid=,ppid=,pcpu=,command=').splitlines():
        p, parent, cpu, command = (line.split(None, 3) + [''])[:4]; procs[int(p)] = (int(parent), float(cpu), command)
    others = [p for p, v in procs.items() if p not in (game, os.getpid()) and v[0] != os.getpid()]
    for p in sorted(others, key=lambda p: -procs[p][1])[:3]:
        cwd = next((l[1:] for l in sh('lsof', '-a', '-p', str(p), '-d', 'cwd', '-Fn').splitlines() if l.startswith('n')), '?')
        say(f'    busy {procs[p][1]:.0f}% | folder {cwd}'[:200])
        seen = set()
        while p in procs and p > 1 and p not in seen:
            seen.add(p); say(f'      {p} {procs[p][0]} {procs[p][2]}'[:200]); p = procs[p][0]
def guest():
    r = lambda a: int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(a), len=4)['hex']), 'little')
    return f'state {r(0x8007C0A4)} level {r(0x8007C23C)}'
def written(since):
    if not FOLDER: return ''
    names = []
    for root, _, files in os.walk(FOLDER):
        for n in files:
            try:
                if os.path.getmtime(os.path.join(root, n)) >= since: names.append(os.path.relpath(os.path.join(root, n), FOLDER))
            except OSError: pass
    return f' | written: {len(names)} ' + ' '.join(sorted(names)[:4]) if names else ''
say('every 10 s; a gap on its own line')
low = 1e9; gaps = None; last = time.time(); frame0 = None
while True:
    try:
        sound = call('audio_stats')['out']; now = time.time()
        low = min(low, sound['fill_ms'])
        if gaps is None: gaps = sound['underruns']; frame0 = call('frame')['frame']
        if sound['underruns'] > gaps:
            say(f'GAP x{sound["underruns"] - gaps} (total {sound["underruns"]}) fill {sound["fill_ms"]:.0f} ms | {guest()} | {machine()}{written(last)}')
            gaps = sound['underruns']
            origins()
            if os.environ.get('STOP_ON_GAP'):
                say('stopped on the first gap'); os.kill(game, signal.SIGTERM); break
        if now - last >= 10:
            frame1 = call('frame')['frame']
            say(f'{(frame1 - frame0) / (now - last):.2f}/s | lowest fill {low:.0f} of {sound["target_ms"]:.0f} ms | gaps {gaps} | {guest()} | {machine()}{written(last)}')
            low = 1e9; last = now; frame0 = frame1
            if os.getloadavg()[0] > 12: origins()
    except (OSError, ValueError, KeyError) as e:
        if not pid(): break
        say('no answer:', type(e).__name__)
    time.sleep(0.5)
say('end of the watch' if pid() else 'the game is gone')
