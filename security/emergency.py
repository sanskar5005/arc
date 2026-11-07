"""Emergency stop: ON hone par A.R.C. kuch bhi nahi karta, jab tak resume na bola jaye."""

EMERGENCY_WORDS = {"emergency stop", "emergency", "lockdown", "sab rok do"}
RESUME_WORDS = {"resume", "resume arc", "unlock", "emergency khatam"}


class EmergencyStop:
    def __init__(self):
        self.active = False

    def check(self, text: str):
        """Emergency se juda jawab deta hai. None = emergency ka koi lena-dena nahi."""
        lowered = text.lower().strip(" .!?,")

        if self.active:
            if lowered in RESUME_WORDS:
                self.active = False
                return "Emergency stop cleared. Normal mode on."
            return "Emergency stop is on. Say resume to continue."

        if lowered in EMERGENCY_WORDS:
            self.active = True
            return "Emergency stop on. All commands are disabled. Say resume to continue."

        return None
