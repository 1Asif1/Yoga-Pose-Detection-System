from typing import Dict, List, Tuple
import numpy as np
try:
    from .pose_utils import IDX, lm_xy, angle, dist, center, score_from_threshold
except ImportError:
    from pose_utils import IDX, lm_xy, angle, dist, center, score_from_threshold

POSES = [
    "Mountain Pose",
    "Tree Pose",
    "Warrior Pose",
    "Downward Dog",
    "Cobra Pose",
]

class PoseEvaluator:
    def __init__(self) -> None:
        self.pose_scorers = {
            "mountain pose": self._score_mountain,
            "tree pose": self._score_tree,
            "warrior pose": self._score_warrior,
            "downward dog": self._score_downward_dog,
            "cobra pose": self._score_cobra,
        }

    def _score_mountain(self, lms) -> Tuple[float, List[str]]:
        ls = lm_xy(lms, IDX["LEFT_SHOULDER"]) 
        rs = lm_xy(lms, IDX["RIGHT_SHOULDER"]) 
        lh = lm_xy(lms, IDX["LEFT_HIP"]) 
        rh = lm_xy(lms, IDX["RIGHT_HIP"]) 
        lw = lm_xy(lms, IDX["LEFT_WRIST"]) 
        rw = lm_xy(lms, IDX["RIGHT_WRIST"]) 
        le = lm_xy(lms, IDX["LEFT_ELBOW"]) 
        re = lm_xy(lms, IDX["RIGHT_ELBOW"]) 

        feedback: List[str] = []
        # Shoulders level
        shoulder_level = 1.0 - min(1.0, abs(ls[1] - rs[1]) / 0.08)
        if shoulder_level < 0.6:
            feedback.append("Keep your shoulders level")

        # Hips under shoulders (vertical alignment)
        sc = center(ls, rs)
        hc = center(lh, rh)
        align_score = score_from_threshold(abs(sc[0] - hc[0]), 0.0, tol=0.03)
        if align_score < 0.6:
            feedback.append("Align your hips under your shoulders")

        # Arms relaxed by side (elbow angle ~ 170-180, wrists near hips vertically)
        left_arm_angle = angle(ls, le, lw)
        right_arm_angle = angle(rs, re, rw)
        arm_score = (score_from_threshold(left_arm_angle, 175.0, 10.0) +
                     score_from_threshold(right_arm_angle, 175.0, 10.0)) / 2.0

        score = 0.4*shoulder_level + 0.4*align_score + 0.2*arm_score
        return score, (feedback or ["Stand tall, feet together, shoulders relaxed"])

    def _score_tree(self, lms) -> Tuple[float, List[str]]:
        ls = lm_xy(lms, IDX["LEFT_SHOULDER"]) 
        rs = lm_xy(lms, IDX["RIGHT_SHOULDER"]) 
        lh = lm_xy(lms, IDX["LEFT_HIP"]) 
        rh = lm_xy(lms, IDX["RIGHT_HIP"]) 
        lk = lm_xy(lms, IDX["LEFT_KNEE"]) 
        rk = lm_xy(lms, IDX["RIGHT_KNEE"]) 
        la = lm_xy(lms, IDX["LEFT_ANKLE"]) 
        ra = lm_xy(lms, IDX["RIGHT_ANKLE"]) 

        feedback: List[str] = []
        # One foot raised: vertical difference between ankles
        ankle_vdiff = abs(la[1] - ra[1])
        raised_score = score_from_threshold(ankle_vdiff, 0.18, tol=0.06)
        if raised_score < 0.6:
            feedback.append("Raise one foot and place it on inner thigh of standing leg")

        # Balance: hips level
        hip_level = 1.0 - min(1.0, abs(lh[1] - rh[1]) / 0.08)
        if hip_level < 0.6:
            feedback.append("Keep hips level")

        # Torso upright: shoulders over hips (x alignment)
        sc = center(ls, rs)
        hc = center(lh, rh)
        upright = score_from_threshold(abs(sc[0] - hc[0]), 0.0, tol=0.035)
        if upright < 0.6:
            feedback.append("Keep torso upright over standing leg")

        score = 0.45*raised_score + 0.25*hip_level + 0.30*upright
        return score, (feedback or ["Great balance! Press foot into thigh and stand tall"])

    def _score_warrior(self, lms) -> Tuple[float, List[str]]:
        ls = lm_xy(lms, IDX["LEFT_SHOULDER"]) 
        rs = lm_xy(lms, IDX["RIGHT_SHOULDER"]) 
        lw = lm_xy(lms, IDX["LEFT_WRIST"]) 
        rw = lm_xy(lms, IDX["RIGHT_WRIST"]) 
        le = lm_xy(lms, IDX["LEFT_ELBOW"]) 
        re = lm_xy(lms, IDX["RIGHT_ELBOW"]) 
        lh = lm_xy(lms, IDX["LEFT_HIP"]) 
        rh = lm_xy(lms, IDX["RIGHT_HIP"]) 
        la = lm_xy(lms, IDX["LEFT_ANKLE"]) 
        ra = lm_xy(lms, IDX["RIGHT_ANKLE"]) 

        feedback: List[str] = []
        # Arms extended horizontally: elbows ~ 180 and wrists at shoulder height (y close to shoulders)
        left_arm_angle = angle(ls, le, lw)
        right_arm_angle = angle(rs, re, rw)
        arm_ext = (score_from_threshold(left_arm_angle, 175.0, 10.0) +
                   score_from_threshold(right_arm_angle, 175.0, 10.0)) / 2.0
        wrists_level = 1.0 - min(1.0, (abs(lw[1] - ls[1]) + abs(rw[1] - rs[1])) / 0.20)
        if arm_ext < 0.6 or wrists_level < 0.6:
            feedback.append("Extend both arms at shoulder height")

        # Wide stance: ankles x-distance sizable
        stance = score_from_threshold(abs(la[0] - ra[0]), 0.35, tol=0.10)
        if stance < 0.6:
            feedback.append("Widen your stance")

        # Torso centered between hips
        sc = center(ls, rs)
        hc = center(lh, rh)
        torso_center = score_from_threshold(abs(sc[0] - hc[0]), 0.0, tol=0.05)
        if torso_center < 0.6:
            feedback.append("Keep torso centered over hips")

        score = 0.45*arm_ext + 0.30*stance + 0.25*torso_center
        return score, (feedback or ["Strong warrior! Reach through fingertips"])

    def _score_downward_dog(self, lms) -> Tuple[float, List[str]]:
        nose = lm_xy(lms, IDX["NOSE"]) 
        lh = lm_xy(lms, IDX["LEFT_HIP"]) 
        rh = lm_xy(lms, IDX["RIGHT_HIP"]) 
        la = lm_xy(lms, IDX["LEFT_ANKLE"]) 
        ra = lm_xy(lms, IDX["RIGHT_ANKLE"]) 
        ls = lm_xy(lms, IDX["LEFT_SHOULDER"]) 
        rs = lm_xy(lms, IDX["RIGHT_SHOULDER"]) 

        feedback: List[str] = []
        hc = center(lh, rh)
        ac = center(la, ra)
        sc = center(ls, rs)

        # Head below hips
        head_below = 1.0 if nose[1] > hc[1] else 0.0
        if head_below < 0.6:
            feedback.append("Relax head between arms; hips higher than head")

        # Hips high above ankles (inverted V)
        hips_high = score_from_threshold(hc[1] - ac[1], -0.25, tol=0.08)
        if hips_high < 0.6:
            feedback.append("Lift hips up and back")

        # Shoulders inline with arms (shoulder to hip vertical drop)
        shoulder_drop = score_from_threshold(sc[1] - hc[1], -0.10, tol=0.08)

        score = 0.4*head_below + 0.4*hips_high + 0.2*shoulder_drop
        return score, (feedback or ["Create an inverted V shape; press heels toward floor"])

    def _score_cobra(self, lms) -> Tuple[float, List[str]]:
        ls = lm_xy(lms, IDX["LEFT_SHOULDER"]) 
        rs = lm_xy(lms, IDX["RIGHT_SHOULDER"]) 
        lh = lm_xy(lms, IDX["LEFT_HIP"]) 
        rh = lm_xy(lms, IDX["RIGHT_HIP"]) 

        feedback: List[str] = []
        sc = center(ls, rs)
        hc = center(lh, rh)

        # Chest lifted above hips
        chest_lift = score_from_threshold(hc[1] - sc[1], -0.10, tol=0.08)
        if chest_lift < 0.6:
            feedback.append("Lift chest and broaden collarbones")

        # Shoulders back (shoulders below ears; approximate by vertical distance small)
        shoulders_down = score_from_threshold(abs(ls[1] - rs[1]), 0.0, tol=0.06)

        score = 0.7*chest_lift + 0.3*shoulders_down
        return score, (feedback or ["Open the chest; keep shoulders away from ears"])

    def evaluate(self, landmarks) -> Tuple[str, int, List[str]]:
        """Return (pose_name, score[0-100], feedback_messages)."""
        try:
            # Some frames may lack landmarks
            if not landmarks or len(landmarks) < 29:
                return "No pose", 0, ["Pose not detected"]

            # Compute pose-specific scores and pick the best
            candidates: List[Tuple[str, float, List[str]]] = []
            s1, f1 = self._score_mountain(landmarks)
            candidates.append(("Mountain Pose", s1, f1))
            s2, f2 = self._score_tree(landmarks)
            candidates.append(("Tree Pose", s2, f2))
            s3, f3 = self._score_warrior(landmarks)
            candidates.append(("Warrior Pose", s3, f3))
            s4, f4 = self._score_downward_dog(landmarks)
            candidates.append(("Downward Dog", s4, f4))
            s5, f5 = self._score_cobra(landmarks)
            candidates.append(("Cobra Pose", s5, f5))

            pose_name, s, fb = max(candidates, key=lambda x: x[1])
            score = int(max(0, min(100, round(s * 100))))
            return pose_name, score, fb
        except Exception:
            return "No pose", 0, ["Pose not detected"]

    def evaluate_target(self, landmarks, target_pose: str) -> Tuple[str, int, List[str]]:
        """Score only the requested target pose. Returns that pose name, score, feedback."""
        try:
            if not landmarks or len(landmarks) < 29:
                return "No pose", 0, ["Pose not detected"]
            if not target_pose:
                return self.evaluate(landmarks)
            key = target_pose.strip().lower()
            scorer = self.pose_scorers.get(key)
            if scorer is None:
                return self.evaluate(landmarks)
            s, fb = scorer(landmarks)
            score = int(max(0, min(100, round(s * 100))))
            # Normalize name to Title Case from registry
            name_map = {k: v for k, v in zip([p.lower() for p in POSES], POSES)}
            pose_name = name_map.get(key, target_pose)
            return pose_name, score, fb
        except Exception:
            return "No pose", 0, ["Pose not detected"]
