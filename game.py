import pygame
from pygame.locals import *
import random

class CatchingGame:
    def __init__(self):
        self._running = True
        self._display_surf = None
        # self.size는 tuple.
        self.size = self.width, self.height = 640, 480

        # 플레이어 (바구니)
        self.player_x = 300
        self.player_y = 420
        self.player_width = 80
        self.player_height = 20
        self.player_speed = 7

        # 사과
        self.apple_x = random.randint(0, 600)
        self.apple_y = 0
        self.apple_size = 30
        self.apple_speed = 5

        # Game stats
        self.score = 0
        self.missed = 0
        self.clock = None

    def on_init(self):
        pygame.init()
        self._display_surf = pygame.display.set_mode(self.size, pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption('사과 캐치 게임 🍎')
        self.clock = pygame.time.Clock()
        self._running = True

    def on_event(self, event):
        if event.type == pygame.QUIT:
            self._running = False

    def on_loop(self):
        keys = pygame.key.get_pressed()
        if keys[K_LEFT] and self.player_x > 0:
            self.player_x -= self.player_speed
        if keys[K_RIGHT] and self.player_x < self.width - self.player_width:
            self.player_x += self.player_speed

        # 사과 떨어지기
        self.apple_y += self.apple_speed

        # 받았는지 확인
        if self.apple_y + self.apple_size >= self.player_y:
            if (self.player_x < self.apple_x < self.player_x + self.player_width):
                # 받음
                self.score += 1
                self.apple_speed += 0.2
                self.reset_apple()
            elif self.apple_y > self.height:
                # 놓침
                self.missed += 1
                self.reset_apple()

    def reset_apple(self):
        self.apple_x = random.randint(0, self.width - self.apple_size)
        self.apple_y = -50

    def on_render(self):
        # 배경색
        self._display_surf.fill((135, 206, 235))

        # 플레이어 그리기
        pygame.draw.rect(self._display_surf, (139, 69, 19), 
                        (self.player_x, self.player_y, self.player_width, self.player_height))

        # 사과 그리기
        pygame.draw.circle(self._display_surf, (255, 0, 0),
                            (int(self.apple_x), int(self.apple_y)), self.apple_size // 2)

        # 점수 표시
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {self.score}', True, (255, 255, 255))
        missed_text = font.render(f'Missed: {self.missed}', True, (255, 255, 255))
        self._display_surf.blit(score_text, (10, 10))
        self._display_surf.blit(missed_text, (10, 50))

        pygame.display.flip()
        self.clock.tick(60) # 60 FPS

    def on_cleanup(self):
        pygame.quit()
        
    def on_execute(self):
        if self.on_init() == False:
            self._running = False

        while (self._running):
            for event in pygame.event.get():
                self.on_event(event)
            self.on_loop()
            self.on_render()
        self.on_cleanup()

if __name__ == "__main__":
    game = CatchingGame()
    game.on_execute()