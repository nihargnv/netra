import socket
import cv2
import numpy as np
import struct

def receive_frames(host='0.0.0.0', port=9999):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    data = b''
    payload_size = struct.calcsize("!I")

    while True:
        # Receive message size
        while len(data) < payload_size:
            packet = s.recv(4096)
            if not packet: break
            data += packet
        packed_msg_size = data[:payload_size]
        data = data[payload_size:]
        msg_size = struct.unpack("!I", packed_msg_size)[0]

        # Receive frame data
        while len(data) < msg_size:
            data += s.recv(4096)
        frame_data = data[:msg_size]
        data = data[msg_size:]

        # Decode and show frame
        frame = cv2.imdecode(np.frombuffer(frame_data, np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            cv2.imshow('Live Feed from Pi', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    s.close()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    receive_frames(host='192.168.187.197', port=9999)  # replace with actual IP
