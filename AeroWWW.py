from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLineEdit,
    QTabWidget, QMenuBar, QMenu, QFileDialog
)
from PySide6.QtGui import QAction
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineDownloadRequest
from PySide6.QtCore import QUrl
import sys

class BrowserTab(QWidget):
    def __init__(self, parent=None, url="https://www.google.com"):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.load_url)

        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl(url))
        self.browser.urlChanged.connect(self.update_url_bar)
        self.browser.titleChanged.connect(self.update_tab_title)

        # Enable real download handling
        self.browser.page().profile().downloadRequested.connect(self.handle_download)

        self.layout.addWidget(self.url_bar)
        self.layout.addWidget(self.browser)
        self.setLayout(self.layout)

    def load_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "http://" + url
        self.browser.setUrl(QUrl(url))

    def update_url_bar(self, qurl):
        self.url_bar.setText(qurl.toString())

    def update_tab_title(self, title):
        tab_widget = self.parent().parent()
        index = tab_widget.indexOf(self)
        tab_widget.setTabText(index, title[:15])

    def handle_download(self, download: QWebEngineDownloadRequest):
        # Ask user where to save the file
        path, _ = QFileDialog.getSaveFileName(self, "Download File", download.downloadFileName())
        if path:
            download.setPath(path)
            download.accept()

            # Connect signals to track progress and completion
            download.downloadProgress.connect(
                lambda received, total: print(f"Downloading... {received}/{total} bytes")
            )
            download.finished.connect(
                lambda: print(f"Download finished: {path}")
            )
        else:
            download.cancel()

class ZedBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AeroWWW")
        self.resize(1024, 768)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.create_menu()
        self.add_tab("https://www.google.com")

    def create_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")

        new_tab_action = QAction("New Tab", self)
        new_tab_action.setShortcut("Ctrl+T")
        new_tab_action.triggered.connect(lambda: self.add_tab("https://www.google.com"))

        close_tab_action = QAction("Close Tab", self)
        close_tab_action.setShortcut("Ctrl+W")
        close_tab_action.triggered.connect(self.close_current_tab)

        file_menu.addAction(new_tab_action)
        file_menu.addAction(close_tab_action)

    def add_tab(self, url):
        tab = BrowserTab(self.tabs, url)
        self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentWidget(tab)

    def close_current_tab(self):
        if self.tabs.count() > 1:
            self.tabs.removeTab(self.tabs.currentIndex())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = ZedBrowser()
    browser.show()
    sys.exit(app.exec())
