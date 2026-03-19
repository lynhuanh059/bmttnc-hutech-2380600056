import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
# Đảm bảo bạn đã convert file .ui sang .py với tên ecc.py trong thư mục ui
from ui.ecc import Ui_MainWindow 

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # 1. Kết nối các nút bấm (Sửa đúng tên theo file UI bạn gửi)
        self.ui.btnSign.clicked.connect(self.call_api_sign)
        self.ui.btnVerify.clicked.connect(self.call_api_verify)
        
        # Tự động gọi tạo Key khi mở app (vì UI chưa có nút riêng)
        self.call_api_gen_keys()

    def call_api_gen_keys(self):
        url = "http://127.0.0.1:5000/api/ecc/generate_keys"
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print("Keys generated successfully on server.")
            else:
                print(f"Server error (Gen Keys): {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Connection Error (Gen Keys): {e}")

    def call_api_sign(self):
        # Lấy dữ liệu từ ô textEdit (Information)
        message = self.ui.textEdit.toPlainText()
        if not message:
            QMessageBox.warning(self, "Warning", "Please enter information to sign!")
            return

        url = "http://127.0.0.1:5000/api/ecc/sign"
        payload = {"message": message}
        
        try:
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # Hiển thị chữ ký vào ô textEdit_2 (Signature)
                self.ui.textEdit_2.setText(data.get("signature", ""))
                
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle("Success")
                msg.setText("Message signed successfully!")
                msg.exec_()
            else:
                QMessageBox.critical(self, "Error", f"API Error: {response.status_code}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Connection failed: {str(e)}")

    def call_api_verify(self):
        # Lấy dữ liệu từ cả 2 ô để kiểm tra
        message = self.ui.textEdit.toPlainText()
        signature = self.ui.textEdit_2.toPlainText()
        
        if not message or not signature:
            QMessageBox.warning(self, "Warning", "Need both Information and Signature to verify!")
            return

        url = "http://127.0.0.1:5000/api/ecc/verify"
        payload = {
            "message": message,
            "signature": signature
        }
        
        try:
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                msg = QMessageBox(self)
                if data.get("is_verified"):
                    msg.setIcon(QMessageBox.Information)
                    msg.setWindowTitle("Verified")
                    msg.setText("Signed Successfully!")
                else:
                    msg.setIcon(QMessageBox.Critical)
                    msg.setWindowTitle("Failed")
                    msg.setText("Verified Fail!")
                msg.exec_()
            else:
                print(f"API Error: {response.status_code}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Connection failed: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())