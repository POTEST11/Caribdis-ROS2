import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
import pygame
import sys
from std_msgs.msg import Int32

class JoyInterface(Node):
    def __init__(self):
        super().__init__('joy_interface')
        self.subscription = self.create_subscription(
            Joy,
            'joy',
            self.joy_callback,
            10
        )
        # Usaremos los primeros 5 ejes por compatibilidad
        self.axes = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.heading = 0

        # Inicializa pygame
        pygame.init()
        self.screen = pygame.display.set_mode((400, 400))
        pygame.display.set_caption('Joystick Visualizer')
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 24)

        self.heading_sub = self.create_subscription(
            Int32,
            'heading',
            self.heading_callback,
            10
        )

    def joy_callback(self, msg):
        # Actualiza los 5 ejes si están disponibles
        for i in range(5):
            if len(msg.axes) > i:
                self.axes[i] = msg.axes[i]

    def heading_callback(self, msg):
        self.heading = msg.data

    def run(self):
        running = True
        while running:
            rclpy.spin_once(self, timeout_sec=0)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            self.screen.fill((30, 30, 30))
            # Dibuja fondo de ambos joysticks
            pygame.draw.circle(self.screen, (100, 100, 100), (120, 200), 80, 5)  # Izquierdo
            pygame.draw.circle(self.screen, (100, 100, 100), (280, 200), 80, 5)  # Derecho

            # Dibuja posición actual de joystick izquierdo (invierte eje X)
            lx = int(120 - self.axes[0] * 60)
            ly = int(200 - self.axes[1] * 60)
            pygame.draw.circle(self.screen, (0, 200, 0), (lx, ly), 18)

            # Dibuja posición actual de joystick derecho (invierte eje X)
            rx = int(280 - self.axes[3] * 60)
            ry = int(200 - self.axes[4] * 60)
            pygame.draw.circle(self.screen, (0, 0, 200), (rx, ry), 18)

            # Muestra valores de los ejes en pantalla
            axes_text = self.font.render(f"Axes: {', '.join(f'{a:.2f}' for a in self.axes)}", True, (255, 255, 255))
            self.screen.blit(axes_text, (10, 10))
            # Muestra rumbo
            heading_text = self.font.render(f"Heading: {self.heading}°", True, (255, 255, 0))
            self.screen.blit(heading_text, (10, 40))

            pygame.display.flip()
            self.clock.tick(30)

        pygame.quit()
        sys.exit()

def main(args=None):
    rclpy.init(args=args)
    node = JoyInterface()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()