import sounddevice as sd
import numpy as np
from pygame import *
from random import randint

sr = 16000
block = 256
mic_level = 0.0


def audio_cb(indata, frames, time, status):
    global mic_level
    if status:
        return
    
    rms = float(np.sqrt(np.mean(indata**2)))
    mic_level = 0.85 * mic_level + 0.15 * rms


def generate_pipes(count, pipe_width=150, gap=280, min_height=50, max_height=440, distance=650):
    pipes = []
    start_x = distance
    
    for i in range(count):
        height = randint(min_height, max_height)
        
        top_pipe = Rect(start_x, 0, pipe_width, height)
        bottom_pipe = Rect(start_x, height+gap, pipe_width, window_size[1]-(height+gap))
        pipes.append((top_pipe, True))
        pipes.append((bottom_pipe, False))
        start_x += distance
    return pipes


init()
window_size = (1200, 800)
window = display.set_mode(window_size)
clock = time.Clock()

bird_texture = image.load("bird.png").convert_alpha()
pipe_texture = image.load("celinder.png").convert_alpha()

player_rect = Rect(150, window_size[1]//2 - 100, 100, 100)
bird_texture = transform.scale(bird_texture, player_rect.size)

pies = generate_pipes(150)
main_font = font.Font(None, 100)
score = 0
lose = False
wait = 40

y_vel = 0.0
gravity = 0.6
THRESH = 0.001
IMPULSE = -8.0

with sd.InputStream(samplerate=sr, channels=1, blocksize=block, callback=audio_cb):
    while True:
        for e in event.get():
            if e.type == QUIT:
                quit()
        
        if mic_level>THRESH:
            y_vel = IMPULSE
        
        y_vel += gravity
        player_rect.y += int(y_vel)
        
        window.fill('sky blue')
        
        for pie, is_top in pies[:]:
            pie.x -= 8
            
            if player_rect.bottom >= window_size[1]:
                player_rect.bottom = window_size[1]
                y_vel = 0.0
            
            if player_rect.top <= 0:
                player_rect.top = 0
                if y_vel < 0:
                    y_vel = 0.0
            
            if lose and wait > 1:
                for pie, _ in pies:
                    pie.x = 0
                wait -= 1
            else:
                lose = False
                wait = 40
            
            if is_top:
                window.blit(pipe_texture, pie)
            else:
                rotated_pipe = transform.flip(pipe_texture, False, True)
                window.blit(rotated_pipe, pie)
            
            if player_rect.colliderect(pie):
                lose = True
            
            if pie.right < 0:
                pies.remove((pie, is_top))
                if is_top:
                    score += 1
        
        window.blit(bird_texture, player_rect)
        
        score_text = main_font.render(str(score), True, 'white')
        window.blit(score_text, (10, 10))
        
        display.flip()
        clock.tick(60)
