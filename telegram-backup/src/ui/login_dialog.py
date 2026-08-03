"""
Login Dialog untuk autentikasi Telegram.
Support: Phone Number, OTP, dan 2FA (Cloud Password)
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QStackedWidget, QMessageBox, QApplication,
    QFormLayout, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class LoginDialog(QDialog):
    """Dialog login Telegram dengan step-by-step wizard."""
    
    login_success = pyqtSignal(str)  # session_file
    login_error = pyqtSignal(str)    # error_message
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login Telegram")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setMinimumHeight(300)
        
        self.session_file = None
        self.phone_number = ""
        self.api_id = ""
        self.api_hash = ""
        
        self.init_ui()
        
    def init_ui(self):
        """Inisialisasi UI login wizard."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_label = QLabel("🔐 Login Telegram")
        header_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        # Stacked widget untuk multi-step
        self.stack = QStackedWidget()
        
        # Step 1: API Credentials
        self.step_api_widget = self.create_api_step()
        self.stack.addWidget(self.step_api_widget)
        
        # Step 2: Phone Number
        self.step_phone_widget = self.create_phone_step()
        self.stack.addWidget(self.step_phone_widget)
        
        # Step 3: OTP
        self.step_otp_widget = self.create_otp_step()
        self.stack.addWidget(self.step_otp_widget)
        
        # Step 4: 2FA Password
        self.step_2fa_widget = self.create_2fa_step()
        self.stack.addWidget(self.step_2fa_widget)
        
        # Step 5: Loading
        self.step_loading_widget = self.create_loading_step()
        self.stack.addWidget(self.step_loading_widget)
        
        layout.addWidget(self.stack)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(self.status_label)
        
        self.stack.setCurrentIndex(0)
        
    def create_api_step(self):
        """Step 1: Input API ID dan API Hash."""
        widget = QFrame()
        layout = QFormLayout(widget)
        layout.setSpacing(15)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        
        # API ID
        self.api_id_input = QLineEdit()
        self.api_id_input.setPlaceholderText("Masukkan API ID dari my.telegram.org")
        self.api_id_input.setMinimumHeight(40)
        layout.addRow("API ID:", self.api_id_input)
        
        # API Hash
        self.api_hash_input = QLineEdit()
        self.api_hash_input.setPlaceholderText("Masukkan API Hash dari my.telegram.org")
        self.api_hash_input.setMinimumHeight(40)
        layout.addRow("API Hash:", self.api_hash_input)
        
        # Info label
        info_label = QLabel(
            "💡 Dapatkan API ID dan Hash dari:\n"
            "<a href='https://my.telegram.org/apps' style='color: #5dade2;'>my.telegram.org/apps</a>"
        )
        info_label.setWordWrap(True)
        info_label.setTextFormat(Qt.TextFormat.RichText)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addRow("", info_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_api_next = QPushButton("Lanjut ➜")
        self.btn_api_next.setMinimumHeight(40)
        self.btn_api_next.setMinimumWidth(120)
        self.btn_api_next.clicked.connect(self.on_api_next)
        btn_layout.addWidget(self.btn_api_next)
        
        layout.addRow("", btn_layout)
        
        return widget
        
    def create_phone_step(self):
        """Step 2: Input Nomor HP."""
        widget = QFrame()
        layout = QFormLayout(widget)
        layout.setSpacing(15)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        
        # Phone input
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+62 812 3456 7890")
        self.phone_input.setMinimumHeight(40)
        layout.addRow("Nomor HP:", self.phone_input)
        
        # Info label
        info_label = QLabel(
            "📱 Masukkan nomor HP Anda dengan kode negara.\n"
            "Contoh: +62 untuk Indonesia"
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #888; font-size: 12px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addRow("", info_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_phone_back = QPushButton("◀ Kembali")
        self.btn_phone_back.setMinimumHeight(40)
        self.btn_phone_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn_layout.addWidget(self.btn_phone_back)
        
        btn_layout.addStretch()
        
        self.btn_phone_next = QPushButton("Lanjut ➜")
        self.btn_phone_next.setMinimumHeight(40)
        self.btn_phone_next.setMinimumWidth(120)
        self.btn_phone_next.clicked.connect(self.on_phone_next)
        btn_layout.addWidget(self.btn_phone_next)
        
        layout.addRow("", btn_layout)
        
        return widget
        
    def create_otp_step(self):
        """Step 3: Input OTP."""
        widget = QFrame()
        layout = QFormLayout(widget)
        layout.setSpacing(15)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        
        # OTP input
        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("Masukkan kode OTP")
        self.otp_input.setMinimumHeight(40)
        self.otp_input.setMaxLength(6)
        layout.addRow("Kode OTP:", self.otp_input)
        
        # Info label
        self.otp_info_label = QLabel(
            "📨 Kode OTP telah dikirim ke aplikasi Telegram Anda."
        )
        self.otp_info_label.setWordWrap(True)
        self.otp_info_label.setStyleSheet("color: #888; font-size: 12px;")
        self.otp_info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addRow("", self.otp_info_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_otp_back = QPushButton("◀ Kembali")
        self.btn_otp_back.setMinimumHeight(40)
        self.btn_otp_back.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        btn_layout.addWidget(self.btn_otp_back)
        
        btn_layout.addStretch()
        
        self.btn_otp_submit = QPushButton("Verifikasi ✓")
        self.btn_otp_submit.setMinimumHeight(40)
        self.btn_otp_submit.setMinimumWidth(120)
        self.btn_otp_submit.clicked.connect(self.on_otp_submit)
        btn_layout.addWidget(self.btn_otp_submit)
        
        layout.addRow("", btn_layout)
        
        return widget
        
    def create_2fa_step(self):
        """Step 4: Input 2FA Password."""
        widget = QFrame()
        layout = QFormLayout(widget)
        layout.setSpacing(15)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Masukkan Cloud Password")
        self.password_input.setMinimumHeight(40)
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("2FA Password:", self.password_input)
        
        # Info label
        info_label = QLabel(
            "🔒 Akun Anda dilindungi dengan Two-Factor Authentication.\n"
            "Masukkan password cloud Anda."
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #888; font-size: 12px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addRow("", info_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_2fa_back = QPushButton("◀ Kembali")
        self.btn_2fa_back.setMinimumHeight(40)
        self.btn_2fa_back.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        btn_layout.addWidget(self.btn_2fa_back)
        
        btn_layout.addStretch()
        
        self.btn_2fa_submit = QPushButton("Login ✓")
        self.btn_2fa_submit.setMinimumHeight(40)
        self.btn_2fa_submit.setMinimumWidth(120)
        self.btn_2fa_submit.clicked.connect(self.on_2fa_submit)
        btn_layout.addWidget(self.btn_2fa_submit)
        
        layout.addRow("", btn_layout)
        
        return widget
        
    def create_loading_step(self):
        """Step 5: Loading indicator."""
        widget = QFrame()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Loading label
        loading_label = QLabel("⏳ Mohon tunggu...")
        loading_label.setFont(QFont("Segoe UI", 14))
        loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(loading_label)
        
        # Subtitle
        self.loading_subtitle = QLabel("Menghubungkan ke Telegram...")
        self.loading_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loading_subtitle.setStyleSheet("color: #888;")
        layout.addWidget(self.loading_subtitle)
        
        return widget
        
    def set_api_credentials(self, api_id: str, api_hash: str):
        """Set API credentials dari config."""
        self.api_id = api_id
        self.api_hash = api_hash
        if api_id and api_hash:
            self.api_id_input.setText(api_id)
            self.api_hash_input.setText(api_hash)
            
    def on_api_next(self):
        """Handle klik tombol Next di step API."""
        api_id = self.api_id_input.text().strip()
        api_hash = self.api_hash_input.text().strip()
        
        if not api_id or not api_hash:
            QMessageBox.warning(
                self, 
                "Error", 
                "API ID dan API Hash harus diisi!"
            )
            return
            
        self.api_id = api_id
        self.api_hash = api_hash
        self.stack.setCurrentIndex(1)
        
    def on_phone_next(self):
        """Handle klik tombol Next di step Phone."""
        phone = self.phone_input.text().strip()
        
        if not phone:
            QMessageBox.warning(
                self, 
                "Error", 
                "Nomor HP harus diisi!"
            )
            return
            
        self.phone_number = phone
        self.stack.setCurrentIndex(4)  # Loading
        self.loading_subtitle.setText(f"Mengirim kode OTP ke {phone}...")
        
        # Emit signal untuk memulai proses login
        self.login_started.emit()
        
    def on_otp_submit(self):
        """Handle submit OTP."""
        otp = self.otp_input.text().strip()
        
        if not otp:
            QMessageBox.warning(
                self, 
                "Error", 
                "Kode OTP harus diisi!"
            )
            return
            
        self.stack.setCurrentIndex(4)  # Loading
        self.loading_subtitle.setText("Memverifikasi kode OTP...")
        
        # Emit signal untuk verifikasi OTP
        self.otp_submitted.emit(otp)
        
    def on_2fa_submit(self):
        """Handle submit 2FA password."""
        password = self.password_input.text()
        
        if not password:
            QMessageBox.warning(
                self, 
                "Error", 
                "Password 2FA harus diisi!"
            )
            return
            
        self.stack.setCurrentIndex(4)  # Loading
        self.loading_subtitle.setText("Memverifikasi password...")
        
        # Emit signal untuk verifikasi 2FA
        self.password_submitted.emit(password)
        
    def show_error(self, message: str):
        """Tampilkan error dan kembali ke step yang sesuai."""
        QMessageBox.critical(self, "Error", message)
        # Kembali ke step sebelumnya (akan di-handle oleh caller)
        
    def show_2fa_required(self):
        """Tampilkan step 2FA."""
        self.stack.setCurrentIndex(3)
        self.password_input.setFocus()
        
    def show_otp_sent(self):
        """OTP berhasil dikirim."""
        self.stack.setCurrentIndex(2)
        self.otp_input.setFocus()
        self.otp_info_label.setText("📨 Kode OTP telah dikirim ke aplikasi Telegram Anda.")
        
    def login_success_callback(self, session_file: str):
        """Callback saat login berhasil."""
        self.session_file = session_file
        self.accept()
        self.login_success.emit(session_file)
        
    # Signals untuk komunikasi dengan Telegram client
    login_started = pyqtSignal()
    otp_submitted = pyqtSignal(str)
    password_submitted = pyqtSignal(str)
