import subprocess
import platform

def get_mac_from_ip(ip_address):
    # First, ping the device to ensure it's in the ARP cache
    try:
        system = platform.system()
        if system == "Windows":
            subprocess.run(["ping", "-n", "1", ip_address], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:  # macOS/Linux
            subprocess.run(["ping", "-c", "1", ip_address], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Get ARP table entry for the IP
        output = subprocess.check_output(["arp", "-a"], shell=True).decode()
        for line in output.splitlines():
            if ip_address in line:
                parts = line.split()
                # On Windows: IP MAC Type
                # On macOS/Linux: IP HWtype Flags HWaddress Mask Device
                for part in parts:
                    if '-' in part or ':' in part:
                        return part  # Likely the MAC address
    except Exception as e:
        print(f"Error: {e}")
    return None


# ip = "192.168.187.197"  # IP of your Raspberry Pi
# mac = get_mac_from_ip(ip)
# if mac:
#     print(f"MAC Address of {ip} is {mac}")
# else:
#     print("Could not find MAC address")

# import subprocess

def get_Device_from_MAC(properties):
    MAC = properties.get("MAC")
    if not MAC:
        return None

    MAC = MAC.replace(":", "-").lower()
    try:
        output = subprocess.check_output("arp -a", shell=True).decode()
        for line in output.splitlines():
            if MAC in line.lower():
                return line.split()[0]  # IP address is usually the first column
    except Exception as e:
        print(f"Error: {e}")
    return None


mac = 'd8-3a-dd-c0-e2-34'

print(get_Device_from_MAC({"MAC": mac}))

# Pi-side (sender)
import cv2
import socket
import struct
import pickle

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('0.0.0.0', 5000))
server_socket.listen(0)
print("Waiting for connection...")

connection, addr = server_socket.accept()
print("Client connected:", addr)

cam = cv2.VideoCapture(0)

while True:
    ret, frame = cam.read()
    if not ret:
        continue

    data = cv2.imencode('.jpg', frame)[1].tobytes()
    message = struct.pack("L", len(data)) + data
    connection.sendall(message)
