
from PyQt6.QtWidgets import QWidget, QGroupBox, QGridLayout, QHBoxLayout, QVBoxLayout, QFrame, QPushButton, QLabel
from PyQt6.QtCore import Qt

from frontend import STYLESHEETS_PATH

class PlanWorkoutScreen(QWidget):
    def __init__(self, options, plans, start_available, navigate_home, select_preset, start_workout, use_option, remove_plan):
        super().__init__()

        with open(STYLESHEETS_PATH + "plan_workout_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        pws_full, pws_full_l = self, QGridLayout()
        pws_content_box, pws_content_box_l = QGroupBox(), QHBoxLayout()
        pws_options_box = QGroupBox("Workout Options")
        pws_plan_box = QGroupBox("Workout Planned")
        pws_center_col, pws_center_col_l = QFrame(), QVBoxLayout()
        pws_home_btn = QPushButton("Home")
        pws_preset_btn = QPushButton("Use Preset")
        pws_start_btn = QPushButton("Start Workout")

        pws_home_btn.clicked.connect(navigate_home)
        pws_preset_btn.clicked.connect(select_preset)
        pws_start_btn.clicked.connect(start_workout)

        pws_full.setLayout(pws_full_l)
        pws_full_l.addWidget(pws_content_box, 0, 0, Qt.AlignmentFlag.AlignCenter)

        pws_content_box.setLayout(pws_content_box_l)
        pws_content_box.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        pws_content_box_l.addWidget(pws_plan_box)
        pws_content_box_l.addWidget(pws_center_col)
        pws_content_box_l.addWidget(pws_options_box)

        self.options_box = pws_options_box
        self.set_options(options, use_option)

        self.plan_box = pws_plan_box
        self.set_plans(plans, remove_plan)

        self.start_button = pws_start_btn
        self.set_start_available(start_available)

        pws_center_col.setLayout(pws_center_col_l)
        pws_center_col_l.addStretch()
        pws_center_col_l.addWidget(pws_home_btn)
        #pws_center_col_l.addWidget(pws_preset_btn)
        pws_center_col_l.addWidget(pws_start_btn)

    def set_options(self, options, use_option):
        options_box_l = QVBoxLayout()
        self.options_box.setLayout(options_box_l)
        for index, option in enumerate(options):
            options_box_l.addWidget(self.workout_options_box_item(option, index, use_option))
        options_box_l.addStretch()

    def set_plans(self, plans, remove_plan):
        plan_box_l = QVBoxLayout()
        self.plan_box.setLayout(plan_box_l)
        for index, plan in enumerate(plans):
            plan_box_l.addWidget(self.workout_plans_box_item(plan, index, remove_plan))
        plan_box_l.addStretch()

    def set_start_available(self, available):
        self.start_button.setEnabled(available)

    def workout_options_box_item(self, exercise_name, option_index, use_option):
        opt_box, opt_box_l = QGroupBox(), QHBoxLayout()
        opt_box_lbl = QLabel(exercise_name)
        opt_box_use_btn = QPushButton("Use Exercise")

        opt_box_use_btn.clicked.connect(lambda: use_option(option_index))

        opt_box.setLayout(opt_box_l)
        opt_box_l.addWidget(opt_box_lbl)
        opt_box_l.addStretch()
        opt_box_l.addWidget(opt_box_use_btn)

        return opt_box

    def workout_plans_box_item(self, exercise_name, plan_index, remove_plan):
        item_box, item_box_l = QGroupBox(), QHBoxLayout()
        item_box_lbl = QLabel(exercise_name)
        item_box_remove_btn = QPushButton("Remove")

        item_box_remove_btn.clicked.connect(lambda: remove_plan(plan_index))

        item_box.setLayout(item_box_l)
        item_box_l.addWidget(item_box_lbl)
        item_box_l.addStretch()
        item_box_l.addWidget(item_box_remove_btn)

        return item_box