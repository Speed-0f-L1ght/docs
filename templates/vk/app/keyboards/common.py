from vkbottle import Callback, Keyboard


class MenuState:
    """Identifiers for available VK menu states."""

    MAIN = "main"
    FAQ = "faq"
    ABOUT = "about"


class CommonKeyboard:
    """Build common keyboards used by the VK bot."""

    @staticmethod
    def main():
        """Build the main inline keyboard.

        Returns:
            JSON representation of the main VK keyboard.
        """
        keyboard = Keyboard(inline=True)

        keyboard.add(
            Callback("Поддержка", payload={"cmd": "faq"})
        )
        keyboard.add(
            Callback("О нас", payload={"cmd": "about"})
        )

        keyboard.row()

        keyboard.add(
            Callback("Назад", payload={"cmd": "back"})
        )

        return keyboard.get_json()
