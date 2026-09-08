import sys

from PyQt5.QtCore import (
    QUrl,
    Qt,
    QObject,
    QEvent
)

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox
)

from PyQt5.QtWebEngineWidgets import (
    QWebEngineView,
    QWebEnginePage,
    QWebEngineSettings
)


# ============================================================
# CONFIGURATION
# ============================================================

EXAM_URL = "https://exam-examplat.vercel.app/login"

ALLOWED_HOST = "exam-examplat.vercel.app"


# ============================================================
# CUSTOM WEB PAGE
# ============================================================

class ExamWebPage(QWebEnginePage):

    def __init__(self, parent=None):

        super().__init__(parent)

        # ----------------------------------------------------
        # CAMERA / MICROPHONE PERMISSION REQUEST
        # ----------------------------------------------------

        self.featurePermissionRequested.connect(
            self.handle_permission_request
        )

        # ----------------------------------------------------
        # WEBSITE FULLSCREEN REQUEST
        # ----------------------------------------------------

        self.fullScreenRequested.connect(
            self.handle_fullscreen_request
        )

    # ========================================================
    # NAVIGATION CONTROL
    # ========================================================

    def acceptNavigationRequest(
        self,
        url,
        navigation_type,
        is_main_frame
    ):

        host = url.host().lower()

        # Allow ONLY your exam website
        if host == ALLOWED_HOST:

            print(
                "Allowed navigation:",
                url.toString()
            )

            return True

        # Block everything else
        print(
            "BLOCKED EXTERNAL NAVIGATION:",
            url.toString()
        )

        return False

    # ========================================================
    # BLOCK NEW WINDOWS / TABS
    # ========================================================

    def createWindow(self, window_type):

        print(
            "BLOCKED NEW WINDOW / TAB"
        )

        return None

    # ========================================================
    # CAMERA / MICROPHONE PERMISSION
    # ========================================================

    def handle_permission_request(
        self,
        origin,
        feature
    ):

        host = origin.host().lower()

        print("\n================================")
        print("PERMISSION REQUEST")
        print("Origin:", origin.toString())
        print("Feature:", feature)
        print("================================")

        # ----------------------------------------------------
        # ONLY YOUR EXAM WEBSITE
        # ----------------------------------------------------

        if host != ALLOWED_HOST:

            print(
                "Permission DENIED - wrong website"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionDeniedByUser
            )

            return

        # ====================================================
        # CAMERA
        # ====================================================

        if feature == QWebEnginePage.MediaVideoCapture:

            print(
                "CAMERA permission requested"
            )

            answer = QMessageBox.question(
                self.view(),
                "Camera Permission",
                (
                    "The exam website wants to access "
                    "your camera.\n\n"
                    "Camera access is required for "
                    "this examination.\n\n"
                    "Do you want to allow camera access?"
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if answer == QMessageBox.Yes:

                print(
                    "CAMERA → ALLOWED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionGrantedByUser
                )

            else:

                print(
                    "CAMERA → DENIED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionDeniedByUser
                )

            return

        # ====================================================
        # MICROPHONE
        # ====================================================

        if feature == QWebEnginePage.MediaAudioCapture:

            print(
                "MICROPHONE permission requested"
            )

            answer = QMessageBox.question(
                self.view(),
                "Microphone Permission",
                (
                    "The exam website wants to access "
                    "your microphone.\n\n"
                    "Microphone access is required for "
                    "this examination.\n\n"
                    "Do you want to allow microphone access?"
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if answer == QMessageBox.Yes:

                print(
                    "MICROPHONE → ALLOWED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionGrantedByUser
                )

            else:

                print(
                    "MICROPHONE → DENIED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionDeniedByUser
                )

            return

        # ====================================================
        # CAMERA + MICROPHONE
        # ====================================================

        if feature == QWebEnginePage.MediaAudioVideoCapture:

            print(
                "CAMERA + MICROPHONE permission requested"
            )

            answer = QMessageBox.question(
                self.view(),
                "Camera & Microphone Permission",
                (
                    "The exam website wants access to:\n\n"
                    "📷 Camera\n"
                    "🎤 Microphone\n\n"
                    "Both are required for this examination.\n\n"
                    "Do you want to allow both?"
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if answer == QMessageBox.Yes:

                print(
                    "CAMERA + MICROPHONE → ALLOWED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionGrantedByUser
                )

            else:

                print(
                    "CAMERA + MICROPHONE → DENIED"
                )

                self.setFeaturePermission(
                    origin,
                    feature,
                    QWebEnginePage.PermissionDeniedByUser
                )

            return

        # ====================================================
        # UNKNOWN PERMISSION
        # ====================================================

        print(
            "Unknown permission → DENIED"
        )

        self.setFeaturePermission(
            origin,
            feature,
            QWebEnginePage.PermissionDeniedByUser
        )

    # ========================================================
    # WEBSITE FULLSCREEN REQUEST
    # ========================================================

    def handle_fullscreen_request(
        self,
        request
    ):

        origin = request.origin()

        host = origin.host().lower()

        print("\n================================")
        print("FULLSCREEN REQUEST")
        print("Origin:", origin.toString())
        print("Entering:", request.toggleOn())
        print("================================")

        # ----------------------------------------------------
        # ONLY EXAM WEBSITE CAN ENTER FULLSCREEN
        # ----------------------------------------------------

        if host != ALLOWED_HOST:

            print(
                "Fullscreen DENIED - wrong website"
            )

            request.reject()

            return

        # ====================================================
        # ENTER FULLSCREEN
        # ====================================================

        if request.toggleOn():

            print(
                "Website requested fullscreen."
            )

            # ------------------------------------------------
            # ACCEPT WEBSITE FULLSCREEN REQUEST
            # ------------------------------------------------

            request.accept()

            # ------------------------------------------------
            # IMPORTANT:
            #
            # Qt documentation says accepting the web
            # fullscreen request makes the element fill
            # the viewport, but the APPLICATION itself
            # must put the window into fullscreen.
            # ------------------------------------------------

            window = self.view().window()

            window.showFullScreen()

            window.raise_()

            window.activateWindow()

            self.view().setFocus()

            print(
                "EXAM WINDOW → FULLSCREEN"
            )

        # ====================================================
        # EXIT WEBSITE FULLSCREEN
        # ====================================================

        else:

            print(
                "Website requested exit fullscreen."
            )

            request.accept()

            # We intentionally do NOT automatically
            # force fullscreen again here.

            window = self.view().window()

            window.showMaximized()

            window.raise_()

            window.activateWindow()

            print(
                "EXAM WINDOW → MAXIMIZED"
            )


# ============================================================
# KEYBOARD SECURITY FILTER
# ============================================================

class ExamEventFilter(QObject):

    def __init__(
        self,
        browser_window
    ):

        super().__init__()

        self.browser_window = browser_window

    def eventFilter(
        self,
        obj,
        event
    ):

        if event.type() == QEvent.KeyPress:

            key = event.key()

            modifiers = event.modifiers()

            # =================================================
            # SHIFT + ESC
            # EXIT EXAM BROWSER
            # =================================================

            if (
                key == Qt.Key_Escape
                and modifiers & Qt.ShiftModifier
            ):

                print(
                    "SHIFT + ESC → EXIT"
                )

                self.browser_window.exit_exam()

                return True

            # =================================================
            # NORMAL ESCAPE
            # =================================================

            if key == Qt.Key_Escape:

                return True

            # =================================================
            # F11
            # =================================================

            if key == Qt.Key_F11:

                return True

            # =================================================
            # F12
            # =================================================

            if key == Qt.Key_F12:

                return True

            # =================================================
            # CTRL + L
            # =================================================

            if (
                key == Qt.Key_L
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + T
            # =================================================

            if (
                key == Qt.Key_T
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + N
            # =================================================

            if (
                key == Qt.Key_N
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + W
            # =================================================

            if (
                key == Qt.Key_W
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + SHIFT + I
            # =================================================

            if (
                key == Qt.Key_I
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # =================================================
            # CTRL + SHIFT + J
            # =================================================

            if (
                key == Qt.Key_J
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # =================================================
            # CTRL + SHIFT + C
            # =================================================

            if (
                key == Qt.Key_C
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # =================================================
            # CTRL + U
            # =================================================

            if (
                key == Qt.Key_U
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + P
            # =================================================

            if (
                key == Qt.Key_P
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + S
            # =================================================

            if (
                key == Qt.Key_S
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + TAB
            # =================================================

            if (
                key == Qt.Key_Tab
                and modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # ALT + LEFT
            # =================================================

            if (
                key == Qt.Key_Left
                and modifiers & Qt.AltModifier
            ):

                return True

            # =================================================
            # ALT + RIGHT
            # =================================================

            if (
                key == Qt.Key_Right
                and modifiers & Qt.AltModifier
            ):

                return True

        return super().eventFilter(
            obj,
            event
        )


# ============================================================
# EXAM BROWSER
# ============================================================

class ExamBrowser(QMainWindow):

    def __init__(self):

        super().__init__()

        # ====================================================
        # WINDOW SETTINGS
        # ====================================================

        self.setWindowTitle(
            "Exam Browser"
        )

        self.setWindowFlags(
            Qt.Window
            | Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
        )

        # ====================================================
        # CREATE WEB VIEW
        # ====================================================

        self.browser = QWebEngineView()

        # ====================================================
        # CREATE CUSTOM PAGE
        # ====================================================

        self.page = ExamWebPage(
            self.browser
        )

        self.browser.setPage(
            self.page
        )

        # ====================================================
        # ENABLE WEBSITE FULLSCREEN SUPPORT
        # ====================================================

        self.browser.settings().setAttribute(
            QWebEngineSettings.FullScreenSupportEnabled,
            True
        )

        # ====================================================
        # JAVASCRIPT
        # ====================================================

        self.browser.settings().setAttribute(
            QWebEngineSettings.JavascriptEnabled,
            True
        )

        # ====================================================
        # DISABLE RIGHT CLICK
        # ====================================================

        self.browser.setContextMenuPolicy(
            Qt.NoContextMenu
        )

        # ====================================================
        # REMOVE MARGINS
        # ====================================================

        self.browser.setContentsMargins(
            0,
            0,
            0,
            0
        )

        # ====================================================
        # MAKE WEBPAGE THE ENTIRE WINDOW
        # ====================================================

        self.setCentralWidget(
            self.browser
        )

        # ====================================================
        # LOAD EXAM WEBSITE
        # ====================================================

        self.browser.setUrl(
            QUrl(EXAM_URL)
        )

        # ====================================================
        # KEYBOARD FILTER
        # ====================================================

        self.event_filter = ExamEventFilter(
            self
        )

        QApplication.instance().installEventFilter(
            self.event_filter
        )

        # ====================================================
        # PAGE LOADED
        # ====================================================

        self.browser.loadFinished.connect(
            self.page_loaded
        )

        # ====================================================
        # DISABLE DRAG/DROP
        # ====================================================

        self.setAcceptDrops(
            False
        )

        # ====================================================
        # IMPORTANT
        #
        # DO NOT START FULLSCREEN.
        #
        # The student must first:
        #
        # 1. Login
        # 2. Enable camera
        # 3. Enable microphone
        # 4. Capture verification photo
        # 5. Accept terms
        # 6. Click Start Exam
        #
        # ONLY THEN does the website request fullscreen.
        # ====================================================

        self.showMaximized()

        self.raise_()

        self.activateWindow()

        self.browser.setFocus()

    # ========================================================
    # PAGE LOADED
    # ========================================================

    def page_loaded(
        self,
        success
    ):

        if success:

            print(
                "Exam website loaded successfully."
            )

            self.browser.setFocus()

        else:

            print(
                "Failed to load exam website."
            )

    # ========================================================
    # EXIT EXAM
    # ========================================================

    def exit_exam(self):

        print(
            "Exiting exam browser..."
        )

        QApplication.quit()

    # ========================================================
    # BLOCK NORMAL CLOSE
    # ========================================================

    def closeEvent(
        self,
        event
    ):

        event.ignore()

    # ========================================================
    # BLOCK DRAGGING
    # ========================================================

    def dragEnterEvent(
        self,
        event
    ):

        event.ignore()

    def dropEvent(
        self,
        event
    ):

        event.ignore()


# ============================================================
# MAIN
# ============================================================

def main():

    app = QApplication(
        sys.argv
    )

    app.setApplicationName(
        "Exam Browser"
    )

    window = ExamBrowser()

    sys.exit(
        app.exec_()
    )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    main()