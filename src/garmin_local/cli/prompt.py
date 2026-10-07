import sys


class Prompt:
    _PROMPT = None

    def __init__(self, answer_yes: bool = False, answer_no: bool = False):
        assert not answer_yes or not answer_no
        self.answer_yes = answer_yes
        self.answer_no = answer_no

    def question(self, msg) -> bool:
        sys.stderr.write(f"{msg} [y/n] ? ")
        if self.answer_yes:
            sys.stderr.write("y\n")
            return True
        elif self.answer_no:
            sys.stderr.write("n\n")
            return False
        else:
            match input():
                case "y":
                    return True
                case "n" | "":
                    return False
                case ans:
                    sys.stderr.write(f"Invalid answer '{ans}'. Please retry...")
                    return self.question(msg)
