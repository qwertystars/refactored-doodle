"""
Sentiment Analysis Skills

Provides sentiment analysis capabilities for text.
"""

from typing import Dict, List
import re


class SentimentAnalyzer:
    """Analyzes sentiment in text."""

    # Simple sentiment lexicons
    POSITIVE_WORDS = {
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
        'love', 'best', 'happy', 'pleased', 'perfect', 'beautiful',
        'brilliant', 'awesome', 'outstanding', 'superb', 'magnificent'
    }

    NEGATIVE_WORDS = {
        'bad', 'terrible', 'horrible', 'awful', 'poor', 'worst',
        'hate', 'dislike', 'disappointing', 'disappointed', 'sad',
        'angry', 'frustrated', 'annoying', 'useless', 'pathetic'
    }

    INTENSIFIERS = {
        'very', 'extremely', 'incredibly', 'absolutely', 'completely',
        'totally', 'really', 'quite', 'especially'
    }

    NEGATIONS = {
        'not', 'no', 'never', 'neither', 'nobody', 'nothing',
        'nowhere', 'none', "n't", 'hardly', 'barely', 'scarcely'
    }

    @staticmethod
    def analyze_sentiment(text: str) -> Dict[str, any]:
        """
        Analyze sentiment of text.

        Args:
            text: Input text

        Returns:
            Dictionary with sentiment analysis results
        """
        words = re.findall(r'\b\w+\b', text.lower())

        positive_count = 0
        negative_count = 0
        neutral_count = 0

        i = 0
        while i < len(words):
            word = words[i]

            # Check for negation
            is_negated = False
            if i > 0 and words[i-1] in SentimentAnalyzer.NEGATIONS:
                is_negated = True

            # Check for intensifier
            intensifier = 1.0
            if i > 0 and words[i-1] in SentimentAnalyzer.INTENSIFIERS:
                intensifier = 1.5

            # Score word
            if word in SentimentAnalyzer.POSITIVE_WORDS:
                if is_negated:
                    negative_count += intensifier
                else:
                    positive_count += intensifier
            elif word in SentimentAnalyzer.NEGATIVE_WORDS:
                if is_negated:
                    positive_count += intensifier
                else:
                    negative_count += intensifier
            else:
                neutral_count += 1

            i += 1

        total = positive_count + negative_count + neutral_count
        if total == 0:
            return {
                'sentiment': 'neutral',
                'score': 0.0,
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 1.0
            }

        pos_ratio = positive_count / (positive_count + negative_count) if (positive_count + negative_count) > 0 else 0.5
        score = (pos_ratio - 0.5) * 2  # Scale to -1 to 1

        if score > 0.1:
            sentiment = 'positive'
        elif score < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return {
            'sentiment': sentiment,
            'score': score,
            'positive': positive_count / total,
            'negative': negative_count / total,
            'neutral': neutral_count / total
        }

    @staticmethod
    def analyze_sentences(text: str) -> List[Dict[str, any]]:
        """
        Analyze sentiment of individual sentences.

        Args:
            text: Input text

        Returns:
            List of sentiment analysis for each sentence
        """
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        return [
            {
                'sentence': sentence,
                **SentimentAnalyzer.analyze_sentiment(sentence)
            }
            for sentence in sentences
        ]

    @staticmethod
    def get_emotional_tone(text: str) -> Dict[str, float]:
        """
        Detect emotional tones in text.

        Args:
            text: Input text

        Returns:
            Dictionary with emotional tone scores
        """
        words = set(re.findall(r'\b\w+\b', text.lower()))

        emotions = {
            'joy': {'happy', 'joy', 'delighted', 'cheerful', 'excited', 'glad'},
            'anger': {'angry', 'mad', 'furious', 'outraged', 'annoyed', 'irritated'},
            'sadness': {'sad', 'depressed', 'unhappy', 'miserable', 'sorrowful'},
            'fear': {'afraid', 'scared', 'fearful', 'terrified', 'anxious', 'worried'},
            'surprise': {'surprised', 'amazed', 'astonished', 'shocked', 'startled'},
            'disgust': {'disgusted', 'repulsed', 'revolted', 'sickened'}
        }

        scores = {}
        for emotion, emotion_words in emotions.items():
            count = len(words & emotion_words)
            scores[emotion] = count / len(words) if words else 0

        return scores

    @staticmethod
    def detect_sarcasm_indicators(text: str) -> Dict[str, any]:
        """
        Detect potential sarcasm indicators (simple heuristic).

        Args:
            text: Input text

        Returns:
            Dictionary with sarcasm detection results
        """
        indicators = []

        # Excessive punctuation
        if re.search(r'[!?]{2,}', text):
            indicators.append('excessive_punctuation')

        # Mixed sentiment
        sentiment = SentimentAnalyzer.analyze_sentiment(text)
        if abs(sentiment['positive'] - sentiment['negative']) < 0.1 and sentiment['positive'] > 0:
            indicators.append('mixed_sentiment')

        # Exaggeration words
        exaggerations = {'totally', 'absolutely', 'completely', 'literally', 'definitely'}
        words = set(re.findall(r'\b\w+\b', text.lower()))
        if words & exaggerations:
            indicators.append('exaggeration')

        # Quotation marks around positive words
        if re.search(r'"(good|great|amazing|wonderful)"', text, re.IGNORECASE):
            indicators.append('quoted_positive')

        return {
            'likely_sarcasm': len(indicators) >= 2,
            'confidence': len(indicators) / 4,
            'indicators': indicators
        }
