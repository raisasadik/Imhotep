import sys
import mysql.connector
from mysql.connector import Error
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QFrame, QProgressBar
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt
from pathlib import Path


class RegisterWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Imhotep Registration")
        self.resize(1000, 700)
        self.setMinimumSize(500, 500)
        self.setStyleSheet("background-color: #f5f5f5;")

        # Card frame
        self.card = QFrame(self)
        self.card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 20px;
            }
        """)

        # 🔹 Back Button (Top Left)
        self.back_btn = QPushButton("← Back", self)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setGeometry(20, 20, 90, 35)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #4CAF50;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #4CAF50;
                border-radius: 8px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                color: white;
            }
        """)
        self.back_btn.clicked.connect(self.go_back)

        # Title and subtitle
        self.title = QLabel("Imhotep", self.card)
        self.title.setFont(QFont("Arial", 26, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)

        self.subtitle = QLabel("Register your account", self.card)
        self.subtitle.setFont(QFont("Arial", 12))
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setStyleSheet("color: gray;")

        # Input fields
        self.full_name = QLineEdit(self.card)
        self.full_name.setPlaceholderText("Full Name")

        self.unique_code = QLineEdit(self.card)
        self.unique_code.setPlaceholderText("Unique Code (digits only)")

        self.password = QLineEdit(self.card)
        self.password.setPlaceholderText("Set Password (8-16 chars)")
        self.password.setEchoMode(QLineEdit.Password)

        for field in [self.full_name, self.unique_code, self.password]:
            field.setFixedHeight(45)
            field.setStyleSheet("""
                QLineEdit {
                    border: 2px solid #ddd;
                    border-radius: 8px;
                    padding-left: 10px;
                    font-size: 15px;
                }
                QLineEdit:focus {
                    border-color: #4CAF50;
                }
            """)

        # Eye button for password visibility (cross-platform)
        self.eye_button = QPushButton(self.card)
        BASE_DIR = Path(__file__).resolve().parent
        eye_off_path = BASE_DIR / "eye-off.png"
        eye_path = BASE_DIR / "eye.png"

        if eye_off_path.exists():
            self.eye_button.setIcon(QIcon(str(eye_off_path)))
        else:
            self.eye_button.setText("👁️")

        self.eye_button.setCheckable(True)
        self.eye_button.setCursor(Qt.PointingHandCursor)
        self.eye_button.setToolTip("Show/Hide Password")
        self.eye_button.setStyleSheet("""
            QPushButton {
                border: none;
                background-color: transparent;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
                border-radius: 15px;
            }
        """)
        self.eye_button.clicked.connect(self.toggle_password_visibility)

        # Password strength label + visual bar
        self.password_strength = QLabel("", self.card)
        self.password_strength.setAlignment(Qt.AlignLeft)
        self.password_strength.setStyleSheet("color: gray; font-size: 12px; padding-left: 10px;")

        self.strength_bar = QProgressBar(self.card)
        self.strength_bar.setFixedHeight(6)
        self.strength_bar.setTextVisible(False)
        self.strength_bar.setRange(0, 100)
        self.strength_bar.setValue(0)
        self.strength_bar.setStyleSheet("""
            QProgressBar {
                background-color: #ddd;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                border-radius: 3px;
                background-color: #f44336;
            }
        """)

        # Connect to live strength checking
        self.password.textChanged.connect(self.check_password_strength)

        # Info and notification labels
        self.info = QLabel(
            "Please have your NID or Birth Certificate ready for verification.",
            self.card
        )
        self.info.setWordWrap(True)
        self.info.setAlignment(Qt.AlignCenter)
        self.info.setStyleSheet("color: gray; font-size: 12px;")

        self.notification = QLabel("", self.card)
        self.notification.setAlignment(Qt.AlignCenter)
        self.notification.setStyleSheet("color: red; font-size: 13px; font-weight: bold;")

        # Buttons
        self.register_btn = QPushButton("Register", self.card)
        self.register_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.register_btn.clicked.connect(self.register_user)

        self.cancel_btn = QPushButton("Cancel", self.card)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e53935;
            }
        """)
        self.cancel_btn.clicked.connect(self.close)

        self.update_card_layout()

    def update_card_layout(self):
        card_width = int(self.width() * 0.55)
        card_height = int(self.height() * 0.8)
        self.card.resize(card_width, card_height)
        self.card.move((self.width() - card_width) // 2, (self.height() - card_height) // 2)

        self.title.setGeometry(0, int(card_height * 0.05), card_width, 40)
        self.subtitle.setGeometry(0, int(card_height * 0.12), card_width, 25)

        field_width = int(card_width * 0.7)
        field_x = (card_width - field_width) // 2
        self.full_name.setGeometry(field_x, int(card_height * 0.25), field_width, 45)
        self.unique_code.setGeometry(field_x, int(card_height * 0.37), field_width, 45)
        self.password.setGeometry(field_x, int(card_height * 0.49), field_width, 45)

        self.eye_button.setGeometry(
            self.password.x() + self.password.width() - 40,
            self.password.y() + 8,
            30,
            30
        )
        self.eye_button.raise_()

        # Password strength below password field
        self.password_strength.setGeometry(field_x, int(card_height * 0.55), field_width, 20)
        self.strength_bar.setGeometry(field_x, int(card_height * 0.58), field_width, 6)

        self.info.setGeometry(field_x, int(card_height * 0.62), field_width, 40)
        self.notification.setGeometry(field_x, int(card_height * 0.69), field_width, 20)

        btn_width = int((field_width - 20) / 2)
        self.register_btn.setGeometry(field_x, int(card_height * 0.74), btn_width, 45)
        self.cancel_btn.setGeometry(field_x + btn_width + 20, int(card_height * 0.74), btn_width, 45)

    def resizeEvent(self, event):
        self.update_card_layout()

    def toggle_password_visibility(self):
        BASE_DIR = Path(__file__).resolve().parent
        eye_off_path = BASE_DIR / "eye-off.png"
        eye_path = BASE_DIR / "eye.png"

        if self.eye_button.isChecked():
            self.password.setEchoMode(QLineEdit.Normal)
            if eye_path.exists():
                self.eye_button.setIcon(QIcon(str(eye_path)))
            else:
                self.eye_button.setText("🙈")
        else:
            self.password.setEchoMode(QLineEdit.Password)
            if eye_off_path.exists():
                self.eye_button.setIcon(QIcon(str(eye_off_path)))
            else:
                self.eye_button.setText("👁️")

    def check_password_strength(self):
        password = self.password.text()
        score = 0

        if len(password) >= 8:
            score += 1
        if len(password) >= 12:
            score += 1
        if any(c.islower() for c in password):
            score += 1
        if any(c.isupper() for c in password):
            score += 1
        if any(c.isdigit() for c in password):
            score += 1
        if any(c in "!@#$%^&*()-_=+[]{};:'\",.<>?/\\|" for c in password):
            score += 1

        if score <= 2:
            strength = "Weak"
            color = "#f44336"
            bar_value = 30
        elif 3 <= score <= 4:
            strength = "Medium"
            color = "#ff9800"
            bar_value = 65
        else:
            strength = "Strong"
            color = "#4CAF50"
            bar_value = 100

        self.password_strength.setText(f"Password strength: {strength}")
        self.password_strength.setStyleSheet(f"color: {color}; font-size: 12px; padding-left: 10px;")
        self.strength_bar.setValue(bar_value)
        self.strength_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #ddd;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                border-radius: 3px;
                background-color: {color};
            }}
        """)

    def show_notification(self, message, color="red"):
        self.notification.setText(message)
        self.notification.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: bold;")

    def register_user(self):
        fullname = self.full_name.text().strip()
        unique_code = self.unique_code.text().strip()
        password = self.password.text().strip()

        self.notification.clear()

        if not fullname or not unique_code or not password:
            self.show_notification("Please fill in all fields.")
            return

        if " " in unique_code:
            self.show_notification("Unique Code cannot contain spaces!")
            return

        if not unique_code.isdigit():
            self.show_notification("Unique Code must contain digits only!")
            return

        if not (8 <= len(password) <= 16):
            self.show_notification("Password must be 8 to 16 characters long!")
            return

        try:
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password=""
            )
            cursor = conn.cursor()

            cursor.execute("CREATE DATABASE IF NOT EXISTS imhotep_db")
            conn.database = "imhotep_db"
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    fullname VARCHAR(100) NOT NULL,
                    unique_code VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(100) NOT NULL
                )
            """)

            cursor.execute("SELECT * FROM users WHERE unique_code = %s", (unique_code,))
            if cursor.fetchone():
                self.show_notification("Unique Code already exists!")
                return

            cursor.execute(
                "INSERT INTO users (fullname, unique_code, password) VALUES (%s, %s, %s)",
                (fullname, unique_code, password)
            )
            conn.commit()

            self.show_notification("Registration Successful!", color="green")
            self.full_name.clear()
            self.unique_code.clear()
            self.password.clear()
            self.password_strength.clear()
            self.strength_bar.setValue(0)

        except Error as err:
            if "2003" in str(err):
                self.show_notification("MySQL server not running! Please start it.")
            else:
                self.show_notification(f"Database Error: {err}")

        finally:
            try:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
            except:
                pass

    # 🔹 Back button function (you can later link to another window)
    def go_back(self):
        self.close()  # Closes current window


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegisterWindow()
    window.show()
    sys.exit(app.exec_())
