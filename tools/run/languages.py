#!/usr/bin/env python3
"""languages.py <n>: choose the n-th language after English at the title (0 = English), then picture the title menu, the memory card screen, and,
from the save of "route.py new", the pause menu in the game, a short walk and the status screen. Pictures logs/shots/lang-*.png; one run of the program for each language."""
import sys
from spyro import *

n = int(sys.argv[1])
end = time.time() + 180
while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
if u32(STATE) != TITLE: fail('no title')
frames(300); tap('START', 200, 'menu')
press('DOWN', after=60)                                   # onto the language line
for i in range(n): press('RIGHT', after=120)                 # the line shows arrows: left and right change the language
frames(100); note(f'lang-{n}-title')
press('UP', after=60); tap('CROSS', 450, f'lang-{n}-card'); tap('CROSS', 450, f'lang-{n}-slots')
tap('CROSS', 200, f'lang-{n}-loading'); level()
tap('START', 200, f'lang-{n}-pause'); tap('START', 150, f'lang-{n}-resumed'); playing()
def left_fairy():                                          # the saved place is by a fairy: the walk can bring her back
    if u32(STATE) == FAIRY: tap('DOWN', 30); tap('DOWN', 30); tap('CROSS', 200, f'lang-{n}-fairy-left'); playing()
before = pos(); put(1, 'UP'); frames(60); put(1); frames(60)
if pos() == before: fail('Spyro did not move')
left_fairy()
tap('SELECT', 200, f'lang-{n}-status'); tap('SELECT', 150, f'lang-{n}-status-closed'); playing()
report(); print('LANGUAGE OK')
