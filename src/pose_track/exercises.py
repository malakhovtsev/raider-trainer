from ultralytics.solutions import (
    ai_gym as gym,
    solutions as us,
)

# Parameters for frame annotator
annotations = {
    "line_width": 2,
    "font_size": 10.0,
    "font": "Arial.ttf",
}

class TrackPushup(gym.AIGym):

    def __init__(self, model = "yolo26n-pose.pt"):
        super().__init__(
            model = model,
            kpts = [6, 8, 10],
            up_angle = 145.0,
            down_angle = 90.0,
            show_labels = True,
        )

    def process(self, frame) -> us.SolutionResults:
        """
        Start monitoring push-ups.

        Returns `ultralytics.solutions.solutions.SolutionResults`:
            `plot_im` - the annotated image
            `workout_count` - number of reps: int
            `workout_stage` - current stage of exercise: str
            `workout_angle` - current angle of keypoints: float
            `total_tracks` - index of tracked individuals: int
        """

        # Initialize annotator
        annotator = us.SolutionAnnotator(
            frame,
            annotations["line_width"],
            annotations["font_size"],
            annotations["font"],
        )

        # Apply object tracking (identify bounding boxes)
        self.extract_tracks(frame)

        # When the user is identified, extract keypoint data
        if len(self.boxes):

            kp_data = self.tracks.keypoints.data.cpu().numpy()

            for k in kp_data:
                # We only care about one track / one user
                state = self.states[self.track_ids[0]]

                # Estimate the angle between 6, 8, 10
                state["angle"] = annotator.estimate_pose_angle(
                    k[self.kpts[0]],
                    k[self.kpts[1]],
                    k[self.kpts[2]]
                )

                # Draw all keypoints from data
                annotator.kpts(k, radius = annotations["line_width"] * 2)

                # Highlight critical keypoints
                annotator.draw_specific_kpts(k, self.kpts, annotations["line_width"] * 3)

                # Determine stage and count logic based on angle thresholds
                if state["angle"] < self.down_angle:
                    if state["stage"] == "up":
                        state["count"] += 1
                    state["stage"] = "down"
                elif state["angle"] > self.up_angle:
                    state["stage"] = "up"

                # Display angle, count, and stage text
                if self.show_labels:
                    annotator.plot_angle_and_count_and_stage(
                        angle_text=state["angle"],  # angle text for display
                        count_text=state["count"],  # count text for workouts
                        stage_text=state["stage"],  # stage position text
                        center_kpt=k[int(self.kpts[1])],  # center keypoint for display
                    )

        plot_im = annotator.result()

        return us.SolutionResults(
            plot_im=plot_im,
            workout_count=[self.states[0]["count"]],
            workout_stage=[self.states[0]["stage"]],
            workout_angle=[self.states[0]["angle"]],
            total_tracks=len(self.track_ids),
        )

class TrackBicepsCurl(gym.AIGym):

    def __init__(self, model = "yolo26n-pose.pt"):
        super().__init__(
            model = model,
            kpts = [6, 8, 10],
            up_angle = 145.0,
            down_angle = 60.0,
            show_labels = True,
        )

    def process(self, frame) -> us.SolutionResults:
        """
        Start monitoring biceps curls.

        Returns `ultralytics.solutions.solutions.SolutionResults`:
            `plot_im` - the annotated image
            `workout_count` - number of reps: int
            `workout_stage` - current stage of exercise: str
            `workout_angle` - current angle of keypoints: float
            `total_tracks` - index of tracked individuals: int
        """

        # Initialize annotator
        annotator = us.SolutionAnnotator(
            frame,
            annotations["line_width"],
            annotations["font_size"],
            annotations["font"],
        )

        # Apply object tracking (identify bounding boxes)
        self.extract_tracks(frame)

        # When the user is identified, extract keypoint data
        if len(self.boxes):

            kp_data = self.tracks.keypoints.data.cpu().numpy()

            for k in kp_data:
                # We only care about one track / one user
                state = self.states[self.track_ids[0]]

                # Estimate the angle between 6, 8, 10
                state["angle"] = annotator.estimate_pose_angle(
                    k[self.kpts[0]],
                    k[self.kpts[1]],
                    k[self.kpts[2]]
                )

                # Draw all keypoints from data
                annotator.kpts(k, radius = annotations["line_width"] * 2)

                # Highlight critical keypoints
                annotator.draw_specific_kpts(k, self.kpts, annotations["line_width"] * 3)

                # Determine stage and count logic based on angle thresholds
                if state["angle"] < self.down_angle:
                    if state["stage"] == "up":
                        state["count"] += 1
                    state["stage"] = "down"
                elif state["angle"] > self.up_angle:
                    state["stage"] = "up"

                # Display angle, count, and stage text
                if self.show_labels:
                    annotator.plot_angle_and_count_and_stage(
                        angle_text=state["angle"],  # angle text for display
                        count_text=state["count"],  # count text for workouts
                        stage_text=state["stage"],  # stage position text
                        center_kpt=k[int(self.kpts[1])],  # center keypoint for display
                    )

        plot_im = annotator.result()

        return us.SolutionResults(
            plot_im=plot_im,
            workout_count=[self.states[0]["count"]],
            workout_stage=[self.states[0]["stage"]],
            workout_angle=[self.states[0]["angle"]],
            total_tracks=len(self.track_ids),
        )

class TrackLatRaise(gym.AIGym):

    def __init__(self, model = "yolo26n-pose.pt"):
        super().__init__(
            model = model,
            kpts = [12, 6, 8],
            up_angle = 90.0,
            down_angle = 30.0,
            show_labels = True,
        )

    def process(self, frame) -> us.SolutionResults:
        """
        Start monitoring lateral raises.

        Returns `ultralytics.solutions.solutions.SolutionResults`:
            `plot_im` - the annotated image
            `workout_count` - number of reps: int
            `workout_stage` - current stage of exercise: str
            `workout_angle` - current angle of keypoints: float
            `total_tracks` - index of tracked individuals: int
        """

        # Initialize annotator
        annotator = us.SolutionAnnotator(
            frame,
            annotations["line_width"],
            annotations["font_size"],
            annotations["font"],
        )

        # Apply object tracking (identify bounding boxes)
        self.extract_tracks(frame)

        # When the user is identified, extract keypoint data
        if len(self.boxes):

            kp_data = self.tracks.keypoints.data.cpu().numpy()

            for k in kp_data:
                # We only care about one track / one user
                state = self.states[self.track_ids[0]]

                # Estimate the angle between 12, 6, 8
                state["angle"] = annotator.estimate_pose_angle(
                    k[self.kpts[0]],
                    k[self.kpts[1]],
                    k[self.kpts[2]]
                )

                # Draw all keypoints from data
                annotator.kpts(k, radius = annotations["line_width"] * 2)

                # Highlight critical keypoints
                annotator.draw_specific_kpts(k, self.kpts, annotations["line_width"] * 3)

                # Determine stage and count logic based on angle thresholds
                if state["angle"] < self.down_angle:
                    if state["stage"] == "up":
                        state["count"] += 1
                    state["stage"] = "down"
                elif state["angle"] > self.up_angle:
                    state["stage"] = "up"

                # Display angle, count, and stage text
                if self.show_labels:
                    annotator.plot_angle_and_count_and_stage(
                        angle_text=state["angle"],  # angle text for display
                        count_text=state["count"],  # count text for workouts
                        stage_text=state["stage"],  # stage position text
                        center_kpt=k[int(self.kpts[1])],  # center keypoint for display
                    )

        plot_im = annotator.result()

        return us.SolutionResults(
            plot_im=plot_im,
            workout_count=[self.states[0]["count"]],
            workout_stage=[self.states[0]["stage"]],
            workout_angle=[self.states[0]["angle"]],
            total_tracks=len(self.track_ids),
        )
