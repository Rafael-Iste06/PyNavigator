import sys
import json
from PyQt5.QtCore import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtWidgets import *
from PyQt5.QtWebEngineCore import *
from PyQt5.QtGui import *
import os

BUTTON_HEIGHT = 36

# Fichiers .json
TABS_FILE = "tabs.json"
FAVORITES_FILE = "favorites.json"
HISTORIQUE_FILE = "historique.json"

# Urls
URL_ACCUEIL = os.path.abspath("index.html")
URL_NEW_TAB = "about:blank"

STYLE_GENERAL = """
            QMainWindow {
                background-color: #f0f4f8;
            }
            QTabWidget::pane {
                border: 1px solid #c1c1c1;
                background: #ffffff;
            }
            QTabBar::tab {
                background-color: #d0d5e8;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
                color: #333;
                margin-right: 2px;
                min-width: 100px;
            }
            QTabBar::tab:selected {
                background-color: #a0a5b8;
                color: white;
                font-weight: bold;
                border-bottom: 2px solid #2a49a3;
            }
            QTabBar::tab:selected:hover {
                background-color: #888d9f;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #b0b8d9;
            }
            QToolBar {
                background-color: #ffffff;
                border: none;
                padding-right: 10px;
            }
            QPushButton {
                background-color: #4d79ff;
                color: white;
                border-radius: 8px;
                padding: 5px 15px;
                font-size: 16px;
                border: none;
            }
            QPushButton:hover {
                background-color: #3358cc;
            }
            QPushButton:pressed {
                background-color: #2a49a3;
            }
            QPushButton:focus {
                outline: none;
            }
        """

STYLE_URLBAR = """
            QLineEdit {
                border: 1.5px solid #b3c7ff;
                border-radius: 15px;
                padding: 8px;
                font-size: 14px;
                background-color: #ffffff;
                color: #333;
            }
            QLineEdit:focus {
                border: 1.5px solid #3358cc;
                background-color: #e6f0ff;
            }
        """

STYLE_BTN = """
                    QPushButton {
                        background-color: #b0b8d9;
                        border: 1px solid #3b5998;
                        border-radius: 3px;
                        padding: 2px 6px;
                        font-size: 12px;
                        min-width: 50px;
                        min-height: 24px;
                    }
                    QPushButton:hover {
                            background-color: #8a91b8;
                        }
                """

STYLE_NEW_TAB_BUTTON = """
            QPushButton {
                font-size: 20px;
                text-align: center;
                padding: 0;
                min-width: 40px;
                min-height: 40px;
            }
        """


class URL:
    def __init__(self, url=URL_NEW_TAB):
        self.url = url

    def set_url(self, url):
        self.url = url

    def get_url(self):
        return self.url

    def is_valid(self):
        return self.url.startswith("http://") or self.url.startswith("https://") or self.url.startswith("file:///")

    def is_about_blank(self):
        return self.url == URL_NEW_TAB

    def __str__(self):
        return self.url


class FavoriteManager:
    def __init__(self, file_name=FAVORITES_FILE):
        self.file_name = file_name
        self.favorites = self.load_favorites()

    def load_favorites(self):
        try:
            with open(self.file_name, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Le fichier {self.file_name} est introuvable.")
            return []
        except json.JSONDecodeError:
            print(f"Erreur de décodage JSON dans {self.file_name}.")
            return []

    def save_favorites(self):
        with open(self.file_name, "w") as f:
            json.dump(self.favorites, f)

    def add_favorite(self, name, url):
        new_url = URL(url)
        if not new_url.is_valid():
            QMessageBox.warning(None, "Invalid URL", f"Cannot add the URL {url} as a favorite.")
            return
        self.favorites.append({"name": name, "url": url})
        self.save_favorites()


class NavigationManager:
    def __init__(self, browser_tab, main_window):
        self.browser_tab = browser_tab
        self.main_window = main_window

    def navigate_back(self):
        view = self.browser_tab.get_view()
        if view.history().canGoBack():
            view.history().back()

    def navigate_forward(self):
        view = self.browser_tab.get_view()
        if view.history().canGoForward():
            view.history().forward()

    def refresh_page(self):
        view = self.browser_tab.get_view()
        view.reload()

    def navigate(self):
        url = self.main_window.urlbar.text()
        new_url = URL(url)
        
        if not new_url.is_valid():
            # Show an error message if the URL is invalid
            QMessageBox.warning(self.main_window, "Invalid URL", "The URL is not valid.")
            return

        if new_url.is_about_blank():
            return  # Don't attempt to navigate if it's about:blank
            
        self.main_window.tabs.currentWidget().get_view().setUrl(QUrl(new_url.get_url()))
        self.main_window.tabs.currentWidget().history_manager.add_entry(new_url.get_url())

    def close_tab(self, index):        
        if self.main_window.tabs.count() > 1:
            self.main_window.tabs.removeTab(index)
            self.save_tabs()
        else:
            with open(TABS_FILE, "w") as f:
                json.dump([URL_NEW_TAB], f)
            self.main_window.close()

    def save_tabs(self):
        urls = [self.main_window.tabs.widget(i).url.get_url() for i in range(self.main_window.tabs.count())]
        with open(TABS_FILE, "w") as f:
            json.dump(urls, f)

    def update_url(self, qurl):
        if qurl.toString() != f"file:///{URL_ACCUEIL.replace('\\', '/')}" :
            self.main_window.urlbar.setText(qurl.toString())
        else:
            self.main_window.urlbar.setText(URL_NEW_TAB)
            
    def update_url_from_current_tab(self, index):
        current_tab = self.main_window.tabs.widget(index)
        if isinstance(current_tab, BrowserTab):
            if current_tab.get_view().url().toString() != f"file:///{URL_ACCUEIL.replace('\\', '/')}" :
                self.main_window.urlbar.setText(current_tab.get_view().url().toString())
            else:
                self.main_window.urlbar.setText(URL_NEW_TAB)

class HistoryManager:
    def __init__(self, max_history=10, file_name=HISTORIQUE_FILE):
        self.max_history = max_history
        self.history = self.load_history(file_name)
        self.file_name = file_name

    def load_history(self, file_name):
        try:
            with open(file_name, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_history(self):
        with open(self.file_name, "w") as f:
            json.dump(self.history, f)

    def add_entry(self, url):
        if len(self.history) >= self.max_history:
            self.history.pop(0)
        self.history.append(url)
        self.save_history()

    def remove_history(self):
        self.history = []
        self.save_history()

    def get_history(self):
        return self.history

    def remove_entry(self, url):
        if url in self.history:
            self.history.remove(url)

class BrowserTab(QWidget):
    def __init__(self, parent, url=URL_NEW_TAB):
        super().__init__()
        self.parent = parent
        self.view = QWebEngineView()

        self.view.page().settings().setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        self.view.page().settings().setAttribute(QWebEngineSettings.LocalStorageEnabled, True)

        self.url = URL(url)
        self.view.setUrl(QUrl(self.url.get_url()))
        self.view.titleChanged.connect(self.update_tab_title)

        self.history_manager = HistoryManager()

        self.view.urlChanged.connect(self.add_to_history)
        self.view.urlChanged.connect(self.update_url_bar)

        self.urlbar = QLineEdit()
        self.urlbar.setText(self.url.get_url())
        self.urlbar.returnPressed.connect(self.update_url_from_bar)

        self.urlbar.setStyleSheet(STYLE_URLBAR)

        self.back_button = self.create_button("<-", "Retour", self.navigate_back)
        self.forward_button = self.create_button("->", "Avancer", self.navigate_forward)
        self.refresh_button = self.create_button("🔄", "Rafraîchir", self.refresh_page)
        self.menu_button = self.create_button("☰", "Menu", self.open_menu)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        url_layout = QHBoxLayout()
        url_layout.setContentsMargins(0, 0, 0, 0)
        url_layout.setSpacing(3)
        url_layout.addWidget(self.back_button)
        url_layout.addWidget(self.forward_button)
        url_layout.addWidget(self.refresh_button)
        url_layout.addWidget(self.urlbar)
        url_layout.addWidget(self.menu_button)

        layout.addLayout(url_layout)

        if self.url.get_url() == URL_NEW_TAB:
            self.add_favorites_bar()
            layout.addLayout(self.favorites_layout)

        self.view_layout = QVBoxLayout()
        self.view_layout.setContentsMargins(0, 0, 0, 0)
        self.view_layout.addWidget(self.view)

        layout.addLayout(self.view_layout)
        self.setLayout(layout)

    def create_button(self, text, tooltip, click_handler):
        button = QPushButton(text)
        button.setToolTip(tooltip)
        button.setFixedHeight(BUTTON_HEIGHT)
        button.clicked.connect(click_handler)
        return button

    def update_url_bar(self, qurl):
        url = qurl.toString()
        self.urlbar.setText(url if url != f"file:///{URL_ACCUEIL.replace('\\', '/')}" else URL_NEW_TAB)

    def add_to_history(self, qurl):
        self.history_manager.add_entry(qurl.toString())

    def show_history(self):
        self.history_window = QDialog(self)
        self.history_window.setWindowTitle("Historique")
        
        history_layout = QVBoxLayout()
        list_widget = QListWidget()
        list_widget.setStyleSheet("QListWidget { font-size: 14px; }")
        
        # Ajout de l'historique à la liste
        for url in self.history_manager.get_history():
            item = QListWidgetItem(url)
            list_widget.addItem(item)
        
        list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        list_widget.customContextMenuRequested.connect(self.context_menu)
        
        delete_button = QPushButton("Tout supprimer")
        delete_button.clicked.connect(self.remove_history)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.history_window.close)

        history_layout.addWidget(list_widget)
        history_layout.addWidget(delete_button)
        history_layout.addWidget(close_button)

        self.history_window.setLayout(history_layout)
        self.history_window.exec_()

    def remove_history(self):
        self.history_manager.remove_history()
        self.update_history()

    def update_history(self):
        self.history_window.accept()
        self.show_history()

    def navigate_from_history(self, item):
        # Récupérer l'URL de l'élément sélectionné et naviguer vers elle
        url = item.text()
        self.view.setUrl(QUrl(url))

    def context_menu(self, point):
        # Créer un menu contextuel pour la suppression et l'ouverture
        list_widget = self.sender()
        item = list_widget.itemAt(point)
        
        if item:
            menu = QMenu(self)
            
            # Option "Ouvrir" (au-dessus de "Supprimer")
            open_action = QAction("Ouvrir", self)
            open_action.triggered.connect(lambda: self.navigate_from_history(item))
            menu.addAction(open_action)
            
            # Option "Supprimer"
            delete_action = QAction("Supprimer", self)
            delete_action.triggered.connect(lambda: self.remove_history_item(item))
            menu.addAction(delete_action)
            
            # Affichage du menu
            menu.exec_(list_widget.mapToGlobal(point))

    def remove_history_item(self, item):
        # Supprimer l'élément de la liste et de l'historique
        url = item.text()
        self.history_manager.remove_entry(url)  # Mettre à jour l'historique
        self.update_history()
        self.view.update()  # Rafraîchir la vue pour refléter les modifications

    def open_menu(self):
        menu = QMenu(self)
        action1 = QAction("Historique", self)
        action2 = QAction("Option 2", self)

        action1.triggered.connect(self.show_history)

        menu.addAction(action1)
        menu.addAction(action2)
        
        menu_width = menu.sizeHint().width()
        menu_height = menu.sizeHint().height()

        button_pos = self.menu_button.mapToGlobal(self.menu_button.rect().topRight())
        offset = QPoint(-menu_width, 0)
        menu_pos = button_pos + offset + QPoint(0, BUTTON_HEIGHT + 5)
        
        menu.exec_(menu_pos)

    def add_favorites_bar(self):
        self.favorites_bar = QWidget()
        self.favorites_layout = QHBoxLayout()
        self.favorites_layout.setContentsMargins(0, 0, 5, 5)
        self.favorites_layout.setSpacing(1)
        self.favorites_layout.setAlignment(Qt.AlignLeft)

        for fav in self.parent.favorite_manager.favorites:
            btn = QPushButton(fav["name"])
            btn.setStyleSheet(STYLE_BTN)
            btn.setFixedSize(100, 30)
            btn.clicked.connect(lambda _, url=fav["url"]: self.parent.navigate_to_favorite(url))
            self.favorites_layout.addWidget(btn)

    def remove_favorites_bar(self):
        self.favorites_bar.deleteLater()

    def update_tab_title(self, title):
        index = self.parent.tabs.indexOf(self)
        if index != -1:
            self.parent.tabs.setTabText(index, title)
            self.parent.tabs.setTabToolTip(index, title)

    def get_view(self):
        return self.view

    def url_changed(self, qurl):
        if qurl.toString() == URL_NEW_TAB:
            self.parent.set_about_blank_content(self)
        else:
            self.url.set_url(qurl.toString())

    def update_url_from_bar(self):
        new_url = self.urlbar.text().strip()
        if new_url.startswith("mailto:"):
            QDesktopServices.openUrl(QUrl(new_url))
        elif new_url.startswith("tel:"):
            QDesktopServices.openUrl(QUrl(new_url))
        elif new_url.startswith("file:"):
            QDesktopServices.openUrl(QUrl(new_url))
        elif new_url=="about:blank":
            self.parent.set_about_blank_content(self)
        elif new_url.startswith("http://") or new_url.startswith("https://"):
            self.view.setUrl(QUrl(new_url))
        else:
            search_url = f"https://www.google.com/search?q={new_url}"
            self.view.setUrl(QUrl(search_url))
            self.urlbar.setText(search_url)
    
    def navigate_back(self):
        if self.view.history().canGoBack():
            self.view.history().back()

    def navigate_forward(self):
        if self.view.history().canGoForward():
            self.view.history().forward()

    def refresh_page(self):
        self.view.reload()

class InterfaceManager:
    def __init__(self, parent):
        self.parent = parent

    def init_ui(self):
        BUTTON_HEIGHT = 36
        
        self.parent.setStyleSheet(STYLE_GENERAL)

        self.parent.tabs = QTabWidget()
        self.parent.tabs.setTabsClosable(True)
        self.parent.tabs.tabCloseRequested.connect(lambda index: self.parent.navigation_manager.close_tab(index))
        self.parent.tabs.setTabPosition(QTabWidget.North)

        self.parent.setCentralWidget(self.parent.tabs)

        self.parent.tabs.currentChanged.connect(self.parent.navigation_manager.update_url_from_current_tab)

        self.add_new_tab_button()

        self.load_tabs()

    def add_new_tab_button(self):
        self.parent.new_tab_button = QPushButton("+")
        self.parent.new_tab_button.setToolTip("Nouvel Onglet")
        self.parent.new_tab_button.setFixedSize(40, 40)
        
        self.parent.new_tab_button.setStyleSheet(STYLE_NEW_TAB_BUTTON)
        
        self.parent.new_tab_button.clicked.connect(lambda: self.parent.add_new_tab(URL_NEW_TAB))
        
        self.parent.tabs.setTabPosition(QTabWidget.North)
        self.parent.tabs.setCornerWidget(self.parent.new_tab_button, Qt.TopRightCorner)

    def load_tabs(self):
        self.parent.load_tabs()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyWeb")
        self.setGeometry(100, 100, 1024, 768)

        self.favorite_manager = FavoriteManager()
        self.navigation_manager = NavigationManager(self, self)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(lambda index: self.navigation_manager.close_tab(index))
        
        self.setCentralWidget(self.tabs)

        self.urlbar = QLineEdit()
        self.urlbar.returnPressed.connect(self.navigation_manager.navigate)

        self.interface_manager = InterfaceManager(self)
        self.interface_manager.init_ui()

    def add_new_tab(self, url=URL_NEW_TAB):
        new_tab = BrowserTab(self, url)
        index = self.tabs.addTab(new_tab, "New tab")
        self.tabs.setCurrentIndex(index)

        if url == URL_NEW_TAB:
            self.set_about_blank_content(new_tab)

        new_tab.get_view().urlChanged.connect(new_tab.url_changed)
        new_tab.get_view().urlChanged.connect(self.navigation_manager.update_url)

    def set_about_blank_content(self, tab):
        import os
        html_path = URL_ACCUEIL
        tab.get_view().setUrl(QUrl.fromLocalFile(html_path))
        self.urlbar.setText(URL_NEW_TAB)

    def closeEvent(self, event):
        self.navigation_manager.save_tabs()
        event.accept()

    def load_tabs(self):
        try:
            with open(TABS_FILE, "r") as f:
                urls = json.load(f)
                for url in urls:
                    self.add_new_tab(url)
        except (FileNotFoundError, json.JSONDecodeError):
            self.add_new_tab(URL_NEW_TAB)
    
    def navigate_to_favorite(self, url):
        self.urlbar.setText(url)
        self.navigation_manager.navigate()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
