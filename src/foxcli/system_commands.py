from .commandtrie import command


class SystemCommands:

    @staticmethod
    @command(("quit",))
    def quit():
        """Exit the program"""
        raise SystemExit(0)