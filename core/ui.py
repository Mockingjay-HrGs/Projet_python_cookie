
import pygame

def _render_multiline(text, font, color, max_width, max_lines):
    words = text.split()
    lines = []
    current = ""
    def surf_for(s):
        return font.render(s, True, color)
    while words and len(lines) < max_lines:
        w = words.pop(0)
        candidate = (w if not current else current + " " + w)
        surf = surf_for(candidate)
        if surf.get_width() <= max_width:
            current = candidate
        else:
            if current == "":
                cut = w
                while surf_for(cut + "…").get_width() > max_width and len(cut) > 1:
                    cut = cut[:-1]
                lines.append(surf_for(cut + ("…" if words or current else "")))
                current = ""
            else:
                lines.append(surf_for(current))
                current = w
    if current and len(lines) < max_lines:
        lines.append(surf_for(current))

    if words and lines:
        last = lines[-1]
        text_surface = last
        s = text_surface
        ell = font.render("…", True, color)
        txt = last
        new_surf = pygame.Surface((text_surface.get_width(), text_surface.get_height()), pygame.SRCALPHA)
        new_surf.blit(text_surface, (0,0))
        if ell.get_width() < new_surf.get_width():
            new_surf.blit(ell, (new_surf.get_width() - ell.get_width(), 0))
        lines[-1] = new_surf

    return [(s, s.get_rect()) for s in lines]

class Button:
    def __init__(self, rect, text, font, on_click=None, 
                 color_normal=(60, 60, 70), color_hover=(80, 80, 100), color_active=(40, 120, 200),
                 text_color=(255, 255, 255), padding=12, align="left"):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.on_click = on_click
        self.color_normal = color_normal
        self.color_hover = color_hover
        self.color_active = color_active
        self.text_color = text_color
        self.padding = padding
        self.align = align
        self._is_hover = False
        self._is_active = False
        self._enabled = True
        self._max_lines = 2

    def set_enabled(self, enabled: bool):
        self._enabled = enabled

    def handle_event(self, event):
        if not self._enabled:
            return
        if event.type == pygame.MOUSEMOTION:
            self._is_hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._is_hover:
                self._is_active = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._is_active and self._is_hover:
                if self.on_click:
                    self.on_click()
            self._is_active = False

    def draw(self, surface):
        color = self.color_normal
        if not self._enabled:
            color = (50, 50, 58)
        else:
            if self._is_active:
                color = self.color_active
            elif self._is_hover:
                color = self.color_hover

        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2, border_radius=10)

        inner_w = self.rect.width - 2*self.padding
        lines = _render_multiline(self.text, self.font, self.text_color, inner_w, self._max_lines)

        total_h = sum([r[0].get_height() for r in lines])
        y = self.rect.y + self.padding + max(0, (self.rect.height - 2*self.padding - total_h)//2)
        for surf_line, r in lines:
            if self.align == "left":
                x = self.rect.x + self.padding
            else:
                x = self.rect.centerx - surf_line.get_width()//2
            surface.blit(surf_line, (x, y))
            y += surf_line.get_height()
