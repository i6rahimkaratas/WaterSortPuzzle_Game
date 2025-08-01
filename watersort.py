#Renkli sıvı puzzle oyunu
import pygame
import random
import json
import os
import math


WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
BOTTLE_WIDTH = 70
BOTTLE_HEIGHT = 220
LIQUID_HEIGHT = 45
FPS = 60


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BLUE = (100, 150, 255)
GREEN = (100, 255, 100)
RED = (255, 100, 100)
BACKGROUND = (40, 44, 52)
UI_COLOR = (60, 63, 70)
ACCENT_COLOR = (88, 166, 255)


LIQUID_COLORS = [
    (255, 50, 50),      
    (50, 255, 50),      
    (50, 50, 255),      
    (255, 220, 0),      
    (255, 50, 255),     
    (0, 255, 255),      
    (255, 140, 0),      
    (150, 50, 255),     
    (255, 150, 200),    
    (200, 100, 50),     
    (150, 150, 150),    
    (100, 200, 100),    
]

class PouringEffect:
    def __init__(self, from_bottle, to_bottle, color):
        self.from_bottle = from_bottle
        self.to_bottle = to_bottle
        self.color = color
        self.progress = 0.0
        self.speed = 0.05
        self.active = True
        self.particles = []
        
    def update(self):
        if not self.active:
            return False
            
        self.progress += self.speed
        
        
        if self.progress < 0.8:
            start_x = self.from_bottle.x + BOTTLE_WIDTH // 2
            start_y = self.from_bottle.y
            end_x = self.to_bottle.x + BOTTLE_WIDTH // 2
            end_y = self.to_bottle.y
            
            
            t = self.progress
            mid_x = (start_x + end_x) // 2
            mid_y = min(start_y, end_y) - 50
            
            x = (1-t)**2 * start_x + 2*(1-t)*t * mid_x + t**2 * end_x
            y = (1-t)**2 * start_y + 2*(1-t)*t * mid_y + t**2 * end_y
            
            
            for _ in range(3):
                particle = {
                    'x': x + random.randint(-5, 5),
                    'y': y + random.randint(-5, 5),
                    'vx': random.uniform(-1, 1),
                    'vy': random.uniform(1, 3),
                    'life': 20,
                    'size': random.randint(2, 4)
                }
                self.particles.append(particle)
        
        
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
        
        if self.progress >= 1.0:
            self.active = False
            return False
        
        return True
    
    def draw(self, screen):
        if not self.active:
            return
            
        
        if self.progress < 0.8:
            start_x = self.from_bottle.x + BOTTLE_WIDTH // 2
            start_y = self.from_bottle.y
            end_x = self.to_bottle.x + BOTTLE_WIDTH // 2
            end_y = self.to_bottle.y
            
            
            points = []
            for i in range(20):
                t = i / 19.0 * self.progress
                mid_x = (start_x + end_x) // 2
                mid_y = min(start_y, end_y) - 50
                
                x = (1-t)**2 * start_x + 2*(1-t)*t * mid_x + t**2 * end_x
                y = (1-t)**2 * start_y + 2*(1-t)*t * mid_y + t**2 * end_y
                points.append((int(x), int(y)))
            
            
            if len(points) > 1:
                for i in range(len(points) - 1):
                    thickness = max(1, int(8 * (1 - i / len(points))))
                    pygame.draw.line(screen, self.color, points[i], points[i + 1], thickness)
        
        
        for particle in self.particles:
            alpha = min(255, particle['life'] * 12)
            color = (*self.color, alpha)
            
           
            particle_surf = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surf, (particle['x'] - particle['size'], particle['y'] - particle['size']))

class Bottle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.liquids = []
        self.max_capacity = 4
        self.bubble_time = 0
        self.shake_offset = 0
        self.shake_time = 0
        
    def add_liquid(self, color):
        if len(self.liquids) < self.max_capacity:
            self.liquids.append(color)
            self.shake_time = 10  
            return True
        return False
    
    def remove_liquid(self):
        if self.liquids:
            self.shake_time = 10  
            return self.liquids.pop()
        return None
    
    def get_top_color(self):
        if self.liquids:
            return self.liquids[-1]
        return None
    
    def get_top_count(self):
        if not self.liquids:
            return 0
        top_color = self.liquids[-1]
        count = 0
        for i in range(len(self.liquids) - 1, -1, -1):
            if self.liquids[i] == top_color:
                count += 1
            else:
                break
        return count
    
    def is_empty(self):
        return len(self.liquids) == 0
    
    def is_full(self):
        return len(self.liquids) == self.max_capacity
    
    def is_complete(self):
        if not self.liquids:
            return True
        if len(self.liquids) != self.max_capacity:
            return False
        first_color = self.liquids[0]
        return all(color == first_color for color in self.liquids)
    
    def available_space(self):
        return self.max_capacity - len(self.liquids)
    
    def update(self):
        self.bubble_time += 0.1
        if self.shake_time > 0:
            self.shake_offset = random.randint(-2, 2)
            self.shake_time -= 1
        else:
            self.shake_offset = 0
    
    def draw_3d_bottle(self, screen, selected=False):
        
        draw_x = self.x + self.shake_offset
        draw_y = self.y
        
        
        shadow_offset = 3
        shadow_rect = pygame.Rect(draw_x + shadow_offset, draw_y + shadow_offset, BOTTLE_WIDTH, BOTTLE_HEIGHT)
        shadow_surf = pygame.Surface((BOTTLE_WIDTH, BOTTLE_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 50), (0, 0, BOTTLE_WIDTH, BOTTLE_HEIGHT), border_radius=10)
        screen.blit(shadow_surf, shadow_rect)
        
        
        bottle_rect = pygame.Rect(draw_x, draw_y, BOTTLE_WIDTH, BOTTLE_HEIGHT)
        
        
        for i in range(BOTTLE_WIDTH // 2):
            alpha = 255 - (i * 3)
            color_intensity = 240 + i
            bottle_color = (min(255, color_intensity), min(255, color_intensity), min(255, color_intensity))
            
            inner_rect = pygame.Rect(draw_x + i, draw_y + i, BOTTLE_WIDTH - 2*i, BOTTLE_HEIGHT - i)
            if inner_rect.width > 0 and inner_rect.height > 0:
                pygame.draw.rect(screen, bottle_color, inner_rect, border_radius=max(1, 10-i))
        
        
        if selected:
            glow_surf = pygame.Surface((BOTTLE_WIDTH + 20, BOTTLE_HEIGHT + 20), pygame.SRCALPHA)
            for i in range(10):
                alpha = 30 - (i * 3)
                pygame.draw.rect(glow_surf, (*ACCENT_COLOR, alpha), 
                               (10-i, 10-i, BOTTLE_WIDTH + 2*i, BOTTLE_HEIGHT + i), 
                               border_radius=15+i)
            screen.blit(glow_surf, (draw_x - 10, draw_y - 10))
        
        
        border_color = ACCENT_COLOR if selected else (100, 100, 100)
        border_width = 3 if selected else 2
        pygame.draw.rect(screen, border_color, bottle_rect, border_width, border_radius=10)
        
        
        highlight_rect = pygame.Rect(draw_x + 5, draw_y + 5, 8, BOTTLE_HEIGHT - 10)
        highlight_surf = pygame.Surface((8, BOTTLE_HEIGHT - 10), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surf, (255, 255, 255, 80), (0, 0, 8, BOTTLE_HEIGHT - 10), border_radius=4)
        screen.blit(highlight_surf, highlight_rect)
        
        return draw_x, draw_y
    
    def draw_liquids(self, screen, draw_x, draw_y):
        
        for i, color in enumerate(self.liquids):
            liquid_y = draw_y + BOTTLE_HEIGHT - (i + 1) * LIQUID_HEIGHT + 5
            
           
            bubble_offset = math.sin(self.bubble_time + i) * 2
            
            
            liquid_rect = pygame.Rect(draw_x + 8, liquid_y + bubble_offset, BOTTLE_WIDTH - 16, LIQUID_HEIGHT - 2)
            
            
            base_color = color
            light_color = tuple(min(255, c + 40) for c in base_color)
            dark_color = tuple(max(0, c - 30) for c in base_color)
            
            
            for j in range(liquid_rect.height):
                ratio = j / liquid_rect.height
                current_color = tuple(
                    int(light_color[k] * (1 - ratio) + dark_color[k] * ratio)
                    for k in range(3)
                )
                line_rect = pygame.Rect(liquid_rect.x, liquid_rect.y + j, liquid_rect.width, 1)
                pygame.draw.rect(screen, current_color, line_rect)
            
            
            surface_rect = pygame.Rect(draw_x + 10, liquid_y + bubble_offset, BOTTLE_WIDTH - 20, 6)
            surface_surf = pygame.Surface((BOTTLE_WIDTH - 20, 6), pygame.SRCALPHA)
            pygame.draw.rect(surface_surf, (*light_color, 120), (0, 0, BOTTLE_WIDTH - 20, 6), border_radius=3)
            screen.blit(surface_surf, surface_rect)
            
            
            pygame.draw.rect(screen, dark_color, liquid_rect, 1, border_radius=3)
    
    def draw(self, screen, selected=False):
        self.update()
        draw_x, draw_y = self.draw_3d_bottle(screen, selected)
        self.draw_liquids(screen, draw_x, draw_y)

class WaterSortGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Water Sort Puzzle - 3D Edition")
        self.clock = pygame.time.Clock()
        
        
        self.title_font = pygame.font.Font(None, 48)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        
        self.current_level = 1
        self.bottles = []
        self.selected_bottle = None
        self.moves = 0
        self.max_level = 100
        self.pouring_effect = None
        
       
        self.background_time = 0
        self.success_animation = 0
        self.success_particles = []
        
        
        self.save_file = "water_sort_save.json"
        self.load_progress()
        
        self.generate_level(self.current_level)
        
    def load_progress(self):
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r') as f:
                    data = json.load(f)
                    self.current_level = data.get('level', 1)
        except:
            self.current_level = 1
    
    def save_progress(self):
        try:
            with open(self.save_file, 'w') as f:
                json.dump({'level': self.current_level}, f)
        except:
            pass
    
    def generate_level(self, level):
        self.bottles = []
        self.selected_bottle = None
        self.moves = 0
        self.pouring_effect = None
        self.success_animation = 0
        self.success_particles = []
        
        
        if level <= 10:
            num_colors = min(3 + (level - 1) // 3, 6)
            empty_bottles = 2
        elif level <= 30:
            num_colors = min(4 + (level - 11) // 4, 8)
            empty_bottles = 2
        elif level <= 60:
            num_colors = min(6 + (level - 31) // 6, 10)
            empty_bottles = min(2 + (level - 31) // 15, 3)
        else:
            num_colors = min(8 + (level - 61) // 8, 12)
            empty_bottles = min(3 + (level - 61) // 20, 4)
        
        total_bottles = num_colors + empty_bottles
        
        
        bottles_per_row = 7
        start_x = (WINDOW_WIDTH - bottles_per_row * (BOTTLE_WIDTH + 30)) // 2
        start_y = 180
        
        for i in range(total_bottles):
            row = i // bottles_per_row
            col = i % bottles_per_row
            x = start_x + col * (BOTTLE_WIDTH + 30)
            y = start_y + row * (BOTTLE_HEIGHT + 40)
            bottle = Bottle(x, y)
            self.bottles.append(bottle)
        
        
        all_liquids = []
        for color_idx in range(num_colors):
            color = LIQUID_COLORS[color_idx]
            for _ in range(4):
                all_liquids.append(color)
        
        random.shuffle(all_liquids)
        
       
        liquid_idx = 0
        for i in range(total_bottles - empty_bottles):
            bottle = self.bottles[i]
            for _ in range(4):
                if liquid_idx < len(all_liquids):
                    bottle.add_liquid(all_liquids[liquid_idx])
                    liquid_idx += 1
        
        
        attempts = 0
        while not self.is_solvable() and attempts < 10:
            self.shuffle_bottles()
            attempts += 1
    
    def shuffle_bottles(self):
        all_liquids = []
        for bottle in self.bottles:
            all_liquids.extend(bottle.liquids)
            bottle.liquids = []
        
        random.shuffle(all_liquids)
        
        liquid_idx = 0
        empty_count = sum(1 for bottle in self.bottles if bottle.is_empty())
        
        for i in range(len(self.bottles) - empty_count):
            bottle = self.bottles[i]
            for _ in range(4):
                if liquid_idx < len(all_liquids):
                    bottle.add_liquid(all_liquids[liquid_idx])
                    liquid_idx += 1
    
    def is_solvable(self):
        color_count = {}
        for bottle in self.bottles:
            for liquid in bottle.liquids:
                color_count[liquid] = color_count.get(liquid, 0) + 1
        
        for count in color_count.values():
            if count != 4:
                return False
        
        return True
    
    def handle_click(self, pos):
        if self.pouring_effect and self.pouring_effect.active:
            return
            
        clicked_bottle = None
        for bottle in self.bottles:
            if (bottle.x <= pos[0] <= bottle.x + BOTTLE_WIDTH and
                bottle.y <= pos[1] <= bottle.y + BOTTLE_HEIGHT):
                clicked_bottle = bottle
                break
        
        if not clicked_bottle:
            self.selected_bottle = None
            return
        
        if self.selected_bottle is None:
            if not clicked_bottle.is_empty():
                self.selected_bottle = clicked_bottle
        else:
            if clicked_bottle == self.selected_bottle:
                self.selected_bottle = None
            else:
                if self.pour_liquid(self.selected_bottle, clicked_bottle):
                    self.moves += 1
                    
                    color = self.selected_bottle.get_top_color() if self.selected_bottle.liquids else (255, 255, 255)
                    self.pouring_effect = PouringEffect(self.selected_bottle, clicked_bottle, color)
                self.selected_bottle = None
    
    def pour_liquid(self, from_bottle, to_bottle):
        if from_bottle.is_empty():
            return False
        
        if to_bottle.is_full():
            return False
        
        from_color = from_bottle.get_top_color()
        to_color = to_bottle.get_top_color()
        
        if to_color is not None and to_color != from_color:
            return False
        
        from_count = from_bottle.get_top_count()
        to_space = to_bottle.available_space()
        pour_count = min(from_count, to_space)
        
        for _ in range(pour_count):
            liquid = from_bottle.remove_liquid()
            to_bottle.add_liquid(liquid)
        
        return True
    
    def is_level_complete(self):
        complete = all(bottle.is_complete() for bottle in self.bottles)
        if complete and self.success_animation == 0:
            self.success_animation = 1
            
            for _ in range(50):
                particle = {
                    'x': random.randint(0, WINDOW_WIDTH),
                    'y': random.randint(0, WINDOW_HEIGHT // 2),
                    'vx': random.uniform(-3, 3),
                    'vy': random.uniform(-5, -1),
                    'color': random.choice(LIQUID_COLORS),
                    'life': 100,
                    'size': random.randint(3, 8)
                }
                self.success_particles.append(particle)
        return complete
    
    def update_success_animation(self):
        if self.success_animation > 0:
            self.success_animation += 1
            
            
            for particle in self.success_particles[:]:
                particle['x'] += particle['vx']
                particle['y'] += particle['vy']
                particle['vy'] += 0.1  
                particle['life'] -= 1
                if particle['life'] <= 0:
                    self.success_particles.remove(particle)
    
    def draw_background(self):
        self.background_time += 0.01
        
        
        for y in range(WINDOW_HEIGHT):
            ratio = y / WINDOW_HEIGHT
            color = tuple(
                int(BACKGROUND[i] * (1 - ratio * 0.3) + UI_COLOR[i] * (ratio * 0.3))
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (WINDOW_WIDTH, y))
        
       
        for i in range(0, WINDOW_WIDTH + 100, 100):
            for j in range(0, WINDOW_HEIGHT + 100, 100):
                alpha = int(20 * (1 + math.sin(self.background_time + i * 0.01 + j * 0.01)))
                surf = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.circle(surf, (*ACCENT_COLOR, alpha), (25, 25), 25)
                self.screen.blit(surf, (i - 25, j - 25))
    
    def draw_ui(self):
        
        title_text = self.title_font.render(f"Water Sort Puzzle", True, WHITE)
        title_shadow = self.title_font.render(f"Water Sort Puzzle", True, (0, 0, 0))
        
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 40))
        shadow_rect = title_shadow.get_rect(center=(WINDOW_WIDTH // 2 + 2, 42))
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title_text, title_rect)
        
        
        level_text = self.font.render(f"Level: {self.current_level}/100", True, WHITE)
        moves_text = self.font.render(f"Moves: {self.moves}", True, WHITE)
        
        self.screen.blit(level_text, (30, 80))
        self.screen.blit(moves_text, (30, 120))
        
        
        progress_rect = pygame.Rect(WINDOW_WIDTH - 250, 80, 200, 20)
        pygame.draw.rect(self.screen, UI_COLOR, progress_rect, border_radius=10)
        
        progress_width = int((self.current_level / self.max_level) * 200)
        if progress_width > 0:
            progress_fill = pygame.Rect(WINDOW_WIDTH - 250, 80, progress_width, 20)
            pygame.draw.rect(self.screen, ACCENT_COLOR, progress_fill, border_radius=10)
        
        pygame.draw.rect(self.screen, WHITE, progress_rect, 2, border_radius=10)
        
        progress_text = self.small_font.render(f"{self.current_level}/{self.max_level}", True, WHITE)
        progress_text_rect = progress_text.get_rect(center=progress_rect.center)
        self.screen.blit(progress_text, progress_text_rect)
    
    def draw_buttons(self):
        button_width = 120
        button_height = 40
        button_y = WINDOW_HEIGHT - 60
        button_spacing = 140
        start_x = (WINDOW_WIDTH - (3 * button_width + 2 * button_spacing)) // 2
        
        buttons = [
            ("Restart", start_x),
            ("Previous", start_x + button_spacing),
            ("Next", start_x + 2 * button_spacing)
        ]
        
        for i, (text, x) in enumerate(buttons):
            
            enabled = True
            if text == "Previous" and self.current_level <= 1:
                enabled = False
            elif text == "Next" and self.current_level >= self.max_level:
                enabled = False
            
            
            if enabled:
                color = ACCENT_COLOR
                text_color = WHITE
            else:
                color = UI_COLOR
                text_color = GRAY
            
            
            button_rect = pygame.Rect(x, button_y, button_width, button_height)
            
            
            shadow_rect = pygame.Rect(x + 2, button_y + 2, button_width, button_height)
            pygame.draw.rect(self.screen, (0, 0, 0, 100), shadow_rect, border_radius=8)
            
            
            pygame.draw.rect(self.screen, color, button_rect, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, button_rect, 2, border_radius=8)
            
            
            button_text = self.small_font.render(text, True, text_color)
            text_rect = button_text.get_rect(center=button_rect.center)
            self.screen.blit(button_text, text_rect)
    
    def draw_success_message(self):
        if self.is_level_complete():
            
            for particle in self.success_particles:
                alpha = min(255, particle['life'] * 2)
                color = (*particle['color'], alpha)
                
                surf = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
                pygame.draw.circle(surf, color, (particle['size'], particle['size']), particle['size'])
                self.screen.blit(surf, (particle['x'] - particle['size'], particle['y'] - particle['size']))
            
            
            pulse = int(20 * (1 + math.sin(self.success_animation * 0.3)))
            success_color = tuple(min(255, c + pulse) for c in ACCENT_COLOR)
            
            success_text = self.font.render("🎉 LEVEL COMPLETE! 🎉", True, success_color)
            instruction_text = self.small_font.render("Press SPACE or click Next to continue", True, WHITE)
            
            success_rect = success_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
            instruction_rect = instruction_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
            
            
            bg_rect = pygame.Rect(success_rect.x - 20, success_rect.y - 10, 
                                success_rect.width + 40, 60)
            bg_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(bg_surf, (0, 0, 0, 150), (0, 0, bg_rect.width, bg_rect.height), border_radius=10)
            self.screen.blit(bg_surf, bg_rect)
            
            self.screen.blit(success_text, success_rect)
            self.screen.blit(instruction_text, instruction_rect)
    
    def next_level(self):
        if self.current_level < self.max_level:
            self.current_level += 1
            self.save_progress()
            self.generate_level(self.current_level)
    
    def previous_level(self):
        if self.current_level > 1:
            self.current_level -= 1
            self.generate_level(self.current_level)
    
    def restart_level(self):
        self.generate_level(self.current_level)
    
    def handle_button_click(self, pos):
        button_width = 120
        button_height = 40
        button_y = WINDOW_HEIGHT - 60
        button_spacing = 140
        start_x = (WINDOW_WIDTH - (3 * button_width + 2 * button_spacing)) // 2
        
        buttons = [
            ("Restart", start_x, True),
            ("Previous", start_x + button_spacing, self.current_level > 1),
            ("Next", start_x + 2 * button_spacing, self.current_level < self.max_level)
        ]
        
        for text, x, enabled in buttons:
            if enabled:
                button_rect = pygame.Rect(x, button_y, button_width, button_height)
                if button_rect.collidepoint(pos):
                    if text == "Restart":
                        self.restart_level()
                    elif text == "Previous":
                        self.previous_level()
                    elif text == "Next":
                        self.next_level()
                    return True
        
        return False
    
    def draw(self):
        self.draw_background()
        self.draw_ui()
        
        
        for bottle in self.bottles:
            bottle.draw(self.screen, bottle == self.selected_bottle)
        
        
        if self.pouring_effect:
            if not self.pouring_effect.update():
                self.pouring_effect = None
            else:
                self.pouring_effect.draw(self.screen)
        
        
        self.update_success_animation()
        
        
        self.draw_buttons()
        self.draw_success_message()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  
                        if not self.handle_button_click(event.pos):
                            self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.is_level_complete() and self.current_level < self.max_level:
                            self.next_level()
                    elif event.key == pygame.K_r:
                        self.restart_level()
                    elif event.key == pygame.K_LEFT and self.current_level > 1:
                        self.previous_level()
                    elif event.key == pygame.K_RIGHT and self.current_level < self.max_level:
                        self.next_level()
            
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = WaterSortGame()
    game.run()