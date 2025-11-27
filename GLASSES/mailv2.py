import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(subject, html_body, to_email):
    from_email = "neku.enduku2005@gmail.com"
    from_password = "atmvduoiisjowqtp"  # Use the app-specific password here

    # Create message container
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # Attach HTML content
    msg.attach(MIMEText(html_body, 'html'))

    try:
        # Connect to server and send mail
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, from_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print("✅ Email sent successfully.")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")


html_body = """
<html>
  <head>
    <style>
      body {
        font-family: Arial, sans-serif;
        background-color: #f7f7f7;
        margin: 0;
        padding: 0;
      }
      .container {
        max-width: 600px;
        margin: 20px auto;
        background: #fff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
      }
      h2 {
        color: #6a1b9a;
        text-align: center;
      }
      p {
        font-size: 16px;
        color: #333;
        line-height: 1.5;
      }
      .btn {
        display: inline-block;
        background-color: #6a1b9a;
        color: white !important;
        padding: 12px 20px;
        margin: 20px 0;
        text-decoration: none;
        border-radius: 5px;
        text-align: center;
      }
      .footer {
        text-align: center;
        font-size: 12px;
        color: #888;
        margin-top: 20px;
      }
    </style>
  </head>
  <body>
    <div class="container">
      <h2>✨ Welcome to Spectrum ✨</h2>
      <p>Hi there,</p>
      <p>We're excited to have you on board! Explore our platform and discover amazing features designed just for you.</p>
      <p style="text-align:center;">
        <a href="https://your-website.com" class="btn">Visit Our Website</a>
      </p>
      <p>If you have any questions, feel free to reply to this email — we’re here to help!</p>
      <div class="footer">
        &copy; 2025 Spectrum. All rights reserved.
      </div>
    </div>
  </body>
</html>
"""


send_email("Your HTML Mail Subject", html_body, "nihargnv@gmail.com")
for i in range(10):
    send_email("Your HTML Mail Subject", html_body, "josephkandakatla@gmail.com")

