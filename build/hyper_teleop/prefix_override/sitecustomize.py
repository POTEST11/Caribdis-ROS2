import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/felipe/Downloads/Micro/hyper_teleop_ws mi/install/hyper_teleop'
