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
    QMainWindow,
    QPushButton,
    QWidget,
    QHBoxLayout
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
# ZOOM
# ============================================================

DEFAULT_ZOOM = 1.50

MIN_ZOOM = 0.80

MAX_ZOOM = 2.00

ZOOM_STEP = 0.10


# ============================================================
# INITIAL EXAM WINDOW
# ============================================================

INITIAL_WIDTH_PERCENT = 0.94

INITIAL_HEIGHT_PERCENT = 0.92


# ============================================================
# WINDOWS API
# ============================================================

user32 = ctypes.windll.user32

kernel32 = ctypes.windll.kernel32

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


# ============================================================
# WINDOWS KEYBOARD CONSTANTS
# ============================================================

WH_KEYBOARD_LL = 13

WM_KEYDOWN = 0x0100

WM_SYSKEYDOWN = 0x0104

WM_KEYUP = 0x0101

WM_SYSKEYUP = 0x0105

HC_ACTION = 0


# ============================================================
# WINDOWS VIRTUAL KEYS
# ============================================================

VK_TAB = 0x09

VK_ESCAPE = 0x1B

VK_LWIN = 0x5B

VK_RWIN = 0x5C

VK_CONTROL = 0x11

VK_MENU = 0x12

VK_SHIFT = 0x10

VK_F4 = 0x73

VK_F10 = 0x79

VK_F11 = 0x7A

VK_F12 = 0x7B

VK_L = 0x4C

VK_T = 0x54

VK_N = 0x4E

VK_W = 0x57

VK_P = 0x50

VK_S = 0x53

VK_U = 0x55

VK_I = 0x49

VK_J = 0x4A

VK_C = 0x43

VK_R = 0x52

VK_D = 0x44

VK_M = 0x4D

VK_1 = 0x31

VK_2 = 0x32

VK_3 = 0x33

VK_4 = 0x34

VK_5 = 0x35

VK_6 = 0x36

VK_7 = 0x37

VK_8 = 0x38

VK_9 = 0x39

VK_0 = 0x30


# ============================================================
# WINDOWS KEYBOARD STRUCTURE
# ============================================================

class KBDLLHOOKSTRUCT(
    ctypes.Structure
):

    _fields_ = [
        (
            "vkCode",
            ctypes.c_ulong
        ),
        (
            "scanCode",
            ctypes.c_ulong
        ),
        (
            "flags",
            ctypes.c_ulong
        ),
        (
            "time",
            ctypes.c_ulong
        ),
        (
            "dwExtraInfo",
            ctypes.POINTER(
                ctypes.c_ulong
            )
        )
    ]


# ============================================================
# GLOBAL KEYBOARD HOOK
# ============================================================

class WindowsExamLock:

    def __init__(
        self,
        exam_window
    ):

        self.exam_window = exam_window

        self.hook = None

        self.callback = None

        self.enabled = False

        self.alt_pressed = False

        self.win_pressed = False

    # ========================================================
    # INSTALL
    # ========================================================

    def install(self):

        if self.enabled:
            return

        self.enabled = True

        # ----------------------------------------------------
        # Windows callback
        # ----------------------------------------------------

        LowLevelKeyboardProc = ctypes.WINFUNCTYPE(
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_ulong,
            ctypes.POINTER(
                KBDLLHOOKSTRUCT
            )
        )

        self.callback = LowLevelKeyboardProc(
            self.keyboard_callback
        )

        self.hook = user32.SetWindowsHookExW(
            WH_KEYBOARD_LL,
            self.callback,
            kernel32.GetModuleHandleW(
                None
            ),
            0
        )

        if self.hook:

            print(
                "WINDOWS KEYBOARD LOCK ENABLED"
            )

        else:

            print(
                "WARNING: WINDOWS KEYBOARD LOCK FAILED"
            )

    # ========================================================
    # CALLBACK
    # ========================================================

    def keyboard_callback(
        self,
        nCode,
        wParam,
        lParam
    ):

        if nCode == HC_ACTION:

            data = lParam.contents

            vk = data.vkCode

            is_down = (
                wParam == WM_KEYDOWN
                or
                wParam == WM_SYSKEYDOWN
            )

            is_up = (
                wParam == WM_KEYUP
                or
                wParam == WM_SYSKEYUP
            )

            # ------------------------------------------------
            # Track ALT
            # ------------------------------------------------

            if vk == VK_MENU:

                if is_down:

                    self.alt_pressed = True

                elif is_up:

                    self.alt_pressed = False

            # ------------------------------------------------
            # Track Windows key
            # ------------------------------------------------

            if (
                vk == VK_LWIN
                or
                vk == VK_RWIN
            ):

                if is_down:

                    self.win_pressed = True

                elif is_up:

                    self.win_pressed = False

            # =================================================
            # BLOCK ALT + TAB
            # =================================================

            if (
                self.alt_pressed
                and
                vk == VK_TAB
            ):

                print(
                    "BLOCKED WINDOWS ALT+TAB"
                )

                return 1

            # =================================================
            # BLOCK ALT + ESC
            # =================================================

            if (
                self.alt_pressed
                and
                vk == VK_ESCAPE
            ):

                print(
                    "BLOCKED WINDOWS ALT+ESC"
                )

                return 1

            # =================================================
            # BLOCK ALT + F4
            # =================================================

            if (
                self.alt_pressed
                and
                vk == VK_F4
            ):

                print(
                    "BLOCKED WINDOWS ALT+F4"
                )

                return 1

            # =================================================
            # BLOCK WINDOWS KEY
            # =================================================

            if (
                vk == VK_LWIN
                or
                vk == VK_RWIN
            ):

                print(
                    "BLOCKED WINDOWS KEY"
                )

                return 1

            # =================================================
            # BLOCK WINDOWS + TAB
            # =================================================

            if (
                self.win_pressed
                and
                vk == VK_TAB
            ):

                print(
                    "BLOCKED WINDOWS+TAB"
                )

                return 1

            # =================================================
            # BLOCK CTRL + ESC
            # START MENU
            # =================================================

            if (
                vk == VK_ESCAPE
                and
                self.is_ctrl_down()
            ):

                print(
                    "BLOCKED CTRL+ESC"
                )

                return 1

            # =================================================
            # BLOCK CTRL + SHIFT + ESC
            # TASK MANAGER
            # =================================================

            if (
                vk == VK_ESCAPE
                and
                self.is_ctrl_down()
                and
                self.is_shift_down()
            ):

                print(
                    "BLOCKED CTRL+SHIFT+ESC"
                )

                return 1

            # =================================================
            # BLOCK WINDOWS SHORTCUTS
            # =================================================

            if self.win_pressed:

                blocked_win_keys = {
                    VK_D,
                    VK_R,
                    VK_E,
                    VK_L,
                    VK_M,
                    VK_TAB,
                    VK_1,
                    VK_2,
                    VK_3,
                    VK_4,
                    VK_5,
                    VK_6,
                    VK_7,
                    VK_8,
                    VK_9,
                    VK_0
                }

                if vk in blocked_win_keys:

                    print(
                        "BLOCKED WINDOWS SHORTCUT:",
                        hex(vk)
                    )

                    return 1

        # ----------------------------------------------------
        # Pass everything else to Windows
        # ----------------------------------------------------

        return user32.CallNextHookEx(
            self.hook,
            nCode,
            wParam,
            lParam
        )

    # ========================================================
    # CHECK CTRL
    # ========================================================

    def is_ctrl_down(self):

        return bool(
            user32.GetAsyncKeyState(
                VK_CONTROL
            )
            &
            0x8000
        )

    # ========================================================
    # CHECK SHIFT
    # ========================================================

    def is_shift_down(self):

        return bool(
            user32.GetAsyncKeyState(
                VK_SHIFT
            )
            &
            0x8000
        )

    # ========================================================
    # REMOVE
    # ========================================================

    def remove(self):

        if not self.enabled:

            return

        self.enabled = False

        if self.hook:

            user32.UnhookWindowsHookEx(
                self.hook
            )

            self.hook = None

        self.callback = None

        print(
            "WINDOWS KEYBOARD LOCK DISABLED"
        )


# ============================================================
# FORCE TRUE WINDOWS FULLSCREEN
# ============================================================

def force_windows_fullscreen(
    window
):

    try:

        hwnd = int(
            window.winId()
        )

        screen = window.screen()

        if screen is None:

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
            width,
            "x",
            height
        )

        # ----------------------------------------------------
        # Remove window decorations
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
        # Exact monitor dimensions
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
        # Qt fullscreen
        # ----------------------------------------------------

        window.setWindowState(
            window.windowState()
            |
            Qt.WindowFullScreen
        )

        window.show()

        window.setGeometry(
            geometry
        )

        window.raise_()

        window.activateWindow()

        print(
            "FULLSCREEN SIZE:",
            window.width(),
            "x",
            window.height()
        )

    except Exception as e:

        print(
            "Fullscreen error:",
            e
        )


# ============================================================
# INITIAL WINDOW SIZE
# ============================================================

def set_optimal_exam_window_size(
    window
):

    screen = window.screen()

    if screen is None:

        screen = QApplication.primaryScreen()

    if screen is None:

        return

    geometry = screen.availableGeometry()

    screen_x = geometry.x()

    screen_y = geometry.y()

    screen_width = geometry.width()

    screen_height = geometry.height()

    # --------------------------------------------------------
    # Calculate optimal size
    # --------------------------------------------------------

    width = int(
        screen_width
        *
        INITIAL_WIDTH_PERCENT
    )

    height = int(
        screen_height
        *
        INITIAL_HEIGHT_PERCENT
    )

    # --------------------------------------------------------
    # Safety limits
    # --------------------------------------------------------

    width = max(
        width,
        1000
    )

    height = max(
        height,
        700
    )

    width = min(
        width,
        screen_width
    )

    height = min(
        height,
        screen_height
    )

    # --------------------------------------------------------
    # Center
    # --------------------------------------------------------

    x = screen_x + (
        screen_width - width
    ) // 2

    y = screen_y + (
        screen_height - height
    ) // 2

    window.setGeometry(
        x,
        y,
        width,
        height
    )

    print(
        "SCREEN:",
        screen_width,
        "x",
        screen_height
    )

    print(
        "INITIAL WINDOW:",
        width,
        "x",
        height
    )


# ============================================================
# RESTORE WINDOW
# ============================================================

def restore_windows_maximized(
    window
):

    try:

        window.setWindowState(
            window.windowState()
            &
            ~Qt.WindowFullScreen
        )

        window.setWindowFlags(
            Qt.Window |
            Qt.FramelessWindowHint
        )

        set_optimal_exam_window_size(
            window
        )

        window.show()

        window.raise_()

        window.activateWindow()

    except Exception as e:

        print(
            "Restore error:",
            e
        )


# ============================================================
# CUSTOM WEB PAGE
# ============================================================

class ExamWebPage(
    QWebEnginePage
):

    def __init__(
        self,
        parent=None
    ):

        super().__init__(
            parent
        )

        # ----------------------------------------------------
        # Camera / microphone
        # ----------------------------------------------------

        self.featurePermissionRequested.connect(
            self.handle_permission_request
        )

        # ----------------------------------------------------
        # Fullscreen
        # ----------------------------------------------------

        self.fullScreenRequested.connect(
            self.handle_fullscreen_request
        )

    # ========================================================
    # NAVIGATION
    # ========================================================

    def acceptNavigationRequest(
        self,
        url,
        navigation_type,
        is_main_frame
    ):

        host = url.host().lower()

        if host == ALLOWED_HOST:

            return True

        print(
            "BLOCKED EXTERNAL NAVIGATION:",
            url.toString()
        )

        return False

    # ========================================================
    # NEW WINDOW
    # ========================================================

    def createWindow(
        self,
        window_type
    ):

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
            "PERMISSION REQUEST:",
            origin.toString(),
            feature
        )

        if host != ALLOWED_HOST:

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionDeniedByUser
            )

            return

        if (
            feature
            ==
            QWebEnginePage.MediaVideoCapture
        ):

            print(
                "CAMERA GRANTED"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        elif (
            feature
            ==
            QWebEnginePage.MediaAudioCapture
        ):

            print(
                "MICROPHONE GRANTED"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        elif (
            feature
            ==
            QWebEnginePage.MediaAudioVideoCapture
        ):

            print(
                "CAMERA + MICROPHONE GRANTED"
            )

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionGrantedByUser
            )

        else:

            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionDeniedByUser
            )

    # ========================================================
    # FULLSCREEN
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

        if host != ALLOWED_HOST:

            request.reject()

            return

        window = self.view().window()

        # ====================================================
        # ENTER
        # ====================================================

        if request.toggleOn():

            print(
                "ENTERING WEBSITE FULLSCREEN"
            )

            request.accept()

            window.setWindowState(
                window.windowState()
                |
                Qt.WindowFullScreen
            )

            window.showFullScreen()

            # ------------------------------------------------
            # Repeated native fullscreen enforcement
            # ------------------------------------------------

            QTimer.singleShot(
                50,
                lambda:
                force_windows_fullscreen(
                    window
                )
            )

            QTimer.singleShot(
                250,
                lambda:
                force_windows_fullscreen(
                    window
                )
            )

            QTimer.singleShot(
                500,
                lambda:
                force_windows_fullscreen(
                    window
                )
            )

            QTimer.singleShot(
                700,
                lambda:
                self.view().setFocus()
            )

        # ====================================================
        # EXIT
        # ====================================================

        else:

            print(
                "WEBSITE REQUESTED FULLSCREEN EXIT"
            )

            request.accept()

            QTimer.singleShot(
                50,
                lambda:
                restore_windows_maximized(
                    window
                )
            )

            QTimer.singleShot(
                300,
                lambda:
                self.view().setFocus()
            )


# ============================================================
# ZOOM BUTTONS
# ============================================================

class ZoomControls(
    QWidget
):

    def __init__(
        self,
        browser
    ):

        super().__init__(
            browser.window()
        )

        self.browser = browser

        # ----------------------------------------------------
        # Layout
        # ----------------------------------------------------

        layout = QHBoxLayout(
            self
        )

        layout.setContentsMargins(
            4,
            4,
            4,
            4
        )

        layout.setSpacing(
            4
        )

        # ----------------------------------------------------
        # Zoom out
        # ----------------------------------------------------

        self.zoom_out_button = QPushButton(
            "−"
        )

        # ----------------------------------------------------
        # Zoom in
        # ----------------------------------------------------

        self.zoom_in_button = QPushButton(
            "+"
        )

        # ----------------------------------------------------
        # Size
        # ----------------------------------------------------

        self.zoom_out_button.setFixedSize(
            42,
            36
        )

        self.zoom_in_button.setFixedSize(
            42,
            36
        )

        # ----------------------------------------------------
        # Tooltips
        #
        # They ONLY appear when hovered.
        # ----------------------------------------------------

        self.zoom_out_button.setToolTip(
            "Zoom out"
        )

        self.zoom_in_button.setToolTip(
            "Zoom in"
        )

        # ----------------------------------------------------
        # Tooltip delay
        # ----------------------------------------------------

        self.zoom_out_button.setStyleSheet(
            """
            QPushButton {
                background: rgba(20, 20, 20, 225);
                color: white;
                border: 1px solid rgba(255,255,255,90);
                border-radius: 7px;
                font-size: 22px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: rgba(55,55,55,240);
            }

            QPushButton:pressed {
                background: rgba(80,80,80,245);
            }

            QToolTip {
                background: #222222;
                color: white;
                border: 1px solid #555555;
                padding: 5px;
            }
            """
        )

        self.zoom_in_button.setStyleSheet(
            """
            QPushButton {
                background: rgba(20, 20, 20, 225);
                color: white;
                border: 1px solid rgba(255,255,255,90);
                border-radius: 7px;
                font-size: 22px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: rgba(55,55,55,240);
            }

            QPushButton:pressed {
                background: rgba(80,80,80,245);
            }

            QToolTip {
                background: #222222;
                color: white;
                border: 1px solid #555555;
                padding: 5px;
            }
            """
        )

        # ----------------------------------------------------
        # Add buttons
        # ----------------------------------------------------

        layout.addWidget(
            self.zoom_out_button
        )

        layout.addWidget(
            self.zoom_in_button
        )

        # ----------------------------------------------------
        # Connections
        # ----------------------------------------------------

        self.zoom_out_button.clicked.connect(
            self.zoom_out
        )

        self.zoom_in_button.clicked.connect(
            self.zoom_in
        )

        # ----------------------------------------------------
        # Bottom-left
        # ----------------------------------------------------

        self.adjust_position()

        self.show()

    # ========================================================
    # POSITION
    # ========================================================

    def adjust_position(self):

        parent = self.parentWidget()

        if parent:

            self.adjustSize()

            self.move(
                12,
                parent.height()
                -
                self.height()
                -
                12
            )

    # ========================================================
    # ZOOM IN
    # ========================================================

    def zoom_in(self):

        current = self.browser.zoomFactor()

        new_zoom = min(
            current + ZOOM_STEP,
            MAX_ZOOM
        )

        self.browser.setZoomFactor(
            new_zoom
        )

        print(
            "ZOOM:",
            int(new_zoom * 100),
            "%"
        )

    # ========================================================
    # ZOOM OUT
    # ========================================================

    def zoom_out(self):

        current = self.browser.zoomFactor()

        new_zoom = max(
            current - ZOOM_STEP,
            MIN_ZOOM
        )

        self.browser.setZoomFactor(
            new_zoom
        )

        print(
            "ZOOM:",
            int(new_zoom * 100),
            "%"
        )


# ============================================================
# EXAM BROWSER
# ============================================================

class ExamBrowser(
    QMainWindow
):

    def __init__(
        self
    ):

        super().__init__()

        # ====================================================
        # WINDOW
        # ====================================================

        self.setWindowTitle(
            "Exam Browser"
        )

        self.setWindowFlags(
            Qt.Window |
            Qt.FramelessWindowHint
        )

        # ====================================================
        # WEB VIEW
        # ====================================================

        self.browser = QWebEngineView()

        # ====================================================
        # PAGE
        # ====================================================

        self.page = ExamWebPage(
            self.browser
        )

        self.browser.setPage(
            self.page
        )

        # ====================================================
        # SETTINGS
        # ====================================================

        settings = self.browser.settings()

        settings.setAttribute(
            QWebEngineSettings.FullScreenSupportEnabled,
            True
        )

        settings.setAttribute(
            QWebEngineSettings.JavascriptEnabled,
            True
        )

        # ====================================================
        # RIGHT CLICK
        # ====================================================

        self.browser.setContextMenuPolicy(
            Qt.NoContextMenu
        )

        # ====================================================
        # MARGINS
        # ====================================================

        self.browser.setContentsMargins(
            0,
            0,
            0,
            0
        )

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
        # DEFAULT 150% ZOOM
        # ====================================================

        self.browser.setZoomFactor(
            DEFAULT_ZOOM
        )

        # ====================================================
        # LOAD EXAM
        # ====================================================

        self.browser.setUrl(
            QUrl(EXAM_URL)
        )

        # ====================================================
        # PYQT KEYBOARD FILTER
        # ====================================================

        self.event_filter = ExamEventFilter(
            self
        )

        QApplication.instance().installEventFilter(
            self.event_filter
        )

        # ====================================================
        # WINDOWS KEYBOARD LOCK
        # ====================================================

        self.windows_lock = WindowsExamLock(
            self
        )

        # ----------------------------------------------------
        # Install after window is created
        # ----------------------------------------------------

        QTimer.singleShot(
            500,
            self.enable_windows_lock
        )

        # ====================================================
        # LOAD
        # ====================================================

        self.browser.loadFinished.connect(
            self.page_loaded
        )

        # ====================================================
        # NO DRAG/DROP
        # ====================================================

        self.setAcceptDrops(
            False
        )

        # ====================================================
        # OPTIMAL WINDOW
        # ====================================================

        set_optimal_exam_window_size(
            self
        )

        # ====================================================
        # ZOOM CONTROLS
        # ====================================================

        self.zoom_controls = ZoomControls(
            self.browser
        )

        # ====================================================
        # SHOW
        # ====================================================

        self.show()

        self.raise_()

        self.activateWindow()

        self.browser.setFocus()

        # ====================================================
        # FOCUS WATCHDOG
        # ====================================================

        self.focus_timer = QTimer(
            self
        )

        self.focus_timer.timeout.connect(
            self.ensure_exam_focus
        )

        self.focus_timer.start(
            500
        )

    # ========================================================
    # ENABLE WINDOWS LOCK
    # ========================================================

    def enable_windows_lock(
        self
    ):

        self.windows_lock.install()

    # ========================================================
    # FOCUS PROTECTION
    # ========================================================

    def ensure_exam_focus(
        self
    ):

        # ----------------------------------------------------
        # Only enforce when browser is fullscreen.
        # ----------------------------------------------------

        if not self.isFullScreen():

            return

        # ----------------------------------------------------
        # If another window receives focus, bring the exam
        # back.
        # ----------------------------------------------------

        active_window = QApplication.activeWindow()

        if active_window != self:

            print(
                "EXAM LOST FOCUS - RESTORING"
            )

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
                "EXAM WEBSITE LOADED"
            )

            # ------------------------------------------------
            # Keep 150% default
            # ------------------------------------------------

            self.browser.setZoomFactor(
                DEFAULT_ZOOM
            )

            self.browser.setFocus()

        else:

            print(
                "FAILED TO LOAD EXAM WEBSITE"
            )

    # ========================================================
    # RESIZE
    # ========================================================

    def resizeEvent(
        self,
        event
    ):

        super().resizeEvent(
            event
        )

        if hasattr(
            self,
            "zoom_controls"
        ):

            self.zoom_controls.adjust_position()

    # ========================================================
    # EXIT
    # ========================================================

    def exit_exam(
        self
    ):

        print(
            "EXITING EXAM"
        )

        # ----------------------------------------------------
        # Remove global Windows hook first
        # ----------------------------------------------------

        self.windows_lock.remove()

        QApplication.quit()

    # ========================================================
    # CLOSE
    # ========================================================

    def closeEvent(
        self,
        event
    ):

        print(
            "NORMAL CLOSE BLOCKED"
        )

        event.ignore()

    # ========================================================
    # DRAG
    # ========================================================

    def dragEnterEvent(
        self,
        event
    ):

        event.ignore()

    # ========================================================
    # DROP
    # ========================================================

    def dropEvent(
        self,
        event
    ):

        event.ignore()


# ============================================================
# PYQT KEYBOARD FILTER
# ============================================================

class ExamEventFilter(
    QObject
):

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

            # ------------------------------------------------
            # SHIFT + ESC = EXIT
            # ------------------------------------------------

            if (
                key == Qt.Key_Escape
                and
                modifiers & Qt.ShiftModifier
            ):

                self.browser_window.exit_exam()

                return True

            # ------------------------------------------------
            # ESC
            # ------------------------------------------------

            if key == Qt.Key_Escape:

                return True

            # ------------------------------------------------
            # F11
            # ------------------------------------------------

            if key == Qt.Key_F11:

                return True

            # ------------------------------------------------
            # F12
            # ------------------------------------------------

            if key == Qt.Key_F12:

                return True

            # ------------------------------------------------
            # CTRL + L
            # ------------------------------------------------

            if (
                key == Qt.Key_L
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + T
            # ------------------------------------------------

            if (
                key == Qt.Key_T
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + N
            # ------------------------------------------------

            if (
                key == Qt.Key_N
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + W
            # ------------------------------------------------

            if (
                key == Qt.Key_W
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + SHIFT + I
            # ------------------------------------------------

            if (
                key == Qt.Key_I
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + SHIFT + J
            # ------------------------------------------------

            if (
                key == Qt.Key_J
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + SHIFT + C
            # ------------------------------------------------

            if (
                key == Qt.Key_C
                and
                modifiers & Qt.ControlModifier
                and
                modifiers & Qt.ShiftModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + U
            # ------------------------------------------------

            if (
                key == Qt.Key_U
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + P
            # ------------------------------------------------

            if (
                key == Qt.Key_P
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + S
            # ------------------------------------------------

            if (
                key == Qt.Key_S
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + TAB
            # ------------------------------------------------

            if (
                key == Qt.Key_Tab
                and
                modifiers & Qt.ControlModifier
            ):

                print(
                    "BLOCKED CTRL+TAB"
                )

                return True

            # ------------------------------------------------
            # CTRL + PAGE UP
            # ------------------------------------------------

            if (
                key == Qt.Key_PageUp
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + PAGE DOWN
            # ------------------------------------------------

            if (
                key == Qt.Key_PageDown
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # CTRL + 0...9
            # ------------------------------------------------

            number_keys = [
                Qt.Key_0,
                Qt.Key_1,
                Qt.Key_2,
                Qt.Key_3,
                Qt.Key_4,
                Qt.Key_5,
                Qt.Key_6,
                Qt.Key_7,
                Qt.Key_8,
                Qt.Key_9
            ]

            if (
                key in number_keys
                and
                modifiers & Qt.ControlModifier
            ):

                return True

            # ------------------------------------------------
            # ALT + LEFT
            # ------------------------------------------------

            if (
                key == Qt.Key_Left
                and
                modifiers & Qt.AltModifier
            ):

                return True

            # ------------------------------------------------
            # ALT + RIGHT
            # ------------------------------------------------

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