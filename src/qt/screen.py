
from PyQt6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel
from PyQt6.QtCore import Qt, QTimer

class Screen(QWidget):
    def __init__(self):
        super().__init__()

        full_layout = QGridLayout()
        self.setLayout(full_layout)

        content_box = QGroupBox()
        content_layout = QVBoxLayout()
        content_box.setLayout(content_layout)
        full_layout.addWidget(content_box, 0, 0, Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel()
        prompt_label = QLabel()

        contents_box = QGroupBox()
        contents_box_layout = QHBoxLayout()
        contents_box.setLayout(contents_box_layout)

        content_layout.addWidget(title_label)
        content_layout.addWidget(prompt_label)
        content_layout.addWidget(contents_box)

        clock = QTimer()
        clock.setInterval(10)
        clock.setSingleShot(False)
        clock.start()

        self.title_label = title_label
        self.prompt_label = prompt_label
        self.contents_box_layout = contents_box.layout()
        self.clock = clock
        self.show()

    def clear(self):
        self.title_label.setText("")
        self.prompt_label.setText("")
        try: self.clock.timeout.disconnect() 
        except: pass
        _clear_layout(self.contents_box_layout)
        self.show()

    def title(self, title):
        self.title_label.setText(f"<h1>{title}</h1>")
        self.show()

    def prompt(self, prompt):
        self.prompt_label.setText(prompt)
        self.show()

    def style(self, stylesheet):
        self.setStyleSheet(stylesheet)

    def contents(self, contents):
        _clear_layout(self.contents_box_layout)

        for content_item in contents:
            self.contents_box_layout.addWidget(content_item)

        self.show()

    def update(self, update_callback, update_callback_args = None):
        try: self.clock.timeout.disconnect()
        except: pass
        if update_callback_args != None:
            self.clock.timeout.connect(lambda: update_callback(*update_callback_args))
        else:
            self.clock.timeout.connect(update_callback)

def _clear_layout(layout):
    while layout.count() > 0:
        item = layout.takeAt(0)
        if item.widget():
            item.widget().deleteLater()