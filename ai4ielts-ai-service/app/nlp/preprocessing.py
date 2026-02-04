"""
Text preprocessing module
"""
import spacy
import re
from typing import List, Dict


class Preprocessor:
    """Text preprocessor using spaCy"""
    
    def __init__(self, model_name: str = "en_core_web_sm"):
        """
        Initialize preprocessor
        
        Args:
            model_name: spaCy model name
        """
        self.nlp = spacy.load(model_name)
    
    def process(self, text: str) -> Dict:
        """
        Process text and extract basic information
        
        Args:
            text: Input text
        
        Returns:
            Dictionary with processed information
        """
        # Clean text (remove extra whitespace, normalize)
        cleaned_text = self._clean_text(text)
        
        # Process with spaCy
        doc = self.nlp(cleaned_text)
        
        # Extract sentences
        sentences = [sent.text.strip() for sent in doc.sents]
        
        # Extract tokens (excluding punctuation)
        tokens = [token.text for token in doc if not token.is_punct and not token.is_space]
        
        # Word count (exclude punctuation)
        word_count = len(tokens)
        
        # Sentence count
        sentence_count = len(sentences)
        
        # Paragraph detection (split by double newlines)
        paragraphs = self._detect_paragraphs(cleaned_text)
        
        # POS tags
        pos_tags = [(token.text, token.pos_) for token in doc]
        
        # Dependency parsing info
        dependencies = [(token.text, token.dep_, token.head.text) for token in doc]
        
        return {
            "doc": doc,
            "text": cleaned_text,
            "original_text": text,
            "sentences": sentences,
            "tokens": tokens,
            "word_count": word_count,
            "sentence_count": sentence_count,
            "paragraph_count": len(paragraphs),
            "paragraphs": paragraphs,
            "pos_tags": pos_tags,
            "dependencies": dependencies
        }
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text while preserving paragraph breaks.

        - Normalize line endings
        - Collapse repeated spaces/tabs within lines
        - Collapse excessive blank lines
        - Keep newlines so paragraph detection works
        """
        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Trim trailing spaces on each line and collapse internal whitespace
        lines = []
        for line in text.split("\n"):
            # Collapse whitespace inside a line but keep the line boundary
            line = re.sub(r"[ \t]+", " ", line).strip()
            lines.append(line)

        text = "\n".join(lines)

        # Collapse 3+ newlines to exactly 2 newlines (paragraph separator)
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Strip leading/trailing whitespace/newlines
        return text.strip()
    
    def _detect_paragraphs(self, text: str) -> List[str]:
        """
        Detect paragraphs by splitting on double newlines
        
        Args:
            text: Input text
        
        Returns:
            List of paragraphs
        """
        # Split by double newlines or double line breaks
        paragraphs = re.split(r'\n\s*\n', text)
        # Filter out empty paragraphs
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        return paragraphs
