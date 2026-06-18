import re

POSITIVE_WORDS = {
    'great', 'amazing', 'beautiful', 'friendly', 'perfect', 'excellent', 'clean', 
    'love', 'outstanding', 'wonderful', 'fantastic', 'awesome', 'good', 'happy', 
    'stunning', 'incredible', 'enjoyed', 'nice', 'pleasant', 'highly', 'recommend',
    'breathtaking', 'magical', 'superb', 'historic', 'fascinating'
}

NEGATIVE_WORDS = {
    'dirty', 'expensive', 'rude', 'bad', 'awful', 'worst', 'disappointed', 'waste', 
    'crowded', 'slow', 'poor', 'unfriendly', 'terrible', 'disgusting', 'noisy', 
    'avoid', 'boring', 'hate', 'wasted', 'sad', 'scam', 'overpriced', 'ruined'
}

def analyze_sentiment(text):
    """
    Classify review text sentiment based on keyword matches.
    Returns: 'Positive', 'Negative', or 'Neutral'
    """
    if not text:
        return 'Neutral'
        
    # Extract words using regex
    words = re.findall(r'\b\w+\b', text.lower())
    
    pos_count = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_count = sum(1 for w in words if w in NEGATIVE_WORDS)
    
    if pos_count > neg_count:
        return 'Positive'
    elif neg_count > pos_count:
        return 'Negative'
    else:
        return 'Neutral'
