import socket
import time

# Configuration for data communication
RPI_HOST = '192.168.100.62'
DATA_PORT = 5001

# Set up the data socket
data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
data_socket.connect((RPI_HOST, DATA_PORT))

def send_command(command):
    data_socket.send(command.encode())

# Example: Send a command every few seconds
try:
    while True:
        command = input("Enter command to send to Raspberry Pi: ")
        send_command(command)
except KeyboardInterrupt:
    print("\nClosing connection.")

data_socket.close()
