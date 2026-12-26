import json, os, socket, sys
def call(cmd, tcp_port=int(os.environ.get('PSX_PORT') or 4377), **kw):  # 'port' is a server field (pad port), not the TCP port
    global held
    kw['cmd'] = cmd
    if cmd == 'set_input' and 'buttons' in kw: held = int(kw['buttons'], 16)
    import time
    for attempt in range(20):  # the server is pumped by the game loop: retry a refused connect
        try:
            s = socket.create_connection(('127.0.0.1', tcp_port), timeout=30); break
        except ConnectionRefusedError:
            if attempt == 19: raise
            time.sleep(0.25)
    s.sendall((json.dumps(kw) + '\n').encode()); buf = b''
    while not buf.endswith(b'\n'):
        c = s.recv(1 << 20)
        if not c: break
        buf += c
    s.close(); return json.loads(buf)
STEPPED = False       # film.py: the game is paused (PSX_X_DEBUG_PAUSE=1) and runs only as many VBlanks as asked
trace = None          # film.py: a list of [buttons, VBlanks] while a scene is being found
held = 0xFFFF
def frames(n):
    """Wait until the game made n more VBlanks: the same time for the game whether it is paced or runs as fast as it can."""
    import time
    if STEPPED:
        if trace is not None and n > 0: trace.append([held, n])
        while n > 0:                       # 5 seconds of play at most in one call, or the server gives up
            k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
            if not r.get('ok'): raise SystemExit(f'FAILED: step: {r}')
        return
    end = call('frame')['frame'] + n; limit = time.time() + 5 + n / 5
    while call('frame')['frame'] < end:
        if time.time() > limit: raise SystemExit('FAILED: the game stands still')
        time.sleep(0.01)
def picture(path):
    """What the window shows, or without a window what the game's video memory holds. With IR set: at the internal resolution."""
    import os
    if os.environ.get('IR') and call('screenshot_hires', path=path).get('ok'): return
    if STEPPED or not call('present_shot', path=path).get('ok'):
        r = call('screenshot_file', path=path)
        if not r.get('ok'): raise SystemExit(f'FAILED: no picture: {r}')
if __name__ == '__main__':
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split('=', 1)
        try: v = int(v, 0)
        except ValueError: pass
        kw[k] = v
    print(json.dumps(call(sys.argv[1], **kw)))
