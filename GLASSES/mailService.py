import os
import time
import smtplib
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def read_wifi_details(filename="wifi_details.txt"):
    wifi_details = {}
    try:
        with open(filename, 'r') as file:
            for line in file:
                key, value = line.strip().split(": ")
                wifi_details[key.strip()] = value.strip()
    except FileNotFoundError:
        print("Wi-Fi details file not found.")
    return wifi_details


def configure_wpa_supplicant(ssid, password):
    with open("/etc/wpa_supplicant/wpa_supplicant.conf", "w") as file:
        file.write(f"""
        ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
        update_config=1
        country=GB

        network={{
            ssid="{ssid}"
            psk="{password}"
        }}
        """)
    os.system("sudo wpa_cli -i wlan0 reconfigure")
    time.sleep(10)  # Wait for the connection to establish


def is_connected():
    try:
        socket.create_connection(("8.8.8.8", 53))  # Google's DNS server
        return True
    except OSError:
        return False


def get_ip_address():
    hostname = socket.gethostname()
    return socket.gethostbyname(hostname)


def send_email(subject, body, to_email):
    from_email = "neku.enduku2005@gmail.com"
    from_password = "atmvduoiisjowqtp"  # Use the app-specific password here

    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, from_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print("Email sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")


def main():
    # wifi_details = read_wifi_details()

    # if not wifi_details:
    #     print("Wi-Fi details not found.")
    #     return

    # ssid = wifi_details.get("SSID")
    # password = wifi_details.get("PASSWORD")
    # recipient_email = "nihargnv@gamil.com"  # Replace with your recipient email

    # if not ssid or not password:
    #     print("Wi-Fi credentials missing in the configuration file.")
    #     return

    # print(f"Attempting to connect to Wi-Fi network: {ssid}")
    # configure_wpa_supplicant(ssid, password)

    # if is_connected():
    #     ip_address = get_ip_address()
    #     subject = "Raspberry Pi Connected"
    #     body = f"Successfully connected to {ssid}.\nIP Address: {ip_address}"
    #     send_email(subject, body, recipient_email)
    # else:
    #     subject = "Wi-Fi Connection Failed"
    #     body = f"Failed to connect to {
    #         ssid}. Please check the Wi-Fi credentials or the network."
    #     send_email(subject, body, recipient_email)
    for i in range(10):
        send_email("Testing....", "Test ra puka...", "josephkandakatla@gmail.com")


if __name__ == "__main__":
    main()
