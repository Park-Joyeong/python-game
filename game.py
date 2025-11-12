import os
import pygame
from pygame.locals import *
import random

# ---------- Font helper (Korean-safe) ----------
KOREAN_FONT_FILES = [
    # Prefer a local TTF next to the script (download one of these if possible)
    "NotoSansKR-Regular.ttf",
    "NanumGothic.ttf",
    "NanumBarunGothic.ttf",
    "malgun.ttf",  # Windows Malgun Gothic
    # macOS system paths (ttc often works too)
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/Library/Fonts/AppleSDGothicNeo.ttc",
]

KOREAN_FONT_NAMES = [
    # SysFont names to try if no file is found
    "Apple SD Gothic Neo",   # macOS
    "NanumGothic",
    "Noto Sans CJK KR",
    "Malgun Gothic",         # Windows
]

def load_korean_font(size: int) -> pygame.font.Font:
    """
    Try to load a font that supports Hangul. Priority:
    1) Local TTF/TTC in working dir or known paths
    2) SysFont by common Korean font names
    3) Default font (may show tofu squares)
    """
    # 1) Check local / known file paths
    for path in KOREAN_FONT_FILES:
        if os.path.isfile(path):
            try:
                return pygame.font.Font(path, size)
            except Exception:
                pass

    # 2) Try sysfont by name
    for name in KOREAN_FONT_NAMES:
        try:
            f = pygame.font.SysFont(name, size)
            # SysFont always returns something; verify it can render Hangul by a quick try
            # (rendering won't hard-fail here, but we keep it simple)
            return f
        except Exception:
            pass

    # 3) Fallback (may not support Hangul)
    return pygame.font.Font(None, size)


# ---------- Snake Game ----------
class SnakeGame:
    def __init__(self):
        self._running = True
        self._display_surf = None

        # 화면 크기 (그리드 기반)
        self.window_width = 640
        self.window_height = 480
        self.cell_size = 20  # 각 칸의 크기
        self.grid_width = self.window_width // self.cell_size
        self.grid_height = self.window_height // self.cell_size

        # 뱀: 머리가 맨 앞
        self.snake = [[10, 10], [9, 10], [8, 10]]
        self.direction = "RIGHT"
        self.next_direction = "RIGHT"

        # 먹이 (일반 & 골든)
        self.food = self.create_food()
        self.golden_food = None  # 가끔 나타남
        self.golden_timer = 0
        self.food_type = "normal"  # "normal" or "golden"
        self.blink_counter = 0  # 깜빡임 효과용

        # 게임 상태
        self.score = 0
        self.high_score = 0  # 최고 점수!
        self.game_over = False
        self.clock = None
        self.speed = 10  # FPS (점점 증가)

        # Fonts (set in on_init)
        self.font24 = None
        self.font36 = None
        self.font72 = None

    def create_food(self):
        """뱀이 없는 곳에 랜덤으로 먹이 생성"""
        while True:
            food = [
                random.randint(0, self.grid_width - 1),
                random.randint(0, self.grid_height - 1),
            ]
            if food not in self.snake:
                return food

    def on_init(self):
        pygame.init()
        self._display_surf = pygame.display.set_mode(
            (self.window_width, self.window_height),
            pygame.HWSURFACE | pygame.DOUBLEBUF
        )
        pygame.display.set_caption("🐍 뱀 게임")
        self.clock = pygame.time.Clock()

        # Load fonts that support Hangul
        self.font24 = load_korean_font(24)
        self.font36 = load_korean_font(36)
        self.font72 = load_korean_font(72)

        self._running = True

    def on_event(self, event):
        if event.type == pygame.QUIT:
            self._running = False

        # 방향키 입력 (역방향 불가)
        if event.type == KEYDOWN:
            if event.key == K_UP and self.direction != "DOWN":
                self.next_direction = "UP"
            elif event.key == K_DOWN and self.direction != "UP":
                self.next_direction = "DOWN"
            elif event.key == K_LEFT and self.direction != "RIGHT":
                self.next_direction = "LEFT"
            elif event.key == K_RIGHT and self.direction != "LEFT":
                self.next_direction = "RIGHT"
            elif event.key == K_SPACE and self.game_over:
                self.reset_game()

    def reset_game(self):
        """게임 재시작"""
        # 최고 점수 업데이트
        if self.score > self.high_score:
            self.high_score = self.score
        
        self.snake = [[10, 10], [9, 10], [8, 10]]
        self.direction = "RIGHT"
        self.next_direction = "RIGHT"
        self.food = self.create_food()
        self.golden_food = None
        self.golden_timer = 0
        self.blink_counter = 0
        self.score = 0
        self.game_over = False
        self.speed = 10

    def on_loop(self):
        if self.game_over:
            return

        # 깜빡임 카운터 (계속 증가)
        self.blink_counter += 1

        # 골든 먹이 타이머 (10초마다 나타남)
        self.golden_timer += 1
        if self.golden_timer > 100 and self.golden_food is None:  # ~10초
            self.golden_food = self.create_food()
            self.golden_timer = 0
        
        # 골든 먹이는 5초간만 유지
        if self.golden_food and self.golden_timer > 50:
            self.golden_food = None
            self.golden_timer = 0

        # 방향 업데이트
        self.direction = self.next_direction

        # 새 머리 위치
        head = self.snake[0].copy()
        if self.direction == "UP":
            head[1] -= 1
        elif self.direction == "DOWN":
            head[1] += 1
        elif self.direction == "LEFT":
            head[0] -= 1
        elif self.direction == "RIGHT":
            head[0] += 1

        # 벽 충돌
        if (
            head[0] < 0
            or head[0] >= self.grid_width
            or head[1] < 0
            or head[1] >= self.grid_height
        ):
            self.game_over = True
            return

        # 자기 몸통 충돌
        if head in self.snake:
            self.game_over = True
            return

        # 머리 추가
        self.snake.insert(0, head)

        # 일반 먹이 처리
        if head == self.food:
            self.score += 1
            self.speed += 0.5  # 점점 빨라진다
            self.food = self.create_food()
        # 골든 먹이 처리 (5점!)
        elif self.golden_food and head == self.golden_food:
            self.score += 5
            self.speed += 0.3
            self.golden_food = None
            self.golden_timer = 0
        else:
            # 이동 효과: 꼬리 제거
            self.snake.pop()

    def on_render(self):
        # 배경 (어두운 파란색 - 더 예쁨!)
        self._display_surf.fill((15, 15, 40))

        # 그리드 라인 (옅은 회색)
        for x in range(0, self.window_width, self.cell_size):
            pygame.draw.line(self._display_surf, (30, 30, 50), (x, 0), (x, self.window_height))
        for y in range(0, self.window_height, self.cell_size):
            pygame.draw.line(self._display_surf, (30, 30, 50), (0, y), (self.window_width, y))

        # 뱀 (그라데이션 효과!)
        for i, segment in enumerate(self.snake):
            # 머리부터 꼬리로 갈수록 어두워짐
            brightness = 255 - (i * 10) if i < 20 else 55
            if brightness < 55:
                brightness = 55
            
            if i == 0:  # 머리는 밝은 초록 + 원형
                color = (0, 255, 0)
                center_x = segment[0] * self.cell_size + self.cell_size // 2
                center_y = segment[1] * self.cell_size + self.cell_size // 2
                pygame.draw.circle(self._display_surf, color, (center_x, center_y), self.cell_size // 2 - 1)
                # 눈 그리기!
                eye_size = 3
                if self.direction == "RIGHT":
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x + 4, center_y - 3), eye_size)
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x + 4, center_y + 3), eye_size)
                elif self.direction == "LEFT":
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x - 4, center_y - 3), eye_size)
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x - 4, center_y + 3), eye_size)
                elif self.direction == "UP":
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x - 3, center_y - 4), eye_size)
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x + 3, center_y - 4), eye_size)
                else:  # DOWN
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x - 3, center_y + 4), eye_size)
                    pygame.draw.circle(self._display_surf, (0, 0, 0), (center_x + 3, center_y + 4), eye_size)
            else:  # 몸통
                color = (0, brightness, 0)
                pygame.draw.rect(
                    self._display_surf,
                    color,
                    (
                        segment[0] * self.cell_size + 1,
                        segment[1] * self.cell_size + 1,
                        self.cell_size - 2,
                        self.cell_size - 2,
                    ),
                    border_radius=5  # 둥근 모서리!
                )

        # 일반 먹이 (빨간 사과처럼!)
        food_center_x = self.food[0] * self.cell_size + self.cell_size // 2
        food_center_y = self.food[1] * self.cell_size + self.cell_size // 2
        pygame.draw.circle(self._display_surf, (255, 0, 0), (food_center_x, food_center_y), self.cell_size // 2 - 2)
        # 사과 꼭지
        pygame.draw.line(self._display_surf, (139, 69, 19), 
                        (food_center_x, food_center_y - self.cell_size // 2 + 2),
                        (food_center_x, food_center_y - self.cell_size // 2 + 5), 2)

        # 골든 먹이 (반짝반짝 깜빡임!)
        if self.golden_food:
            gold_center_x = self.golden_food[0] * self.cell_size + self.cell_size // 2
            gold_center_y = self.golden_food[1] * self.cell_size + self.cell_size // 2
            
            # 크기가 커졌다 작아졌다 (펄스 효과!)
            pulse = 2 if (self.blink_counter // 10) % 2 == 0 else 0
            gold_size = self.cell_size // 2 - 2 + pulse
            
            # 색상도 깜빡임
            if (self.blink_counter // 15) % 2 == 0:
                gold_color = (255, 215, 0)  # 진한 금색
            else:
                gold_color = (255, 255, 100)  # 밝은 노란색
            
            pygame.draw.circle(self._display_surf, gold_color, (gold_center_x, gold_center_y), gold_size)
            
            # 반짝이는 효과
            if (self.blink_counter // 5) % 2 == 0:
                pygame.draw.circle(self._display_surf, (255, 255, 255), (gold_center_x - 3, gold_center_y - 3), 3)

        # 상단 정보 패널 (반투명 배경)
        info_panel = pygame.Surface((self.window_width, 80))
        info_panel.set_alpha(200)
        info_panel.fill((20, 20, 50))
        self._display_surf.blit(info_panel, (0, 0))

        # 점수 & 통계
        score_text = self.font36.render(f"점수: {self.score}", True, (255, 255, 100))
        high_score_text = self.font24.render(f"최고: {self.high_score}", True, (100, 255, 100))
        length_text = self.font24.render(f"길이: {len(self.snake)}", True, (150, 200, 255))
        speed_text = self.font24.render(f"속도: {int(self.speed)}", True, (255, 150, 150))
        
        self._display_surf.blit(score_text, (10, 10))
        self._display_surf.blit(high_score_text, (10, 50))
        self._display_surf.blit(length_text, (200, 50))
        self._display_surf.blit(speed_text, (350, 50))

        # 골든 먹이 표시 (깜빡임!)
        if self.golden_food:
            # 15프레임마다 깜빡임 (약 0.25초 간격)
            if (self.blink_counter // 15) % 2 == 0:
                golden_hint = self.font24.render("골든 사과!", True, (255, 215, 0))
                self._display_surf.blit(golden_hint, (self.window_width - 150, 10))

        # 게임 오버 메시지
        if self.game_over:
            # 반투명 오버레이
            overlay = pygame.Surface((self.window_width, self.window_height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self._display_surf.blit(overlay, (0, 0))

            game_over_text = self.font72.render("게임 오버!", True, (255, 50, 50))
            final_score_text = self.font36.render(f"최종 점수: {self.score}", True, (255, 255, 255))
            restart_text = self.font36.render("스페이스바를 눌러 재시작", True, (100, 255, 100))

            # 중앙 정렬
            self._display_surf.blit(
                game_over_text,
                (self.window_width // 2 - game_over_text.get_width() // 2,
                 self.window_height // 2 - 80),
            )
            self._display_surf.blit(
                final_score_text,
                (self.window_width // 2 - final_score_text.get_width() // 2,
                 self.window_height // 2 - 10),
            )
            self._display_surf.blit(
                restart_text,
                (self.window_width // 2 - restart_text.get_width() // 2,
                 self.window_height // 2 + 40),
            )

        pygame.display.flip()
        self.clock.tick(self.speed)

    def on_cleanup(self):
        pygame.quit()

    def on_execute(self):
        self.on_init()
        while self._running:
            for event in pygame.event.get():
                self.on_event(event)
            self.on_loop()
            self.on_render()
        self.on_cleanup()


if __name__ == "__main__":
    game = SnakeGame()
    game.on_execute()
