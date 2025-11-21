import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Int32  # Agrega esto
import serial
import time

class SerialBridge(Node):
    def __init__(self):
        super().__init__('serial_bridge')
        # Parámetros configurables
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('wheel_separation', 0.18)  # metros
        self.declare_parameter('wheel_radius', 0.035)     # metros

        port = self.get_parameter('port').value
        baudrate = self.get_parameter('baudrate').value
        self.wheel_separation = self.get_parameter('wheel_separation').value
        self.wheel_radius = self.get_parameter('wheel_radius').value

        try:
            self.serial = serial.Serial(port, baudrate, timeout=1)
            self.get_logger().info(f'Conectado a {port} @ {baudrate}')
        except Exception as e:
            self.get_logger().error(f'No se pudo abrir el puerto serial: {e}')
            self.serial = None

        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10
        )

        self.heading_pub = self.create_publisher(Int32, 'heading', 10)

        self.last_sent = 0
        self.send_interval = 0.05  # 50 ms = 20 Hz

    def cmd_vel_callback(self, msg):
        now = time.time()
        if now - self.last_sent < self.send_interval:
            return  # Ignora si no ha pasado suficiente tiempo
        self.last_sent = now

        v = msg.linear.x
        w = msg.angular.z
        L = self.wheel_separation
        r = self.wheel_radius

        # Velocidad lineal de cada rueda (m/s)
        v_left  = v - (w * L / 2.0)
        v_right = v + (w * L / 2.0)

        # Si solo gira (v == 0, w != 0), fuerza RPM máximo en giro
        MAX_RPM = 255.0
        if abs(v) < 1e-3 and abs(w) > 1e-3:
            # Gira en el lugar: un motor adelante, otro atrás, ambos a máximo
            rpm_left  = -MAX_RPM if w > 0 else MAX_RPM
            rpm_right = MAX_RPM if w > 0 else -MAX_RPM
        else:
            # Normal: calcula RPM según cinemática
            rpm_left  = (v_left  / (2 * 3.1416 * r)) * 60.0
            rpm_right = (v_right / (2 * 3.1416 * r)) * 60.0

        data = f"L:{rpm_left:.2f},R:{rpm_right:.2f}\n"
        self.get_logger().info(f"Enviando: {data.strip()}")

        if self.serial and self.serial.is_open:
            try:
                self.serial.write(data.encode())
                # Espera respuesta del magnetómetro
                line = self.serial.readline().decode().strip()
                if line.startswith("Magnetometro: H:"):
                    heading = int(line.split(": H:")[1])
                    self.heading_pub.publish(Int32(data=heading))
                    self.get_logger().info(f"Rumbo recibido: {heading}")
            except Exception as e:
                self.get_logger().error(f'Error enviando por serial: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = SerialBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.serial and node.serial.is_open:
            node.serial.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()