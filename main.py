from pygame import *
from settings import *
from random import randint

import sounddevice as sd
import numpy as np

sr = 16000
block = 256
mic_level = 0.0

def audio_callback(indata, frames, time, status):
    global mic_level
    if status:
        return
    rms = float(np.sqrt(np.mean(indata**2)))
    mic_level = 0.85 * mic_level + 0.15 * rms

THRESH = 0.001
voice_cooldown = 0

init()

screen = display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
player_img = image.load("img/bird.png").convert_alpha()
player_img = transform.scale(player_img, (PLAYER_WIDTH, PLAYER_HEIGHT))

background_img = image.load("img/background.jpg").convert_alpha()
background_img = transform.scale(background_img, (WINDOW_WIDTH, WINDOW_HEIGHT))

pipe_bottom_img = image.load("img/tube_bottom.png").convert_alpha()
pipe_bottom_img = transform.scale(pipe_bottom_img, (PIPE_WIDTH, WINDOW_HEIGHT))

pipe_top_img = image.load("img/tube_top.png").convert_alpha()
pipe_top_img = transform.scale(pipe_top_img, (PIPE_WIDTH, WINDOW_HEIGHT))


clock = time.Clock()

player_rect = Rect(100, WINDOW_HEIGHT // 2 - PLAYER_HEIGHT // 2,
                    PLAYER_WIDTH,
                    PLAYER_HEIGHT)



def generate_pipes(count):
    pipes = []
    start_x = WINDOW_WIDTH 
    for _ in range(count):
        height = randint(MIN_HEIGHT, MAX_HEIGHT)
        top_pipe = Rect(start_x, 0, PIPE_WIDTH, height)
        bottom_pipe = Rect(start_x, height + GAP, PIPE_WIDTH, WINDOW_HEIGHT - height - GAP)
        pipes.extend([top_pipe, bottom_pipe])
        start_x += DISTANCE_BETWEEN_PIPES
    return pipes

    
velocit_y = 0
pipes = generate_pipes(150)
lose = False

with sd.InputStream(
    samplerate=sr,
    channels=1,
    blocksize=block,
    callback=audio_callback
):

    while True:
        for e in event.get():
            if e.type == QUIT:
                quit()
            


            if e.type == KEYDOWN and e.key == K_r and lose:
                    lose = False
                    player_rect.y = WINDOW_HEIGHT // 2 - PLAYER_HEIGHT // 2
                    velocit_y = 0
                    pipes = generate_pipes(20)

        if not lose:
            if voice_cooldown > 0:
                voice_cooldown -= 1
            if mic_level > THRESH and voice_cooldown == 0:
                velocit_y = -JUMP_SPEED
                voice_cooldown = 8

            
            keys = key.get_pressed()
            if keys[K_SPACE]:
                velocit_y = -JUMP_SPEED
            velocit_y += GRAVITY
            player_rect.y += velocit_y
        else:
            player_rect.y += velocit_y
            velocit_y += GRAVITY

        screen.blit(background_img, (0, 0))



        for pipe in pipes[:]:
            if not lose:    
                pipe.x -= PIPE_SPEED
            if pipe.y == 0:
                screen.blit(pipe_top_img, (pipe.x, pipe.bottom - WINDOW_HEIGHT))
            else:
                screen.blit(pipe_bottom_img, (pipe.x, pipe.y))
            if pipe.right < 0:
                pipes.remove(pipe)
                continue
                
            if player_rect.colliderect(pipe):
                lose = True 

                
        if len(pipes) < 10:
            pipes += generate_pipes(150)

        if not lose:
            if player_rect.y >= WINDOW_HEIGHT:
                lose = True
            if player_rect.y <= 0:
                lose = True
                velocit_y = 0

    
        screen.blit(player_img, player_rect)
        display.update()
        clock.tick(FPS)