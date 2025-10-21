import math
import os
import time

class RotatingCube:
    def __init__(self, console_width=80, console_height=40):
        self.console_width = console_width
        self.console_height = console_height
        
        # Вершины куба
        self.vertices = [
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
        ]
        
        # Рёбра куба
        self.edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),  # задняя грань
            (4, 5), (5, 6), (6, 7), (7, 4),  # передняя грань
            (0, 4), (1, 5), (2, 6), (3, 7)   # соединяющие рёбра
        ]
        
        self.angle_x = 0
        self.angle_y = 0
    
    def rotate_point(self, point, angle_x, angle_y):
        x, y, z = point
        
        # # Вращение вокруг X
        # cos_x, sin_x = math.cos(angle_x), math.sin(angle_x)
        # y = y * cos_x - z * sin_x
        # z = y * sin_x + z * cos_x
        
        # Вращение вокруг Y
        cos_y, sin_y = math.cos(angle_y), math.sin(angle_y)
        x = x * cos_y + z * sin_y
        z = -x * sin_y + z * cos_y
        
        return [x, y, z]
    
    def project_point(self, point, distance=10):
        x, y, z = point
        factor = distance / (z + distance)
        return x * factor, y * factor
    
    def scale_to_console(self, x, y):
        scale = min(self.console_width, self.console_height) / 5
        x_console = int(x * scale + self.console_width / 2)
        y_console = int(y * scale + self.console_height / 2)
        return x_console, y_console
    
    def is_visible(self, edge, rotated_vertices):
        i1, i2 = edge
        # Простая проверка: если Z координата положительная, грань видима
        z1 = rotated_vertices[i1][2]
        z2 = rotated_vertices[i2][2]
        return z1 > -2 or z2 > -2  # Эвристика
    
    def get_char_by_depth(self, z):
        if z > 0.5: return '#'
        elif z > 0: return '%'
        elif z > -0.5: return '*'
        else: return ' '

    
    def draw_line(self, buffer, x0, y0, x1, y1, z1, char='#'):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        
        while True:
            if 0 <= y0 < len(buffer) and 0 <= x0 < len(buffer[0]):
                buffer[y0][x0] = self.get_char_by_depth(z1)
            
            if x0 == x1 and y0 == y1:
                break
                
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy
    
    def render_frame(self):
        buffer = [[' ' for _ in range(self.console_width)] 
                 for _ in range(self.console_height)]
        
        # Вращаем и проецируем вершины
        rotated_vertices = []
        projected_vertices = []
        
        for vertex in self.vertices:
            rotated = self.rotate_point(vertex, self.angle_x, self.angle_y)
            rotated_vertices.append(rotated)
            
            projected = self.project_point(rotated)
            x_console, y_console = self.scale_to_console(*projected)
            projected_vertices.append((x_console, y_console))
        
        # Рисуем рёбра
        for edge in self.edges:
            i1, i2 = edge
            z1 = self.vertices[i1][2]
            z2 = self.vertices[i2][2]
            x1, y1 = projected_vertices[i1]
            x2, y2 = projected_vertices[i2]
            if self.is_visible(edge=edge, rotated_vertices=rotated_vertices):
                self.draw_line(buffer=buffer, x0=x1, y0=y1, x1=x2, y1=y2, z1=z2-z1)
        
        return buffer
    
    def animate(self, frames=1000):
        for i in range(frames):
            # Очищаем консоль
            os.system('cls' if os.name == 'nt' else 'clear')
            
            # Рендерим кадр
            buffer = self.render_frame()
            
            # Выводим буфер
            print_buffer(buffer)
            
            # Обновляем углы
            self.angle_x += 0.05
            self.angle_y += 0.03
            
            # Задержка для анимации
            time.sleep(0.01)

def print_buffer(buffer):
    for row in buffer:
        print(''.join(row))

# Запуск анимации
if __name__ == "__main__":
    cube = RotatingCube()
    cube.animate()
