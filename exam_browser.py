import sys
import ctypes

from PyQt5.QtCore import (
    QUrl,
    Qt,
    QObject,
    QEvent,
    QTimer
)

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow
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
# WINDOWS API
# ============================================================

# These functions make fullscreen reliable on Windows.
# Qt's showFullScreen() can report True while Windows still
# keeps the actual window at its previous small geometry.

user32 = ctypes.windll.user32

SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020
SWP_SHOWWINDOW = 0x0040

GWL_STYLE = -16

WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
WS_MINIMIZE = 0x20000000
WS_MAXIMIZE = 0x01000000
WS_SYSMENU = 0x00080000


def force_windows_fullscreen(window):
    """
    Force the native Windows window to occupy the complete
    monitor.

    This is intentionally used in addition to Qt's
    showFullScreen() because Windows can sometimes retain
    the previous small geometry.
    """

    try:

        hwnd = int(window.winId())

        # ----------------------------------------------------
        # Get monitor dimensions
        # ----------------------------------------------------

        screen = QApplication.primaryScreen()

        if screen is None:
            return

        geometry = screen.geometry()

        x = geometry.x()
        y = geometry.y()

        width = geometry.width()
        height = geometry.height()

        print(
            "FORCING WINDOWS FULLSCREEN:",
            x,
            y,
            width,
            height
        )

        # ----------------------------------------------------
        # Remove normal window decorations
        # ----------------------------------------------------

        style = user32.GetWindowLongW(
            hwnd,
            GWL_STYLE
        )

        style &= ~WS_CAPTION
        style &= ~WS_THICKFRAME
        style &= ~WS_MINIMIZE
        style &= ~WS_MAXIMIZE
        style &= ~WS_SYSMENU

        user32.SetWindowLongW(
            hwnd,
            GWL_STYLE,
            style
        )

        # ----------------------------------------------------
        # Force exact monitor geometry
        # ----------------------------------------------------

        user32.SetWindowPos(
            hwnd,
            0,
            x,
            y,
            width,
            height,
            SWP_NOZORDER
            |
            SWP_NOACTIVATE
            |
            SWP_FRAMECHANGED
            |
            SWP_SHOWWINDOW
        )

        # ----------------------------------------------------
        # Tell Qt that it is fullscreen too
        # ----------------------------------------------------

        window.setWindowState(
            window.windowState()
            |
            Qt.WindowFullScreen
        )

        window.show()

        # ----------------------------------------------------
        # Force geometry again through Qt
        # ----------------------------------------------------

        window.setGeometry(
            geometry
        )

        window.raise_()
        window.activateWindow()

        print(
            "WINDOW SIZE AFTER FORCE:",
            window.width(),
            "x",
            window.height()
        )

    except Exception as e:

        print(
            "Windows fullscreen error:",
            e
        )


def restore_windows_maximized(window):
    """
    Restore the application to a normal maximized kiosk
    window after fullscreen is exited.
    """

    try:

        hwnd = int(window.winId())

        # ----------------------------------------------------
        # Remove Qt fullscreen state
        # ----------------------------------------------------

        window.setWindowState(
            window.windowState()
            &
            ~Qt.WindowFullScreen
        )

        # ----------------------------------------------------
        # Restore normal Windows style
        # ----------------------------------------------------

        style = user32.GetWindowLongW(
            hwnd,
            GWL_STYLE
        )

        style |= WS_CAPTION
        style |= WS_THICKFRAME
        style |= WS_MINIMIZE
        style |= WS_MAXIMIZE
        style |= WS_SYSMENU

        user32.SetWindowLongW(
            hwnd,
            GWL_STYLE,
            style
        )

        # ----------------------------------------------------
        # Restore frameless kiosk style through Qt
        # ----------------------------------------------------

        window.setWindowFlags(
            Qt.Window |
            Qt.FramelessWindowHint
        )

        window.showMaximized()

        window.raise_()
        window.activateWindow()

        print(
            "WINDOW RESTORED TO MAXIMIZED:",
            window.width(),
            "x",
            window.height()
        )

    except Exception as e:

        print(
            "Restore window error:",
            e
        )


# ============================================================
# CUSTOM WEB PAGE
# ============================================================

class ExamWebPage(QWebEnginePage):

    def __init__(self, parent=None):

        super().__init__(parent)

        # ----------------------------------------------------
        # Camera / microphone permissions
        # ----------------------------------------------------

        self.featurePermissionRequested.connect(
            self.handle_permission_request
        )

        # ----------------------------------------------------
        # Website fullscreen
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

        # ----------------------------------------------------
        # Allow exam website
        # ----------------------------------------------------

        if host == ALLOWED_HOST:

            return True

        # ----------------------------------------------------
        # Block everything else
        # ----------------------------------------------------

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
    # CAMERA / MICROPHONE
    # ========================================================

    def handle_permission_request(
        self,
        origin,
        feature
    ):

        host = origin.host().lower()

        print(
            "Permission requested:",
            origin.toString(),
            "/",
            feature
        )

        # ----------------------------------------------------
        # Only exam website can access devices
        # ----------------------------------------------------

        if host != ALLOWED_HOST:

            print(
                "Permission DENIED:",
                host
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionDeniedByUser
            )

            return

        # ----------------------------------------------------
        # CAMERA
        # ----------------------------------------------------

        if feature == QWebEnginePage.MediaVideoCapture:

            print(
                "CAMERA permission granted"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        # ----------------------------------------------------
        # MICROPHONE
        # ----------------------------------------------------

        elif feature == QWebEnginePage.MediaAudioCapture:

            print(
                "MICROPHONE permission granted"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        # ----------------------------------------------------
        # CAMERA + MICROPHONE
        # ----------------------------------------------------

        elif feature == QWebEnginePage.MediaAudioVideoCapture:

            print(
                "CAMERA + MICROPHONE permission granted"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        # ----------------------------------------------------
        # Unknown permission
        # ----------------------------------------------------

        else:

            print(
                "Unknown permission denied:",
                feature
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionDeniedByUser
            )

    # ========================================================
    # FULLSCREEN REQUEST
    # ========================================================

    def handle_fullscreen_request(
        self,
        request
    ):

        print(
            "=========================================="
        )

        print(
            "WEBSITE FULLSCREEN REQUEST"
        )

        origin = request.origin()

        host = origin.host().lower()

        # ----------------------------------------------------
        # Security check
        # ----------------------------------------------------

        if host != ALLOWED_HOST:

            print(
                "Fullscreen DENIED:",
                host
            )

            request.reject()

            return

        window = self.view().window()

        # ====================================================
        # ENTER FULLSCREEN
        # ====================================================

        if request.toggleOn():

            print(
                "ENTERING WEBSITE FULLSCREEN..."
            )

            # ------------------------------------------------
            # FIRST accept the browser fullscreen request
            # ------------------------------------------------

            request.accept()

            # ------------------------------------------------
            # Force Qt fullscreen
            # ------------------------------------------------

            window.setWindowState(
                window.windowState()
                |
                Qt.WindowFullScreen
            )

            # ------------------------------------------------
            # Tell Qt to show it
            # ------------------------------------------------

            window.showFullScreen()

            # ------------------------------------------------
            # Force Windows native geometry
            #
            # We do this AFTER showFullScreen().
            # ------------------------------------------------

            QTimer.singleShot(
                50,
                lambda: force_windows_fullscreen(
                    window
                )
            )

            # ------------------------------------------------
            # Do it once more after Windows has processed the
            # first state change.
            # ------------------------------------------------

            QTimer.singleShot(
                250,
                lambda: force_windows_fullscreen(
                    window
                )
            )

            # ------------------------------------------------
            # Focus browser
            # ------------------------------------------------

            QTimer.singleShot(
                300,
                lambda: self.view().setFocus()
            )

            print(
                "Qt FULLSCREEN STATE:",
                window.isFullScreen()
            )

        # ====================================================
        # EXIT FULLSCREEN
        # ====================================================

        else:

            print(
                "WEBSITE REQUESTED FULLSCREEN EXIT"
            )

            request.accept()

            # ------------------------------------------------
            # Restore maximized kiosk browser
            # ------------------------------------------------

            QTimer.singleShot(
                50,
                lambda: restore_windows_maximized(
                    window
                )
            )

            QTimer.singleShot(
                300,
                lambda: self.view().setFocus()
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

        # ----------------------------------------------------
        # Only process keyboard presses
        # ----------------------------------------------------

        if event.type() == QEvent.KeyPress:

            key = event.key()

            modifiers = event.modifiers()

            # =================================================
            # SHIFT + ESC
            # EXIT EXAM
            # =================================================

            if (
                key == Qt.Key_Escape
                and
                modifiers & Qt.ShiftModifier
            ):

                print(
                    "SHIFT + ESC -> EXIT EXAM"
                )

                self.browser_window.exit_exam()

                return True

            # =================================================
            # ESC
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
            # ADDRESS BAR
            # =================================================

            if (
                key == Qt.Key_L
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + T
            # NEW TAB
            # =================================================

            if (
                key == Qt.Key_T
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + N
            # NEW WINDOW
            # =================================================

            if (
                key == Qt.Key_N
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + W
            # CLOSE
            # =================================================

            if (
                key == Qt.Key_W
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + SHIFT + I
            # DEVTOOLS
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
            # CONSOLE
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
            # INSPECT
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
            # VIEW SOURCE
            # =================================================

            if (
                key == Qt.Key_U
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + P
            # PRINT
            # =================================================

            if (
                key == Qt.Key_P
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + S
            # SAVE
            # =================================================

            if (
                key == Qt.Key_S
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # CTRL + SHIFT + TAB
            # =================================================

            if (
                key == Qt.Key_Tab
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # =================================================
            # CTRL + TAB
            # =================================================

            if (
                key == Qt.Key_Tab
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # =================================================
            # ALT + LEFT
            # BACK
            # =================================================

            if (
                key == Qt.Key_Left
                and
                modifiers & Qt.AltModifier
            ):

                return True

            # =================================================
            # ALT + RIGHT
            # FORWARD
            # =================================================

            if (
                key == Qt.Key_Right
                and
                modifiers & Qt.AltModifier
            ):

                return True

        return super().eventFilter(
            obj,
            event
        )


# ============================================================
# MAIN EXAM BROWSER
# ============================================================

class ExamBrowser(QMainWindow):

    def __init__(self):

        super().__init__()

        # ====================================================
        # WINDOW
        # ====================================================

        self.setWindowTitle(
            "Exam Browser"
        )

        # ----------------------------------------------------
        # IMPORTANT:
        # No WindowStaysOnTopHint.
        # ----------------------------------------------------

        self.setWindowFlags(
            Qt.Window |
            Qt.FramelessWindowHint
        )

        # ====================================================
        # WEB VIEW
        # ====================================================

        self.browser = QWebEngineView()

        # ====================================================
        # CUSTOM PAGE
        # ====================================================

        self.page = ExamWebPage(
            self.browser
        )

        self.browser.setPage(
            self.page
        )

        # ====================================================
        # WEB ENGINE SETTINGS
        # ====================================================

        settings = self.browser.settings()

        # ----------------------------------------------------
        # Fullscreen support
        # ----------------------------------------------------

        settings.setAttribute(
            QWebEngineSettings.FullScreenSupportEnabled,
            True
        )

        # ----------------------------------------------------
        # JavaScript
        # ----------------------------------------------------

        settings.setAttribute(
            QWebEngineSettings.JavascriptEnabled,
            True
        )

        # ====================================================
        # RIGHT CLICK DISABLED
        # ====================================================

        self.browser.setContextMenuPolicy(
            Qt.NoContextMenu
        )

        # ====================================================
        # ZERO MARGINS
        # ====================================================

        self.browser.setContentsMargins(
            0,
            0,
            0,
            0
        )

        # ====================================================
        # WEB VIEW STYLE
        # ====================================================

        self.browser.setStyleSheet(
            """
            QWebEngineView {
                border: 0px;
                margin: 0px;
                padding: 0px;
            }
            """
        )

        # ====================================================
        # CENTRAL WIDGET
        # ====================================================

        self.setCentralWidget(
            self.browser
        )

        # ====================================================
        # LOAD WEBSITE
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
        # PAGE LOAD
        # ====================================================

        self.browser.loadFinished.connect(
            self.page_loaded
        )

        # ====================================================
        # DISABLE DRAG / DROP
        # ====================================================

        self.setAcceptDrops(
            False
        )

        # ====================================================
        # INITIAL WINDOW
        #
        # IMPORTANT:
        # NOT fullscreen here.
        #
        # Candidate must click Start Exam.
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
                "FAILED TO LOAD EXAM WEBSITE."
            )

    # ========================================================
    # EXIT EXAM
    # ========================================================

    def exit_exam(
        self
    ):

        print(
            "EXITING EXAM BROWSER..."
        )

        QApplication.quit()

    # ========================================================
    # BLOCK NORMAL CLOSE
    # ========================================================

    def closeEvent(
        self,
        event
    ):

        print(
            "NORMAL CLOSE BLOCKED."
        )

        event.ignore()

    # ========================================================
    # BLOCK DRAG
    # ========================================================

    def dragEnterEvent(
        self,
        event
    ):

        event.ignore()

    # ========================================================
    # BLOCK DROP
    # ========================================================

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

    # --------------------------------------------------------
    # Application name
    # --------------------------------------------------------

    app.setApplicationName(
        "Exam Browser"
    )

    # --------------------------------------------------------
    # Create browser
    # --------------------------------------------------------

    window = ExamBrowser()

    # --------------------------------------------------------
    # Start application
    # --------------------------------------------------------

    sys.exit(
        app.exec_()
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    main()