# ImhotepApp.py
import sys
import re
import mysql.connector
from mysql.connector import Error, errors as db_errors
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QMessageBox, QVBoxLayout, QHBoxLayout, QFrame, QProgressBar,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt5.QtGui import QFont, QIcon, QColor, QCursor
from PyQt5.QtCore import Qt
from pathlib import Path

# -------------------- Common Authentication Handler --------------------
class AuthHandler:
    @staticmethod
    def connect_db():
        try:
            conn = mysql.connector.connect(
                host="localhost", user="root", password="", database="imhotep_db"
            )
            return conn
        except db_errors.Error as e:
            return None

    @staticmethod
    def verify_user_credentials(unique_code, password):
        try:
            conn = AuthHandler.connect_db()
            if not conn:
                return "Database connection failed"
            cur = conn.cursor()
            cur.execute("SELECT password FROM users WHERE unique_code=%s", (unique_code,))
            result = cur.fetchone()
            cur.close()
            conn.close()
            if result and result[0] == password:
                return "Login Success"
            else:
                return "Invalid Credentials"
        except db_errors.Error as e:
            return "Database Error: " + str(e)

    @staticmethod
    def reset_user_password(unique_code, new_password):
        try:
            conn = AuthHandler.connect_db()
            if not conn:
                return "Database connection failed"
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE unique_code=%s", (unique_code,))
            if cur.fetchone() is None:
                return "Unique Code not found"
            cur.execute("UPDATE users SET password=%s WHERE unique_code=%s", (new_password, unique_code))
            conn.commit()
            cur.close()
            conn.close()
            return "Password successfully updated"
        except db_errors.Error as e:
            return "Database Error: " + str(e)


# -------------------- Forgot Password Window --------------------
class ForgotPasswordUI(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("Reset Password - Imhotep")
        self.resize(parent.width(), parent.height())
        self.setStyleSheet("background-color: #f4f5f7;")
        self.setMinimumSize(400, 450)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.card = QFrame(self)
        self.card.setStyleSheet("QFrame { background-color: white; border-radius: 18px; }")
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.card.setGraphicsEffect(shadow)

        self.back_btn = QPushButton("← Back", self)
        self.back_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC3545;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E94B5A;
            }
        """)
        self.back_btn.clicked.connect(self.close_window)

        self.setup_ui()
        self.adjust_positions()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjust_positions()

    def adjust_positions(self):
        win_w, win_h = self.width(), self.height()
        card_w, card_h = int(win_w * 0.65), int(win_h * 0.7)
        card_x, card_y = (win_w - card_w) // 2, (win_h - card_h) // 2
        self.card.setGeometry(card_x, card_y, card_w, card_h)
        self.back_btn.setGeometry(20, 20, 80, 32)

    def setup_ui(self):
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        title = QLabel("Imhotep")
        title.setFont(QFont("Arial Black", 18))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Reset your password")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #555;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        self.code = QLineEdit()
        self.code.setPlaceholderText("Unique Code")
        self.code.setFixedHeight(38)
        self.code.setStyleSheet(self._line_style())
        self.code.textChanged.connect(lambda txt: self._remove_spaces_in_lineedit(self.code))
        layout.addWidget(self.code)

        pwd_row = QHBoxLayout()
        pwd_row.setSpacing(8)
        self.new_pwd = QLineEdit()
        self.new_pwd.setPlaceholderText("New Password")
        self.new_pwd.setEchoMode(QLineEdit.Password)
        self.new_pwd.setFixedHeight(38)
        self.new_pwd.setStyleSheet(self._line_style())
        self.new_pwd.textChanged.connect(self.check_strength)
        pwd_row.addWidget(self.new_pwd)

        self.show_pwd_btn = QPushButton("👁")
        self.show_pwd_btn.setFixedWidth(40)
        self.show_pwd_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.show_pwd_btn.clicked.connect(lambda: self._toggle_echo(self.new_pwd, self.show_pwd_btn))
        self.show_pwd_btn.setStyleSheet(self._small_icon_button_style())
        pwd_row.addWidget(self.show_pwd_btn)
        layout.addLayout(pwd_row)

        self.strength_label = QLabel("")
        self.strength_label.setFont(QFont("Arial", 8))
        self.strength_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.strength_label)

        conf_row = QHBoxLayout()
        conf_row.setSpacing(8)
        self.confirm_pwd = QLineEdit()
        self.confirm_pwd.setPlaceholderText("Confirm Password")
        self.confirm_pwd.setEchoMode(QLineEdit.Password)
        self.confirm_pwd.setFixedHeight(38)
        self.confirm_pwd.setStyleSheet(self._line_style())
        conf_row.addWidget(self.confirm_pwd)

        self.show_conf_btn = QPushButton("👁")
        self.show_conf_btn.setFixedWidth(40)
        self.show_conf_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.show_conf_btn.clicked.connect(lambda: self._toggle_echo(self.confirm_pwd, self.show_conf_btn))
        self.show_conf_btn.setStyleSheet(self._small_icon_button_style())
        conf_row.addWidget(self.show_conf_btn)
        layout.addLayout(conf_row)

        info = QLabel("For verification, please have your NID or Birth Certificate ready.")
        info.setFont(QFont("Arial", 8))
        info.setStyleSheet("color: #777;")
        info.setAlignment(Qt.AlignCenter)
        layout.addWidget(info)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        submit_btn = self.create_button("Submit", "#1EBE64", "#2ED97A")
        submit_btn.clicked.connect(self.reset_password)
        btn_row.addWidget(submit_btn)

        cancel_btn = self.create_button("Cancel", "#DC3545", "#E94B5A")
        cancel_btn.clicked.connect(self.close_window)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color:red;")
        self.error_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_label)

    def _line_style(self):
        return """
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 8px;
                padding-left: 10px;
                font-size: 11pt;
                background-color: #fff;
            }
            QLineEdit:focus {
                border: 2px solid #1EBE64;
            }
        """

    def _small_icon_button_style(self):
        return """
            QPushButton {
                background-color: transparent;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 12pt;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """

    def _toggle_echo(self, line_edit: QLineEdit, btn: QPushButton):
        if line_edit.echoMode() == QLineEdit.Password:
            line_edit.setEchoMode(QLineEdit.Normal)
            btn.setText("🙈")
        else:
            line_edit.setEchoMode(QLineEdit.Password)
            btn.setText("👁")

    def _remove_spaces_in_lineedit(self, lineedit: QLineEdit):
        text = lineedit.text()
        if " " in text:
            cursor_pos = lineedit.cursorPosition()
            new_text = text.replace(" ", "")
            lineedit.blockSignals(True)
            lineedit.setText(new_text)
            lineedit.setCursorPosition(max(0, cursor_pos - (len(text) - len(new_text))))
            lineedit.blockSignals(False)

    def create_button(self, text, color, hover_color):
        btn = QPushButton(text)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.setFixedHeight(36)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border-radius: 8px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """)
        return btn

    def check_strength(self):
        pwd = self.new_pwd.text()
        strength = self.get_password_strength(pwd)
        if strength == "Weak":
            self.strength_label.setText("Password Strength: Weak")
            self.strength_label.setStyleSheet("color: red;")
        elif strength == "Medium":
            self.strength_label.setText("Password Strength: Medium")
            self.strength_label.setStyleSheet("color: orange;")
        elif strength == "Strong":
            self.strength_label.setText("Password Strength: Strong")
            self.strength_label.setStyleSheet("color: green;")
        else:
            self.strength_label.setText("")

    def get_password_strength(self, password: str) -> str:
        if len(password) < 8 or len(password) > 16:
            return "Weak"
        lower = re.search(r"[a-z]", password)
        upper = re.search(r"[A-Z]", password)
        digit = re.search(r"\d", password)
        special = re.search(r"[^A-Za-z0-9\s]", password)
        if all([lower, upper, digit, special]):
            if len(password) >= 12:
                return "Strong"
            return "Medium"
        return "Weak"

    def reset_password(self):
        code = self.code.text().strip().replace(" ", "")
        new = self.new_pwd.text().strip()
        confirm = self.confirm_pwd.text().strip()
        self.error_label.setText("")
        if not code or not new or not confirm:
            self.error_label.setText("Please fill all fields.")
            return
        if new != confirm:
            self.error_label.setText("Passwords do not match.")
            return
        strength = self.get_password_strength(new)
        if strength == "Weak":
            self.error_label.setText("Password must be 8–16 chars with upper, lower, digit, special.")
            return

        result = AuthHandler.reset_user_password(code, new)
        if "successfully" in result:
            self.error_label.setStyleSheet("color:green;")
        else:
            self.error_label.setStyleSheet("color:red;")
        self.error_label.setText(result)

    def close_window(self):
        self.close()
        try:
            self.parent.show()
        except Exception:
            pass


# -------------------- Register Window (original register.py, kept visual + logic) --------------------
class RegisterWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("Imhotep Registration")
        self.resize(1000, 700)
        self.setMinimumSize(600, 500)
        self.setStyleSheet("background-color: #f5f5f5;")

        # Card frame
        self.card = QFrame(self)
        self.card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 20px;
            }
        """)

        # Back button
        self.back_btn = QPushButton("← Back", self)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #4CAF50;
                font-weight: 600;
                font-size: 14px;
                font-family: 'Segoe UI';
                border: 2px solid #4CAF50;
                border-radius: 8px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                color: white;
            }
        """)
        self.back_btn.setFixedSize(90, 35)
        self.back_btn.move(20, 20)
        self.back_btn.clicked.connect(self.go_back)

        # Title and subtitle
        self.title = QLabel("Imhotep")
        self.title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)

        self.subtitle = QLabel("Register your account")
        self.subtitle.setFont(QFont("Segoe UI", 12))
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setStyleSheet("color: gray;")

        # Input fields
        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Full Name")

        self.unique_code = QLineEdit()
        self.unique_code.setPlaceholderText("Unique Code (digits only)")

        self.password = QLineEdit()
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
                    font-family: 'Segoe UI';
                }
                QLineEdit:focus {
                    border-color: #4CAF50;
                }
            """)

        # Eye button inside password field
        self.eye_button = QPushButton(self.password)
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
        self.eye_button.setFixedSize(24, 24)
        self.eye_button.setStyleSheet("""
            QPushButton {
                border: none;
                background-color: transparent;
                opacity: 0.6;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.05);
                border-radius: 12px;
                opacity: 1.0;
            }
        """)
        self.eye_button.clicked.connect(self.toggle_password_visibility)
        self.password.textChanged.connect(self.adjust_eye_position)

        # Password strength UI
        self.password_strength = QLabel("")
        self.password_strength.setAlignment(Qt.AlignLeft)
        self.password_strength.setStyleSheet("color: gray; font-size: 12px; padding-left: 5px; font-family: 'Segoe UI';")

        self.strength_bar = QProgressBar()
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

        self.password.textChanged.connect(self.check_password_strength)

        # Info and notification
        self.info = QLabel("Please have your NID or Birth Certificate ready for verification.")
        self.info.setWordWrap(True)
        self.info.setAlignment(Qt.AlignCenter)
        self.info.setStyleSheet("color: gray; font-size: 12px; font-family: 'Segoe UI';")

        self.notification = QLabel("")
        self.notification.setAlignment(Qt.AlignCenter)
        self.notification.setStyleSheet("color: red; font-size: 13px; font-weight: bold; font-family: 'Segoe UI';")

        # Buttons
        self.register_btn = QPushButton("Register")
        self.register_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: 600;
                font-size: 14px;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.register_btn.clicked.connect(self.register_user)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: 600;
                font-size: 14px;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background-color: #e53935;
            }
        """)
        self.cancel_btn.clicked.connect(self.close)

        # Buttons layout
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.register_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.setSpacing(20)

        # Card layout
        layout = QVBoxLayout(self.card)
        layout.addStretch(1)
        layout.addWidget(self.title)
        layout.addWidget(self.subtitle)
        layout.addSpacing(20)
        layout.addWidget(self.full_name)
        layout.addWidget(self.unique_code)
        layout.addWidget(self.password)
        layout.addWidget(self.password_strength)
        layout.addWidget(self.strength_bar)
        layout.addSpacing(10)
        layout.addWidget(self.info)
        layout.addWidget(self.notification)
        layout.addSpacing(15)
        layout.addLayout(btn_layout)
        layout.addStretch(1)
        layout.setContentsMargins(60, 40, 60, 40)
        layout.setSpacing(12)

        self.update_card_layout()

    def update_card_layout(self):
        card_width = int(self.width() * 0.55)
        card_height = int(self.height() * 0.8)
        self.card.resize(card_width, card_height)
        self.card.move((self.width() - card_width) // 2, (self.height() - card_height) // 2)
        self.adjust_eye_position()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_card_layout()

    def adjust_eye_position(self):
        """Keep eye button inside password field and center-aligned."""
        self.eye_button.move(
            self.password.width() - self.eye_button.width() - 10,
            (self.password.height() - self.eye_button.height()) // 2
        )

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
        self.password_strength.setStyleSheet(f"color: {color}; font-size: 12px; padding-left: 5px; font-family: 'Segoe UI';")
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
        self.notification.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: bold; font-family: 'Segoe UI';")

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
            conn = mysql.connector.connect(host="localhost", user="root", password="")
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

    def go_back(self):
        # show parent (LoginUI) if provided, else just close
        try:
            if self.parent:
                self.parent.show()
        except Exception:
            pass
        self.close()


# -------------------- Login Window --------------------
class LoginUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Imhotep Login")
        self.resize(480, 520)
        self.setStyleSheet("background-color: #f4f5f7;")
        self.setMinimumSize(400, 450)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.card = QFrame(self)
        self.card.setStyleSheet("QFrame { background-color: white; border-radius: 18px; }")
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.card.setGraphicsEffect(shadow)

        self.back_btn = QPushButton("← Back", self)
        self.back_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC3545;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E94B5A;
            }
        """)
        self.back_btn.clicked.connect(self.close_window)

        self.setup_ui()
        self.adjust_positions()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjust_positions()

    def adjust_positions(self):
        win_w, win_h = self.width(), self.height()
        card_w, card_h = int(win_w * 0.65), int(win_h * 0.7)
        card_x, card_y = (win_w - card_w) // 2, (win_h - card_h) // 2
        self.card.setGeometry(card_x, card_y, card_w, card_h)
        self.back_btn.setGeometry(20, 20, 80, 32)

    def setup_ui(self):
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(14)

        title = QLabel("Imhotep")
        title.setFont(QFont("Arial Black", 18))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Log in to your account")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #555;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        self.unique_code = QLineEdit()
        self.unique_code.setPlaceholderText("Unique Code")
        self.unique_code.setFixedHeight(38)
        self.unique_code.setStyleSheet(self._line_style())
        self.unique_code.textChanged.connect(lambda txt: self._remove_spaces_in_lineedit(self.unique_code))
        layout.addWidget(self.unique_code)

        pwd_row = QHBoxLayout()
        pwd_row.setSpacing(8)
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setFixedHeight(38)
        self.password.setStyleSheet(self._line_style())
        pwd_row.addWidget(self.password)

        self.show_password_btn = QPushButton("👁")
        self.show_password_btn.setFixedWidth(40)
        self.show_password_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.show_password_btn.clicked.connect(lambda: self._toggle_echo(self.password, self.show_password_btn))
        self.show_password_btn.setStyleSheet(self._small_icon_button_style())
        pwd_row.addWidget(self.show_password_btn)
        layout.addLayout(pwd_row)

        forgot = QLabel("<a href='#' style='color:#007BFF;text-decoration:none;'>Forgot Password?</a>")
        forgot.setFont(QFont("Arial", 9))
        forgot.setAlignment(Qt.AlignLeft)
        forgot.setTextInteractionFlags(Qt.TextBrowserInteraction)
        forgot.linkActivated.connect(self.open_forgot_password)
        layout.addWidget(forgot)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color:red;")
        self.error_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_label)

        row = QHBoxLayout()
        row.setSpacing(12)
        self.login_btn = self.create_button("Log In", "#2475FF", "#3B8BFF")
        self.login_btn.clicked.connect(self.handle_login)
        row.addWidget(self.login_btn)

        self.register_btn = self.create_button("Register", "#1EBE64", "#2ED97A")
        # Modified to open RegisterWindow (navigation), while keeping original button visuals and placement
        self.register_btn.clicked.connect(self.open_register_window)
        row.addWidget(self.register_btn)
        layout.addLayout(row)

    def _line_style(self):
        return """
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 8px;
                padding-left: 10px;
                font-size: 11pt;
                background-color: #fff;
            }
            QLineEdit:focus {
                border: 2px solid #1EBE64;
            }
        """

    def _small_icon_button_style(self):
        return """
            QPushButton {
                background-color: transparent;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 12pt;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """

    def _toggle_echo(self, line_edit, btn):
        if line_edit.echoMode() == QLineEdit.Password:
            line_edit.setEchoMode(QLineEdit.Normal)
            btn.setText("🙈")
        else:
            line_edit.setEchoMode(QLineEdit.Password)
            btn.setText("👁")

    def _remove_spaces_in_lineedit(self, lineedit):
        text = lineedit.text()
        if " " in text:
            cursor_pos = lineedit.cursorPosition()
            new_text = text.replace(" ", "")
            lineedit.blockSignals(True)
            lineedit.setText(new_text)
            lineedit.setCursorPosition(max(0, cursor_pos - (len(text) - len(new_text))))
            lineedit.blockSignals(False)

    def create_button(self, text, color, hover_color):
        btn = QPushButton(text)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.setFixedHeight(40)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border-radius: 8px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """)
        return btn

    def open_forgot_password(self):
        self.forgot_window = ForgotPasswordUI(self)
        self.forgot_window.resize(self.width(), self.height())
        self.forgot_window.show()
        self.hide()

    def open_register_window(self):
        # open register window and hide login; RegisterWindow accepts parent now
        self.register_window = RegisterWindow(parent=self)
        self.register_window.resize(self.width() * 2, self.height() * 2)  # keep similar sizing to original large register
        self.register_window.show()
        self.hide()

    def handle_login(self):
        user = self.unique_code.text().strip()
        pwd = self.password.text().strip()
        self.error_label.setText("")
        if " " in user:
            self.error_label.setText("Unique ID cannot contain spaces.")
            return
        if not user or not pwd:
            self.error_label.setText("Please enter both Unique Code and Password.")
            return
        result = AuthHandler.verify_user_credentials(user, pwd)
        if result == "Login Success":
            self.error_label.setStyleSheet("color:green;")
            self.error_label.setText("Login Successful")
        elif "Error" in result:
            self.error_label.setStyleSheet("color:red;")
            self.error_label.setText(result)
        else:
            self.error_label.setStyleSheet("color:red;")
            self.error_label.setText("Incorrect Unique ID or Password.")

    def close_window(self):
        self.close()


# -------------------- Run App --------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = LoginUI()
    win.show()
    sys.exit(app.exec_())
