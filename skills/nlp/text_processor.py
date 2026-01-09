"""
Text Processing Skills

Provides natural language processing and text manipulation utilities.
"""

from typing import List, Dict, Set, Tuple
import re
from collections import Counter


class TextProcessor:
    """Handles NLP and text processing tasks."""

    @staticmethod
    def tokenize(text: str, method: str = 'word') -> List[str]:
        """
        Tokenize text into words or sentences.

        Args:
            text: Input text
            method: Tokenization method ('word', 'sentence')

        Returns:
            List of tokens
        """
        if method == 'word':
            # Simple word tokenization
            return re.findall(r'\b\w+\b', text.lower())
        elif method == 'sentence':
            # Simple sentence tokenization
            return re.split(r'[.!?]+', text)
        else:
            raise ValueError(f"Unknown method: {method}")

    @staticmethod
    def remove_stopwords(tokens: List[str], custom_stopwords: Set[str] = None) -> List[str]:
        """
        Remove common stopwords from tokens.

        Args:
            tokens: List of word tokens
            custom_stopwords: Custom set of stopwords (uses default if None)

        Returns:
            Filtered tokens
        """
        default_stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that',
            'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }

        stopwords = custom_stopwords if custom_stopwords else default_stopwords
        return [token for token in tokens if token.lower() not in stopwords]

    @staticmethod
    def calculate_word_frequency(tokens: List[str]) -> Dict[str, int]:
        """
        Calculate word frequency distribution.

        Args:
            tokens: List of word tokens

        Returns:
            Dictionary mapping words to frequencies
        """
        return dict(Counter(tokens))

    @staticmethod
    def extract_ngrams(tokens: List[str], n: int = 2) -> List[Tuple[str, ...]]:
        """
        Extract n-grams from tokens.

        Args:
            tokens: List of word tokens
            n: N-gram size

        Returns:
            List of n-gram tuples
        """
        return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]

    @staticmethod
    def calculate_readability_score(text: str) -> Dict[str, float]:
        """
        Calculate readability metrics (Flesch Reading Ease approximation).

        Args:
            text: Input text

        Returns:
            Dictionary with readability scores
        """
        sentences = len(re.split(r'[.!?]+', text))
        words = len(re.findall(r'\b\w+\b', text))
        syllables = sum(TextProcessor._count_syllables(word)
                       for word in re.findall(r'\b\w+\b', text))

        if sentences == 0 or words == 0:
            return {'score': 0, 'avg_words_per_sentence': 0, 'avg_syllables_per_word': 0}

        avg_words_per_sentence = words / sentences
        avg_syllables_per_word = syllables / words

        # Flesch Reading Ease approximation
        score = 206.835 - 1.015 * avg_words_per_sentence - 84.6 * avg_syllables_per_word

        return {
            'score': max(0, min(100, score)),
            'avg_words_per_sentence': avg_words_per_sentence,
            'avg_syllables_per_word': avg_syllables_per_word
        }

    @staticmethod
    def _count_syllables(word: str) -> int:
        """Approximate syllable count for a word."""
        word = word.lower()
        vowels = 'aeiouy'
        syllable_count = 0
        previous_was_vowel = False

        for char in word:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel

        # Adjust for silent 'e'
        if word.endswith('e'):
            syllable_count -= 1

        return max(1, syllable_count)

    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Extract top keywords from text.

        Args:
            text: Input text
            top_n: Number of keywords to return

        Returns:
            List of (keyword, frequency) tuples
        """
        tokens = TextProcessor.tokenize(text, 'word')
        filtered = TextProcessor.remove_stopwords(tokens)
        frequencies = Counter(filtered)

        return frequencies.most_common(top_n)

    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """
        Calculate Jaccard similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        tokens1 = set(TextProcessor.tokenize(text1, 'word'))
        tokens2 = set(TextProcessor.tokenize(text2, 'word'))

        intersection = tokens1 & tokens2
        union = tokens1 | tokens2

        return len(intersection) / len(union) if union else 0

    @staticmethod
    def extract_entities(text: str) -> Dict[str, List[str]]:
        """
        Simple entity extraction (capitalized words/phrases).

        Args:
            text: Input text

        Returns:
            Dictionary with entity types and values
        """
        # Extract capitalized words (potential proper nouns)
        proper_nouns = re.findall(r'\b[A-Z][a-z]+\b', text)

        # Extract email addresses
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)

        # Extract URLs
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)

        # Extract phone numbers (simple pattern)
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)

        return {
            'proper_nouns': proper_nouns,
            'emails': emails,
            'urls': urls,
            'phone_numbers': phones
        }

    @staticmethod
    def summarize(text: str, num_sentences: int = 3) -> str:
        """
        Simple extractive summarization.

        Args:
            text: Input text
            num_sentences: Number of sentences in summary

        Returns:
            Summary text
        """
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]

        if len(sentences) <= num_sentences:
            return text

        # Score sentences by word frequency
        words = TextProcessor.tokenize(text, 'word')
        word_freq = Counter(TextProcessor.remove_stopwords(words))

        sentence_scores = []
        for sentence in sentences:
            sentence_words = TextProcessor.tokenize(sentence, 'word')
            score = sum(word_freq.get(word, 0) for word in sentence_words)
            sentence_scores.append((score, sentence))

        # Get top sentences
        top_sentences = sorted(sentence_scores, reverse=True)[:num_sentences]

        # Return in original order
        summary_sentences = []
        for sentence in sentences:
            if any(sentence == s for _, s in top_sentences):
                summary_sentences.append(sentence)
            if len(summary_sentences) == num_sentences:
                break

        return '. '.join(summary_sentences) + '.'
