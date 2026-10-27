
import datetime as dt

from PyQt6.QtWidgets import QWidget, QGroupBox, QGridLayout, QHBoxLayout, QVBoxLayout, QFrame, QPushButton, QLabel, QScrollArea
from PyQt6.QtCore import Qt

from frontend import STYLESHEETS_PATH

class PlanWorkoutScreen(QWidget):
    def __init__(self, exercise_info, exercise_order, plan_details_defaults, workout_plan, select_area, select_index, navigate_home, navigate_presets, start_workout, modify_selection, modify_details, modify_plan):
        super().__init__()

        with open(STYLESHEETS_PATH + "plan_workout_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        self.select_area = select_area
        self.select_index = select_index

        self.modify_selection = modify_selection #(select_area, select_index)
        self.modify_details = modify_details #(area, index, field, increase)
        self.modify_plan = modify_plan #(index, action, exercise)

        screen_l = QGridLayout()
        self.setLayout(screen_l)

        rest_button = QPushButton("Rest")

        rest_button.clicked.connect(lambda: modify_selection("Rest", None))

        exercise_library_area = self._generate_exercise_library_area(exercise_info, exercise_order, select_area, select_index)

        plan_details_area = self._generate_plan_details_area(exercise_info, exercise_order, plan_details_defaults, workout_plan, select_area, select_index)

        workout_plan_area = self._generate_workout_plan_area(exercise_info, workout_plan, select_area, select_index)

        navigation_buttons_frame = QFrame()
        navigation_buttons_frame_l = QGridLayout()
        presets_button = QPushButton("Presets")
        home_button = QPushButton("Home")

        presets_button.clicked.connect(navigate_presets)
        home_button.clicked.connect(navigate_home)

        clear_button = QPushButton("Clear")

        clear_button.clicked.connect(lambda: modify_plan(None, "clear", None))

        start_button_frame = QFrame()
        start_button_frame_l = QGridLayout()
        start_button = QPushButton("Start")
        time_label = QLabel("0 min")
        reps_label = QLabel("0 reps")

        start_button_frame.setLayout(start_button_frame_l)
        start_button_frame_l.addWidget(start_button, 1, 0, 2, 1, Qt.AlignmentFlag.AlignCenter)
        start_button_frame_l.addWidget(time_label, 0, 0, Qt.AlignmentFlag.AlignCenter)
        start_button_frame_l.addWidget(reps_label, 0, 1, Qt.AlignmentFlag.AlignCenter)

        start_button.clicked.connect(start_workout)

        plan_adjust_buttons_frame = QFrame()
        plan_adjust_buttons_frame_l = QGridLayout()
        move_up_button = QPushButton("Up")
        delete_button = QPushButton("Delete")
        move_down_button = QPushButton("Down")

        plan_adjust_buttons_frame.setLayout(plan_adjust_buttons_frame_l)
        plan_adjust_buttons_frame_l.addWidget(move_up_button, 0, 0, Qt.AlignmentFlag.AlignCenter)
        plan_adjust_buttons_frame_l.addWidget(delete_button, 0, 1, Qt.AlignmentFlag.AlignCenter)
        plan_adjust_buttons_frame_l.addWidget(move_down_button, 0, 2) # left off here

        if select_area == "Plan":
            move_up_button.clicked.connect(lambda: modify_plan(self.select_index, "move_up", None))
            delete_button.clicked.connect(lambda: modify_plan(self.select_index, "delete", None))
            move_down_button.clicked.connect(lambda: modify_plan(self.select_index, "move_down", None))

        screen_l.addWidget(rest_button, 0, 0, Qt.AlignmentFlag.AlignCenter)
        screen_l.addWidget(exercise_library_area, 1, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        screen_l.addWidget(plan_details_area, 0, 1, 1, 2, Qt.AlignmentFlag.AlignCenter)
        screen_l.addWidget(navigation_buttons_frame, 2, 1, Qt.AlignmentFlag.AlignCenter)
        screen_l.addWidget(workout_plan_area, 0, 2, 1, 2, Qt.AlignmentFlag.AlignCenter)

        if select_area == "Plan":
            screen_l.addWidget(plan_adjust_buttons_frame, 2, 2, Qt.AlignmentFlag.AlignCenter)
        else:
            screen_l.addWidget(start_button_frame, 2, 2, Qt.AlignmentFlag.AlignCenter)


    def _generate_exercise_library_area(self, exercise_info, exercise_order, select_area, select_index):
        exercise_library_area = QGroupBox()
        exercise_library_scroll = QScrollArea(exercise_library_area)
        exercise_library_scroll_l = QVBoxLayout()
        exercise_library_scroll.setLayout(exercise_library_scroll_l)

        # expects exercise order schema:
        # [
        #   str,
        #   ...
        # ]

        for index, exercise in enumerate(exercise_order):

            # expects exercise info schema:
            # {
            #   str: {
            #     "name": str,
            #     "description": str,
            #   }
            # }

            exercise_library_item = QPushButton()
            exercise_library_item_l = QGridLayout()
            exercise_library_icon_label = QLabel()
            exercise_library_item_title_label = QLabel(exercise_info[exercise]["name"])
            exercise_library_item_description_label = QLabel(exercise_info[exercise]["description"])

            exercise_library_item_l.addWidget(exercise_library_icon_label, 0, 0, Qt.AlignmentFlag.AlignCenter)
            exercise_library_item_l.addWidget(exercise_library_item_title_label, 1, 0, Qt.AlignmentFlag.AlignLeft)
            exercise_library_item_l.addWidget(exercise_library_item_description_label, 0, 1, 1, 2, Qt.AlignmentFlag.AlignLeft)

            exercise_library_scroll_l.addWidget(exercise_library_item)
        
        exercise_library_scroll_l.addStretch()

        return exercise_library_area

    def _generate_plan_details_area(self, exercise_info, exercise_order, plan_details_defaults, workout_plan, select_area, select_index):
        plan_details_area = QGroupBox()
        plan_details_area_l = QVBoxLayout()
        plan_details_title_label = QLabel()
        plan_details_icon_label = QLabel()
        plan_details_time_field_label = QLabel("Time")
        plan_details_time_field_frame = QFrame()
        plan_details_time_field_frame_l = QHBoxLayout()
        plan_details_time_reduce_button = QPushButton("-")
        plan_details_time_field = QLabel()
        plan_details_time_increase_button = QPushButton("+")
        plan_details_reps_field_label = QLabel("Goal")
        plan_details_reps_field_frame = QFrame()
        plan_details_reps_field_frame_l = QHBoxLayout()
        plan_details_reps_reduce_button = QPushButton("-")
        plan_details_reps_field = QLabel()
        plan_details_reps_increase_button = QPushButton("+")
        plan_details_reps_units_label = QLabel("seconds per rep")
        plan_details_add_button = QPushButton("Add")

        plan_details_area.setLayout(plan_details_area_l)
        plan_details_area_l.addWidget(plan_details_title_label)
        plan_details_area_l.addWidget(plan_details_icon_label)
        plan_details_area_l.addWidget(plan_details_time_field_label)
        plan_details_area_l.addWidget(plan_details_time_field_frame)
        plan_details_area_l.addWidget(plan_details_reps_field_label)
        plan_details_area_l.addWidget(plan_details_reps_field_frame)
        plan_details_area_l.addWidget(plan_details_reps_units_label)
        plan_details_area_l.addStretch()
        plan_details_area_l.addWidget(plan_details_add_button)

        plan_details_time_field_frame.setLayout(plan_details_time_field_frame_l)
        plan_details_time_field_frame_l.addWidget(plan_details_time_reduce_button)
        plan_details_time_field_frame_l.addStretch()
        plan_details_time_field_frame_l.addWidget(plan_details_time_field)
        plan_details_time_field_frame_l.addStretch()
        plan_details_time_field_frame_l.addWidget(plan_details_time_increase_button)

        plan_details_reps_field_frame.setLayout(plan_details_reps_field_frame_l)
        plan_details_reps_field_frame_l.addWidget(plan_details_reps_reduce_button)
        plan_details_reps_field_frame_l.addStretch()
        plan_details_reps_field_frame_l.addWidget(plan_details_reps_field)
        plan_details_reps_field_frame_l.addStretch()
        plan_details_reps_field_frame_l.addWidget(plan_details_reps_increase_button)

        if select_area == None:

            plan_details_add_button.hide()

        elif select_area == "Rest":

            # expects defaults schema:
            # {
            #   "rest": {
            #     "time": num
            #   }
            #   "exercises": {
            #     str: {
            #       "time": num,
            #       "reps": num,
            #     }
            #   }
            # }

            plan_details_title_label.setText("Rest")

            time_default = plan_details_defaults["rest"]["time"]
            time_default_delta = dt.timedelta(minutes=time_default)
            time_string = str(time_default_delta)
            plan_details_time_field.setText(time_string)

            plan_details_reps_field_label.hide()
            plan_details_reps_field_frame.hide()

        elif select_area == "Library":

            # expects defaults schema:
            # {
            #   "rest": {
            #     "time": num
            #   }
            #   "exercises": {
            #     str: {
            #       "time": num,
            #       "reps": num,
            #     }
            #   }
            # }

            exercise = exercise_order[select_index]

            exercise_name = exercise_info[exercise]["name"]
            plan_details_title_label.setText(exercise_name)

            time_default = plan_details_defaults["exercises"][exercise]["time"]
            time_default_delta = dt.timedelta(minutes=time_default)
            time_string = str(time_default_delta)
            plan_details_time_field.setText(time_string)

            reps_default = plan_details_defaults["exercises"][exercise]["reps"]
            reps_string = str(reps_default)
            plan_details_reps_field.setText(reps_string)

        elif select_area == "Plan":

            # expects workout plan schema:
            # [
            #   {
            #     "exercise": str,
            #     "time": num,
            #     "reps": num,
            #   },
            #   ...
            # ]

            exercise = workout_plan[select_index]["exercise"]

            exercise_name = exercise_info[exercise]["name"]
            plan_details_title_label.setText(exercise_name)

            time_value = workout_plan[select_index]["time"]
            time_value_delta = dt.timedelta(minutes=time_value)
            time_string = str(time_value_delta)
            plan_details_time_field.setText(time_string)

            reps_value = workout_plan[select_index]["reps"]
            reps_string = str(reps_value)
            plan_details_reps_field.setText(reps_string)

        return plan_details_area

    def _generate_workout_plan_area(self, exercise_info, workout_plan, select_area, select_index):
        workout_plan_area = QGroupBox()
        workout_plan_area_scroll = QScrollArea(workout_plan_area)
        workout_plan_area_scroll_l = QVBoxLayout()
        workout_plan_area_scroll.setLayout(workout_plan_area_scroll_l)

        for index, plan_block in enumerate(workout_plan):
            workout_plan_block = QPushButton()
            workout_plan_block_l = QHBoxLayout()
            workout_plan_block_title = QLabel()
            workout_plan_block_time = QLabel()

            workout_plan_block.setLayout(workout_plan_block_l)

            # expects workout plan schema:
            # [
            #   {
            #     "exercise": str,
            #     "time": num,
            #     "reps": num,
            #   },
            #   ...
            # ]

            # expects exercise info schema:
            # {
            #   str: {
            #     "name": str,
            #     "description": str,
            #   }
            # }

            exercise = plan_block["exercise"]
            exercise_name = exercise_info[exercise]["name"]
            plan_block_time = plan_block["time"]

            workout_plan_block_title.setText(exercise_name)
            workout_plan_block_time.setText(f"{plan_block_time} min")

            workout_plan_block_l.addWidget(workout_plan_block_title)
            workout_plan_block_l.addStretch()
            workout_plan_block_l.addWidget(workout_plan_block_time)

            workout_plan_area_scroll_l.addWidget(workout_plan_block)
        
        workout_plan_area_scroll_l.addStretch()

        return workout_plan_area