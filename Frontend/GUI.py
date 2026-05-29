from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QTextEdit,
    QStackedWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFrame,
    QLabel,
    QSizePolicy
)

from PyQt5.QtGui import (
    QIcon,
    QPainter,
    QMovie,
    QColor,
    QTextCharFormat,
    QFont,
    QPixmap,
    QCursor,
    QTextBlockFormat
)

from PyQt5.QtCore import Qt, QSize, QTimer

from dotenv import dotenv_values

import sys
import os

# LOAD ENV VARIABLES
env_vars = dotenv_values(".env")

Assistantname = env_vars.get("AssistantName", env_vars.get("Assistantname", "Jarvis"))

# PATHS
current_dir = os.getcwd()

TempDirPath = rf"{current_dir}\Frontend\Files"

GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"

old_chat_message = ""


# MODIFY ANSWER
def AnswerModifier(Answer):

    lines = Answer.split("\n")

    non_empty_lines = [line for line in lines if line.strip()]

    modified_answer = "\n".join(non_empty_lines)

    return modified_answer


# MODIFY QUERY
def QueryModifier(Query):

    new_query = Query.lower().strip()

    query_words = new_query.split()

    if not query_words:
        return ""

    question_words = [
        "how",
        "what",
        "who",
        "where",
        "when",
        "why",
        "which",
        "whose",
        "whom",
        "can you",
        "what's",
        "where's",
        "how's"
    ]

    if any(word + " " in new_query for word in question_words):

        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"

        else:
            new_query += "?"

    else:

        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."

        else:
            new_query += "."

    return new_query.capitalize()


# MICROPHONE STATUS
def SetMicrophoneStatus(Command):

    with open(rf'{TempDirPath}\Mic.data', 'w', encoding='utf-8') as file:
        file.write(Command)


def GetMicrophoneStatus():

    with open(rf'{TempDirPath}\Mic.data', 'r', encoding='utf-8') as file:
        Status = file.read()

    return Status


# ASSISTANT STATUS
def SetAssistantStatus(Status):

    with open(rf'{TempDirPath}\Status.data', 'w', encoding='utf-8') as file:
        file.write(Status)


def GetAssistantStatus():

    with open(rf'{TempDirPath}\Status.data', 'r', encoding='utf-8') as file:
        Status = file.read()

    return Status


# CANCEL STATUS
def SetCancelStatus(Status):

    with open(rf'{TempDirPath}\Cancel.data', 'w', encoding='utf-8') as file:
        file.write(Status)


def GetCancelStatus():

    path = rf'{TempDirPath}\Cancel.data'
    if not os.path.exists(path):
        SetCancelStatus("False")

    with open(path, 'r', encoding='utf-8') as file:
        Status = file.read().strip()

    return Status


def CancelCurrentTask():
    SetCancelStatus("True")
    SetAssistantStatus("Cancelling...")


# MIC BUTTON
def MicButtonInitialed():
    SetMicrophoneStatus("False")


def MicButtonClosed():
    SetMicrophoneStatus("True")


# GRAPHICS PATH
def GraphicsDirectoryPath(Filename):

    path = rf"{GraphicsDirPath}\{Filename}"

    return path


# SHOW TEXT
def ShowTextToScreen(Text):

    with open(rf'{TempDirPath}\Responses.data', "w", encoding='utf-8') as file:
        file.write(Text)


# CHAT SECTION
class ChatSection(QWidget):

    def __init__(self):

        super(ChatSection, self).__init__()

        layout = QVBoxLayout(self)

        layout.setContentsMargins(-10, 40, 40, 100)

        self.chat_text_edit = QTextEdit()

        self.chat_text_edit.setReadOnly(True)

        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)

        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)

        self.chat_text_edit.setStyleSheet("color:white; background:black;")

        layout.addWidget(self.chat_text_edit)

        self.setStyleSheet("background-color:black;")

        font = QFont()

        font.setPointSize(13)

        self.chat_text_edit.setFont(font)

        # GIF
        self.gif_label = QLabel()

        self.gif_label.setStyleSheet("border:none;")

        movie = QMovie(GraphicsDirectoryPath("Jarvis.gif"))

        movie.setScaledSize(QSize(480, 270))

        self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)

        self.gif_label.setMovie(movie)

        movie.start()

        layout.addWidget(self.gif_label)

        # STATUS LABEL
        self.label = QLabel("")

        self.label.setStyleSheet(
            "color:white; font-size:16px; border:none;"
        )

        self.label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.label)

        # TIMER
        self.timer = QTimer(self)

        self.timer.timeout.connect(self.loadMessages)

        self.timer.timeout.connect(self.SpeechRecogText)

        self.timer.start(500)

    # LOAD CHAT
    def loadMessages(self):

        global old_chat_message

        try:

            with open(
                rf'{TempDirPath}\Responses.data',
                'r',
                encoding='utf-8'
            ) as file:

                messages = file.read()

            if (
                messages
                and len(messages) > 1
                and old_chat_message != messages
            ):

                self.addMessage(messages, "white")

                old_chat_message = messages

        except:
            pass

    # SPEECH STATUS
    def SpeechRecogText(self):

        try:

            with open(
                rf'{TempDirPath}\Status.data',
                'r',
                encoding='utf-8'
            ) as file:

                messages = file.read()

                self.label.setText(messages)

        except:
            pass

    # ADD MESSAGE
    def addMessage(self, message, color):

        cursor = self.chat_text_edit.textCursor()

        format = QTextCharFormat()

        formatm = QTextBlockFormat()

        formatm.setTopMargin(10)

        formatm.setLeftMargin(10)

        format.setForeground(QColor(color))

        cursor.setCharFormat(format)

        cursor.setBlockFormat(formatm)

        cursor.insertText(message + "\n")

        self.chat_text_edit.setTextCursor(cursor)


# INITIAL SCREEN
class InitialScreen(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        desktop = QApplication.desktop()

        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        content_layout = QVBoxLayout()

        content_layout.setContentsMargins(0, 0, 0, 20)
        content_layout.setSpacing(8)

        # GIF
        gif_label = QLabel()

        movie = QMovie(GraphicsDirectoryPath('Jarvis.gif'))

        gif_label.setMovie(movie)

        max_gif_size_H = min(int(screen_width / 16 * 9), max(260, screen_height - 260))

        movie.setScaledSize(QSize(screen_width, max_gif_size_H))

        gif_label.setAlignment(Qt.AlignCenter)
        gif_label.setMaximumHeight(max_gif_size_H)

        movie.start()

        gif_label.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        # MIC ICON
        self.icon_label = QLabel()

        pixmap = QPixmap(GraphicsDirectoryPath("Mic_off.png"))

        new_pixmap = pixmap.scaled(60, 60)

        self.icon_label.setPixmap(new_pixmap)

        self.icon_label.setFixedSize(150, 150)

        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setCursor(QCursor(Qt.PointingHandCursor))

        self.toggled = False

        self.icon_label.mousePressEvent = self.toggle_icon

        # STATUS LABEL
        self.label = QLabel("")

        self.label.setStyleSheet(
            "color:white; font-size:16px;"
        )
        self.label.setMinimumHeight(24)

        # ADD WIDGETS
        content_layout.addWidget(
            gif_label,
            alignment=Qt.AlignCenter
        )

        content_layout.addWidget(
            self.label,
            alignment=Qt.AlignCenter
        )

        content_layout.addWidget(
            self.icon_label,
            alignment=Qt.AlignCenter
        )

        self.setLayout(content_layout)

        self.setStyleSheet("background-color:black;")

        # TIMER
        self.timer = QTimer(self)

        self.timer.timeout.connect(self.SpeechRecogText)

        self.timer.start(500)

    # STATUS
    def SpeechRecogText(self):

        try:

            with open(
                rf'{TempDirPath}\Status.data',
                "r",
                encoding='utf-8'
            ) as file:

                messages = file.read()

                self.label.setText(messages)

        except:
            pass

    # LOAD ICON
    def load_icon(self, path, width=60, height=60):

        pixmap = QPixmap(path)

        new_pixmap = pixmap.scaled(width, height)

        self.icon_label.setPixmap(new_pixmap)

    # TOGGLE ICON
    def toggle_icon(self, event=None):

        if self.toggled:

            self.load_icon(
                GraphicsDirectoryPath("Mic_off.png"),
                60,
                60
            )

            MicButtonInitialed()

        else:

            self.load_icon(
                GraphicsDirectoryPath("Mic_on.png"),
                60,
                60
            )

            MicButtonClosed()

        self.toggled = not self.toggled


# MESSAGE SCREEN
class MessageScreen(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        desktop = QApplication.desktop()

        screen_width = desktop.screenGeometry().width()

        screen_height = desktop.screenGeometry().height()

        layout = QVBoxLayout()

        label = QLabel("")

        layout.addWidget(label)

        chat_section = ChatSection()

        layout.addWidget(chat_section)

        self.setLayout(layout)

        self.setStyleSheet("background-color:black;")

        self.setFixedHeight(screen_height)

        self.setFixedWidth(screen_width)


# TOP BAR
class CustomTopBar(QWidget):

    def __init__(self, parent, stacked_widget):

        super().__init__(parent)

        self.stacked_widget = stacked_widget

        self.current_screen = None

        self.offset = None

        self.initUI()

    def initUI(self):

        self.setFixedHeight(50)

        layout = QHBoxLayout(self)

        layout.setContentsMargins(10, 5, 10, 5)

        layout.setSpacing(10)

        # STYLE
        self.setStyleSheet("""
            QWidget{
                background-color:#111111;
            }

            QPushButton{
                background-color:#1e1e1e;
                color:white;
                border:1px solid #333333;
                padding:8px 15px;
                border-radius:8px;
                font-size:14px;
            }

            QPushButton:hover{
                background-color:#2d2d2d;
            }

            QPushButton:pressed{
                background-color:#444444;
            }

            QLabel{
                color:white;
                font-size:18px;
                font-weight:bold;
            }
        """)

        # TITLE
        title_label = QLabel("Jarvis AI")

        # HOME BUTTON
        home_button = QPushButton(" Home")

        home_icon = QIcon(
            GraphicsDirectoryPath("Home.png")
        )

        home_button.setIcon(home_icon)

        home_button.setIconSize(QSize(20, 20))

        home_button.clicked.connect(
            lambda: self.stacked_widget.setCurrentIndex(0)
        )

        # CHAT BUTTON
        message_button = QPushButton(" Chat")

        message_icon = QIcon(
            GraphicsDirectoryPath("Chats.png")
        )

        message_button.setIcon(message_icon)

        message_button.setIconSize(QSize(20, 20))

        message_button.clicked.connect(
            lambda: self.stacked_widget.setCurrentIndex(1)
        )

        # STOP BUTTON
        stop_button = QPushButton(" Stop")

        stop_button.setStyleSheet("""
            QPushButton{
                background-color:#5a1515;
                color:white;
                border:1px solid #8f2424;
                padding:8px 15px;
                border-radius:8px;
                font-size:14px;
            }

            QPushButton:hover{
                background-color:#7a2020;
            }

            QPushButton:pressed{
                background-color:#9b2a2a;
            }
        """)

        stop_button.clicked.connect(CancelCurrentTask)

        # MINIMIZE BUTTON
        minimize_button = QPushButton()

        minimize_icon = QIcon(
            GraphicsDirectoryPath("Minimize2.png")
        )

        minimize_button.setIcon(minimize_icon)

        minimize_button.setIconSize(QSize(18, 18))

        minimize_button.setFixedSize(40, 40)

        minimize_button.clicked.connect(
            self.minimizeWindow
        )

        # MAXIMIZE BUTTON
        self.maximize_button = QPushButton()

        self.maximum_icon = QIcon(
            GraphicsDirectoryPath("Maximize.png")
        )

        restore_path = GraphicsDirectoryPath("Restore.png")
        if os.path.exists(restore_path):
            self.restore_icon = QIcon(restore_path)
        else:
            self.restore_icon = self.maximum_icon

        self.maximize_button.setIcon(
            self.maximum_icon
        )

        self.maximize_button.setIconSize(
            QSize(18, 18)
        )

        self.maximize_button.setFixedSize(40, 40)

        self.maximize_button.clicked.connect(
            self.maximizeWindow
        )

        # CLOSE BUTTON
        close_button = QPushButton()

        close_icon = QIcon(
            GraphicsDirectoryPath("Close.png")
        )

        close_button.setIcon(close_icon)

        close_button.setIconSize(QSize(18, 18))

        close_button.setFixedSize(40, 40)

        close_button.clicked.connect(
            self.closeWindow
        )

        # ADD WIDGETS
        layout.addWidget(title_label)

        layout.addStretch()

        layout.addWidget(home_button)

        layout.addWidget(message_button)

        layout.addWidget(stop_button)

        layout.addStretch()

        layout.addWidget(minimize_button)

        layout.addWidget(self.maximize_button)

        layout.addWidget(close_button)

    # PAINT EVENT
    def paintEvent(self, event):

        painter = QPainter(self)

        painter.fillRect(
            self.rect(),
            QColor("#111111")
        )

        super().paintEvent(event)

    # MINIMIZE WINDOW
    def minimizeWindow(self):

        self.parent().showMinimized()

    # MAXIMIZE / RESTORE WINDOW
    def maximizeWindow(self):

        if self.parent().isMaximized():

            self.parent().showNormal()

            self.maximize_button.setIcon(
                self.maximum_icon
            )

        else:

            self.parent().showMaximized()

            self.maximize_button.setIcon(
                self.restore_icon
            )

    # CLOSE WINDOW
    def closeWindow(self):

        self.parent().close()

    # DRAG START
    def mousePressEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.offset = event.pos()

    # DRAG MOVE
    def mouseMoveEvent(self, event):

        if self.offset is not None:

            self.parent().move(
                event.globalPos() - self.offset
            )

    # DRAG END
    def mouseReleaseEvent(self, event):

        self.offset = None


# MAIN WINDOW
class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowFlags(Qt.FramelessWindowHint)

        self.initUI()

    def initUI(self):

        desktop = QApplication.desktop()

        screen_width = desktop.screenGeometry().width()

        screen_height = desktop.screenGeometry().height()

        stacked_widget = QStackedWidget(self)

        initial_screen = InitialScreen()

        message_screen = MessageScreen()

        stacked_widget.addWidget(initial_screen)

        stacked_widget.addWidget(message_screen)

        self.setGeometry(
            0,
            0,
            screen_width,
            screen_height
        )

        self.setStyleSheet("background-color:black;")

        top_bar = CustomTopBar(self, stacked_widget)

        self.setMenuWidget(top_bar)

        self.setCentralWidget(stacked_widget)


# GUI
def GraphicalUserInterface():

    app = QApplication(sys.argv)

    window = MainWindow()

    window.show()

    sys.exit(app.exec_())


# MAIN
if __name__ == "__main__":

    GraphicalUserInterface()
