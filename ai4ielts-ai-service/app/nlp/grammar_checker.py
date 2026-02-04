"""Grammar error detection module using LanguageTool."""

import language_tool_python
from typing import Dict, Optional


class GrammarChecker:
    """Grammar checker using LanguageTool.

    Note: LanguageTool requires Java in the container. If Java is
    missing or the server cannot start, this module will gracefully
    disable grammar checking instead of crashing the whole service.
    """

    def __init__(self, lang: str = "en-US"):
        """Initialize grammar checker.

        Args:
            lang: Language code (default: en-US)
        """

        self.tool: Optional[language_tool_python.LanguageTool] = None
        self.lang = lang
        self._init_error: str = ""

        try:
            # LanguageTool starts an internal Java server process.
            self.tool = language_tool_python.LanguageTool(lang)
        except Exception as exc:
            # Do not crash the service if LanguageTool cannot start.
            self.tool = None
            self._init_error = str(exc)

    def check(self, text: str) -> Dict:
        """Check grammar errors in text.

        Args:
            text: Text to check

        Returns:
            Dictionary with error information.
        """

        # If LanguageTool is not available, return an empty but explicit result.
        if self.tool is None:
            return {
                "total_errors": 0,
                "grammar_errors": [],
                "spelling_errors": [],
                "grammar_error_count": 0,
                "spelling_error_count": 0,
                "error_rate": 0.0,
                "disabled": True,
                "error": self._init_error,
            }

        matches = self.tool.check(text)

        # Categorize errors
        grammar_errors = []
        spelling_errors = []

        for match in matches:
            error_info = {
                "message": match.message,
                "replacements": match.replacements[:3],  # Top 3 suggestions
                "offset": match.offset,
                "error_length": match.errorLength,
                "context": match.context,
                "category": str(match.category),
            }

            cat = str(match.category).lower()
            if "typo" in cat or "spell" in cat:
                spelling_errors.append(error_info)
            else:
                grammar_errors.append(error_info)

        return {
            "total_errors": len(matches),
            "grammar_errors": grammar_errors,
            "spelling_errors": spelling_errors,
            "grammar_error_count": len(grammar_errors),
            "spelling_error_count": len(spelling_errors),
            "error_rate": len(matches) / max(len(text.split()), 1),  # Errors per word
        }
