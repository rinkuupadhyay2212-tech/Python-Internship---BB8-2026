class Notification:
    def send(self):
        print("   Sending a generic notification.")

class EmailNotification(Notification):
    def send(self):
        print("   Sending an Email notification with subject and attachment.")

class SMSNotification(Notification):
    def send(self):
        print("   Sending an SMS notification to mobile number.")

notifications = [
    Notification(),
    EmailNotification(),
    SMSNotification(),
    EmailNotification()
]
print("\n6. Sending Notifications:")
for notif in notifications:
    notif.send()